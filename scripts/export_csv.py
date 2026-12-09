#!/usr/bin/env python3
"""Ekspor telemetri DHT22 dari bucket InfluxDB ke berkas CSV terstruktur."""

import argparse
import csv
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

CSV_COLUMNS = [
    "timestamp",
    "sensor_id",
    "zone",
    "temperature",
    "humidity",
    "processed_by",
    "app_version",
    "status",
    "seq",
]

_SAFE_FLUX_EXPR = re.compile(r"^[A-Za-z0-9_.:+-]+$")


def parse_args() -> argparse.Namespace:
    """Parse argumen CLI untuk koneksi InfluxDB, rentang waktu, dan output CSV."""
    parser = argparse.ArgumentParser(
        description="Ekspor data telemetri InfluxDB (bucket data-sensor) ke CSV.",
    )
    parser.add_argument(
        "--url",
        default=os.getenv("INFLUX_URL", "http://localhost:8086"),
        help="URL endpoint InfluxDB (default: http://localhost:8086)",
    )
    parser.add_argument(
        "--org",
        default=os.getenv("INFLUX_ORG", "iot-org"),
        help="Nama organisasi InfluxDB (default: iot-org)",
    )
    parser.add_argument(
        "--bucket",
        default=os.getenv("INFLUX_BUCKET", "data-sensor"),
        help="Nama bucket sumber (default: data-sensor)",
    )
    parser.add_argument(
        "--token",
        default=os.getenv("INFLUX_TOKEN", "token-rahasia-kamu"),
        help="Token autentikasi InfluxDB (default: env INFLUX_TOKEN / token-rahasia-kamu)",
    )
    parser.add_argument(
        "--start",
        default="0",
        help="Batas awal rentang Flux, mis. -15m, -1h, -24h, 2026-12-08T00:00:00Z, atau 0 untuk semua (default: 0)",
    )
    parser.add_argument(
        "--output",
        default="exports/sensor_data.csv",
        help="Path file CSV keluaran (default: exports/sensor_data.csv)",
    )
    return parser.parse_args()


def _escape_flux_string(value: str) -> str:
    """Escape backslash dan tanda kutip ganda untuk literal string Flux."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def build_flux_query(bucket: str, start: str) -> str:
    """Susun query Flux untuk mengekspor seluruh pengukuran server_room terurut waktu."""
    if not _SAFE_FLUX_EXPR.match(start):
        raise ValueError(f"Format --start tidak valid untuk Flux: {start!r}")

    safe_bucket = _escape_flux_string(bucket)
    return (
        f'from(bucket: "{safe_bucket}")\n'
        f"  |> range(start: {start})\n"
        '  |> filter(fn: (r) => r._measurement == "server_room")\n'
        '  |> filter(fn: (r) => r._field == "temperature" or r._field == "humidity" or r._field == "seq")\n'
        '  |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")\n'
        "  |> group()\n"
        '  |> sort(columns: ["_time"])\n'
        '  |> rename(columns: {_time: "timestamp"})\n'
        '  |> keep(columns: ["timestamp", "sensor_id", "zone", "temperature", "humidity", "processed_by", "app_version", "status", "seq"])'
    )


def query_influx_csv(url: str, org: str, token: str, flux_query: str):
    """Kirim permintaan Flux ke API /api/v2/query InfluxDB dan kembalikan response stream."""
    base_url = url.rstrip("/")
    query_params = urllib.parse.urlencode({"org": org})
    endpoint = f"{base_url}/api/v2/query?{query_params}"

    payload = json.dumps({"query": flux_query, "type": "flux"}).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Token {token}",
            "Content-Type": "application/json",
            "Accept": "application/csv",
        },
    )
    return urllib.request.urlopen(req, timeout=120)


def convert_annotated_csv(lines, output_path: str) -> int:
    """Konversi stream CSV beranotasi InfluxDB menjadi CSV standar dengan kolom tetap."""
    output_dir = os.path.dirname(os.path.abspath(output_path))
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    row_count = 0
    current_headers = None

    with open(output_path, "w", encoding="utf-8", newline="") as out_file:
        writer = csv.writer(out_file, lineterminator="\n")
        writer.writerow(CSV_COLUMNS)

        reader = csv.reader(lines)
        for row in reader:
            if not row or all(cell == "" for cell in row):
                current_headers = None
                continue
            if row[0].startswith("#"):
                continue
            if current_headers is None:
                current_headers = row
                continue

            record = dict(zip(current_headers, row))
            writer.writerow([record.get(col, "") for col in CSV_COLUMNS])
            row_count += 1

    return row_count


def main() -> int:
    """Jalankan ekspor CSV dari InfluxDB dan laporkan jumlah baris yang tersimpan."""
    args = parse_args()
    try:
        flux_query = build_flux_query(args.bucket, args.start)
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    try:
        with query_influx_csv(args.url, args.org, args.token, flux_query) as resp:
            text_stream = (line.decode("utf-8") for line in resp)
            row_count = convert_annotated_csv(text_stream, args.output)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace").strip()
        print(f"[ERROR] HTTP {exc.code} dari InfluxDB: {detail}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(
            f"[ERROR] Gagal terhubung ke InfluxDB di {args.url}: {exc.reason}\n"
            "Pastikan port-forward aktif jika mengakses K3s: "
            "kubectl port-forward svc/influxdb 8086:8086",
            file=sys.stderr,
        )
        return 1

    print(f"[OK] Berhasil mengekspor {row_count} baris ke {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
