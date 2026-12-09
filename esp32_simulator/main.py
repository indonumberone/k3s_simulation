import argparse
import json
import random
import signal
import sys
import time
import paho.mqtt.client as mqtt

DEFAULT_SENSORS = [
    {"sensor_id": "dht22-01", "zone": "core-network", "base_temp": 23.0, "base_hum": 48.0},
    {"sensor_id": "dht22-02", "zone": "storage-area", "base_temp": 25.5, "base_hum": 45.0},
    {"sensor_id": "dht22-03", "zone": "power-ups", "base_temp": 27.0, "base_hum": 43.0},
]

_running = True


def _handle_signal(signum, frame):
    """Stop the simulation loop cleanly on SIGINT/SIGTERM."""
    global _running
    _running = False


def parse_args():
    """Parse CLI arguments for normal, deterministic overheat, and flood modes."""
    parser = argparse.ArgumentParser(description="Simulator Sensor DHT22 Datacenter (MQTT v5.0)")
    parser.add_argument("--broker", default="127.0.0.1", help="Alamat broker MQTT")
    parser.add_argument("--port", type=int, default=31883, help="Port broker (31883 K3s NodePort, 1883 Docker)")
    parser.add_argument("--interval", type=float, default=2.0, help="Interval antar siklus kirim (detik)")
    parser.add_argument("--mode", choices=["normal", "flood"], default="normal", help="Mode kirim data")
    parser.add_argument("--temp", type=float, default=None, help="Override suhu dasar (C) untuk uji deterministik")
    parser.add_argument("--humidity", type=float, default=None, help="Override kelembapan dasar (persen)")
    parser.add_argument(
        "--sensor",
        choices=["all", "dht22-01", "dht22-02", "dht22-03"],
        default="all",
        help="Pilih semua sensor atau satu sensor tertentu",
    )
    parser.add_argument("--client-id", default="esp32-sim-01", help="MQTT Client ID simulator")
    parser.add_argument("--count", type=int, default=0, help="Jumlah siklus kirim (0 = tak terbatas)")
    return parser.parse_args()


def on_connect(client, userdata, flags, reason_code, properties):
    """Log MQTT connection status."""
    if reason_code.is_failure:
        print(f"[SIM] Gagal terhubung ke broker: {reason_code}", flush=True)
    else:
        print("[SIM] Terhubung ke broker Mosquitto (MQTT v5.0).", flush=True)


def build_reading(sensor: dict, seq: int, temp_override, hum_override, allow_spikes: bool) -> dict:
    """Generate one sensor reading payload with sequence number and millisecond timestamp."""
    base_temp = temp_override if temp_override is not None else sensor["base_temp"]
    base_hum = hum_override if hum_override is not None else sensor["base_hum"]

    if temp_override is not None:
        temp = round(base_temp + random.uniform(-0.2, 0.2), 1)
    else:
        temp = round(base_temp + random.uniform(-1.2, 1.5), 1)
        if allow_spikes and random.random() < 0.1:
            temp = round(temp + random.uniform(2.5, 4.5), 1)

    hum = round(base_hum + random.uniform(-3.0, 3.0), 1)
    return {
        "sensor_id": sensor["sensor_id"],
        "zone": sensor["zone"],
        "seq": seq,
        "temp": temp,
        "humidity": hum,
        "timestamp": int(time.time() * 1000),
    }


def main():
    args = parse_args()
    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    sensors = (
        DEFAULT_SENSORS
        if args.sensor == "all"
        else [s for s in DEFAULT_SENSORS if s["sensor_id"] == args.sensor]
    )
    interval = 0.02 if args.mode == "flood" else args.interval

    client = mqtt.Client(
        client_id=args.client_id,
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        protocol=mqtt.MQTTv5,
    )
    client.on_connect = on_connect

    while _running:
        try:
            client.connect(args.broker, args.port, keepalive=60, clean_start=True)
            break
        except Exception as exc:
            print(f"[SIM] Menunggu broker {args.broker}:{args.port} ({exc})...", flush=True)
            time.sleep(2)

    if not _running:
        return

    client.loop_start()
    print(
        f"[SIM] Berjalan -> {args.broker}:{args.port} | mode={args.mode} | "
        f"interval={interval}s | sensors={[s['sensor_id'] for s in sensors]}",
        flush=True,
    )

    seq = 0
    cycles = 0
    try:
        while _running:
            cycles += 1
            for sensor in sensors:
                if not _running:
                    break
                seq += 1
                reading = build_reading(
                    sensor,
                    seq=seq,
                    temp_override=args.temp,
                    hum_override=args.humidity,
                    allow_spikes=(args.temp is None),
                )
                topic = f"datacenter/{sensor['zone']}/{sensor['sensor_id']}"
                info = client.publish(topic, json.dumps(reading), qos=1)
                if args.mode == "normal" or seq % 50 == 0:
                    print(f"[PUBLISH #{seq}] (rc={info.rc}) {topic} -> {reading}", flush=True)

            if args.mode == "normal":
                print("-" * 60, flush=True)
            if args.count > 0 and cycles >= args.count:
                break
            time.sleep(interval)
    finally:
        print("\n[SIM] Simulator dihentikan dengan aman.", flush=True)
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
