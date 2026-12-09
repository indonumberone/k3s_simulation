import hashlib
import json
import os
import signal
import socket
import sys
import time
import paho.mqtt.client as mqtt
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

MQTT_HOST = os.getenv("MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "datacenter/#")
MQTT_SHARE_GROUP = os.getenv("MQTT_SHARE_GROUP", "processor-group")
SUBSCRIBE_TOPIC = f"$share/{MQTT_SHARE_GROUP}/{MQTT_TOPIC}"

INFLUX_URL = os.getenv("INFLUX_URL", "http://influxdb:8086")
INFLUX_TOKEN = os.getenv("INFLUX_TOKEN", "token-rahasia-kamu")
INFLUX_ORG = os.getenv("INFLUX_ORG", "iot-org")
INFLUX_BUCKET = os.getenv("INFLUX_BUCKET", "data-sensor")

TEMP_THRESHOLD = float(os.getenv("TEMP_THRESHOLD", "27.0"))
APP_VERSION = os.getenv("APP_VERSION", "v1")
SIMULATE_ALLOC_MB = int(os.getenv("SIMULATE_ALLOC_MB", "0"))
CPU_BURN_ITER = int(os.getenv("CPU_BURN_ITER", "0"))

POD_NAME = socket.gethostname()
READY_FILE = "/tmp/mqtt_ready"

_allocated_chunks = []
_mqtt_client = None
_influx_client = None
_running = True


def set_ready(ready: bool) -> None:
    """Create or remove the readiness marker file checked by Kubernetes readinessProbe."""
    if ready:
        with open(READY_FILE, "w", encoding="utf-8") as f:
            f.write("ready\n")
    elif os.path.exists(READY_FILE):
        os.remove(READY_FILE)


def trigger_memory_allocation(megabytes: int) -> None:
    """Allocate non-zero memory blocks in steps to test cgroups limits and OOMKilled."""
    if megabytes <= 0:
        return
    print(f"[{POD_NAME}][{APP_VERSION}] SIMULATE_ALLOC_MB={megabytes} MiB aktif...", flush=True)
    for step in range(0, megabytes, 10):
        batch = min(10, megabytes - step)
        for _ in range(batch):
            _allocated_chunks.append(os.urandom(1024 * 1024))
        print(f"[{POD_NAME}][{APP_VERSION}] Ter-alokasi {step + batch}/{megabytes} MiB RSS", flush=True)
        time.sleep(0.2)


def burn_cpu(iterations: int) -> None:
    """Run deterministic SHA-256 work per message to simulate CPU load for HPA tests."""
    if iterations <= 0:
        return
    digest = b"k3s-iot-cpu-load"
    for _ in range(iterations):
        digest = hashlib.sha256(digest).digest()


def build_influx_point(sensor_id: str, zone: str, temp: float, hum: float, seq: int, client_ts_ms: int, status: str) -> Point:
    """Build an InfluxDB measurement point enriched with Pod identity, version, and alert status."""
    point = (
        Point("server_room")
        .tag("sensor_id", sensor_id)
        .tag("zone", zone)
        .tag("processed_by", POD_NAME)
        .tag("app_version", APP_VERSION)
        .tag("status", status)
        .field("temperature", temp)
        .field("humidity", hum)
        .field("seq", seq)
    )
    if client_ts_ms > 0:
        point = point.field("client_ts_ms", client_ts_ms)
    return point


def on_connect(client, userdata, flags, reason_code, properties):
    """Subscribe to the shared MQTT topic once connected and mark Pod ready."""
    if reason_code.is_failure:
        print(f"[{POD_NAME}][{APP_VERSION}] Gagal koneksi MQTT: {reason_code}", flush=True)
        set_ready(False)
        return

    res, _ = client.subscribe(SUBSCRIBE_TOPIC, qos=1)
    if res == mqtt.MQTT_ERR_SUCCESS:
        set_ready(True)
        print(
            f"[{POD_NAME}][{APP_VERSION}] Terhubung ke {MQTT_HOST}:{MQTT_PORT} | "
            f"Subscribe={SUBSCRIBE_TOPIC} | Threshold={TEMP_THRESHOLD}°C",
            flush=True,
        )
    else:
        print(f"[{POD_NAME}][{APP_VERSION}] Subscribe gagal (rc={res})", flush=True)
        set_ready(False)


def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    """Mark Pod unready whenever the MQTT connection drops."""
    set_ready(False)
    print(f"[{POD_NAME}][{APP_VERSION}] Terputus dari Mosquitto: {reason_code}", flush=True)


def make_on_message(write_api):
    """Create message handler bound to the synchronous InfluxDB write API."""

    def on_message(client, userdata, msg):
        try:
            data = json.loads(msg.payload.decode("utf-8"))
            if "temp" not in data or "humidity" not in data:
                raise ValueError("Payload wajib memuat 'temp' dan 'humidity'")

            burn_cpu(CPU_BURN_ITER)

            sensor_id = str(data.get("sensor_id", "unknown"))
            zone = str(data.get("zone", "unknown"))
            temp = float(data["temp"])
            hum = float(data["humidity"])
            seq = int(data.get("seq", 0))
            client_ts_ms = int(data.get("timestamp", 0))
            status = "ALERT" if temp > TEMP_THRESHOLD else "NORMAL"

            point = build_influx_point(sensor_id, zone, temp, hum, seq, client_ts_ms, status)
            write_api.write(bucket=INFLUX_BUCKET, record=point)

            print(
                f"[{POD_NAME}][{APP_VERSION}] Saved #{seq} -> {zone} ({sensor_id}): "
                f"{temp}°C, {hum}% [{status}]",
                flush=True,
            )
            if status == "ALERT":
                print(
                    f"[{POD_NAME}][{APP_VERSION}] ALERT! Suhu {zone} ({sensor_id}) "
                    f"melebihi {TEMP_THRESHOLD}°C: {temp}°C",
                    flush=True,
                )
        except Exception as exc:
            print(f"[{POD_NAME}][{APP_VERSION}] Error memproses pesan: {exc}", flush=True)

    return on_message


def wait_for_influxdb(influx_client: InfluxDBClient, retry_interval: float = 2.0) -> bool:
    """Poll InfluxDB readiness endpoint (/ping) every 2s before subscribing to MQTT."""
    while _running:
        try:
            if influx_client.ping():
                print(f"[{POD_NAME}][{APP_VERSION}] InfluxDB siap di {INFLUX_URL} (/ping OK).", flush=True)
                return True
        except Exception as exc:
            print(f"[{POD_NAME}][{APP_VERSION}] Error cek kesiapan InfluxDB: {exc}", flush=True)
        print(f"[{POD_NAME}][{APP_VERSION}] Menunggu InfluxDB {INFLUX_URL} siap...", flush=True)
        time.sleep(retry_interval)
    return False


def handle_sigterm(signum, frame):
    """Remove readiness marker and close clients gracefully on SIGTERM."""
    global _running
    _running = False
    print(f"[{POD_NAME}][{APP_VERSION}] Menerima sinyal {signum}, shutdown...", flush=True)
    set_ready(False)
    if _mqtt_client is not None:
        try:
            _mqtt_client.disconnect()
        except Exception:
            pass
    if _influx_client is not None:
        try:
            _influx_client.close()
        except Exception:
            pass
    sys.exit(0)


def main():
    global _mqtt_client, _influx_client

    set_ready(False)
    signal.signal(signal.SIGTERM, handle_sigterm)
    signal.signal(signal.SIGINT, handle_sigterm)

    if SIMULATE_ALLOC_MB > 0:
        trigger_memory_allocation(SIMULATE_ALLOC_MB)

    _influx_client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
    if not wait_for_influxdb(_influx_client):
        return
    write_api = _influx_client.write_api(write_options=SYNCHRONOUS)

    _mqtt_client = mqtt.Client(
        client_id=f"proc-{POD_NAME}",
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        protocol=mqtt.MQTTv5,
    )
    _mqtt_client.on_connect = on_connect
    _mqtt_client.on_disconnect = on_disconnect
    _mqtt_client.on_message = make_on_message(write_api)

    while _running:
        try:
            _mqtt_client.connect(MQTT_HOST, MQTT_PORT, keepalive=60, clean_start=True)
            break
        except Exception as exc:
            print(f"[{POD_NAME}][{APP_VERSION}] Menunggu Mosquitto {MQTT_HOST}:{MQTT_PORT} ({exc})...", flush=True)
            time.sleep(2)

    if _running:
        _mqtt_client.loop_forever()


if __name__ == "__main__":
    main()
