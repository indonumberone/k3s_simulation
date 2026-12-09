# Lab Pembanding: Docker Compose (*Non-Orchestrated Container*)

Direktori ini menjalankan pipeline `k3s_iot` yang identik (Mosquitto, `iot-processor`, InfluxDB 2.7, dan Grafana 13.3.2) menggunakan **Docker Compose** tanpa orkestrator Kubernetes/K3s. Tujuannya adalah membuktikan keterbatasan kontainer tunggal tanpa *control plane* (*self-healing*, *rolling update*, dan *HPA*).

## 1. Menjalankan Stack Docker Compose

```bash
cd docker-lab
docker compose up -d --build
docker compose ps
```

> **Catatan Port:** Jika port `3000` di host sudah dipakai aplikasi lain, jalankan dengan override port, misalnya `GRAFANA_PORT=3003 docker compose up -d --build`.

Jalankan simulator mengarah ke port MQTT Docker (`1883`, bukan `31883`):

```bash
cd ..
./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --port 1883 --interval 1 --count 5
```

Buka Grafana di `http://localhost:3000` (`admin` / `admin123`).

## 2. Eksperimen Pembanding: Hapus Worker (`docker rm -f`)

Pada Docker Compose murni dengan `restart: "no"`, tidak ada *reconciliation loop*:

```bash
docker compose logs -f processor
# Di terminal lain:
docker rm -f docker-lab-processor-1
docker compose ps -a
```

**Hasil yang diamati:** Kontainer worker berhenti dan hilang permanen (`0` worker berjalan). Data baru dari simulator tidak diproses sampai operator menjalankan `docker compose up -d` secara manual—berbeda dengan K3s `ReplicaSet` yang memulihkan Pod otomatis dalam ~4 detik.

## 3. Pembersihan Wajib Sebelum Beralih ke K3s

Hentikan stack Docker Lab terlebih dahulu agar port `8086` dan RAM tidak bentrok:

```bash
cd docker-lab
docker compose down -v
```

**Penting pada VM dengan RAM terbatas (2–4 GB):** Setelah selesai melakukan build/impor image ke K3s, matikan daemon Docker agar RAM tidak habis berbagi antara Docker dan K3s `containerd`:

```bash
sudo systemctl disable --now docker docker.socket containerd
```
