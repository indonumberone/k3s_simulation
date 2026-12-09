# Edge IoT Datacenter Monitoring di K3s (`k3s_iot`)

Sistem pemantauan suhu dan kelembapan ruang server (*datacenter*) berbasis edge computing yang berjalan di klaster **Kubernetes ringan (K3s)** dengan pipeline **MQTT v5.0 → Worker Processor (Python) → InfluxDB 2.7 → Grafana 13.3.2**.

## Arsitektur Sistem

```text
[ Host / Perangkat Edge ]                 [ K3s Single-Node Cluster ]
+-------------------------+  MQTT v5.0    +----------------------------------+
| esp32_simulator/main.py | ------------> | Service: mosquitto (NodePort)    |
| - 3 Sensor DHT22        | 127.0.0.1     | :31883 -> Pod mosquitto:1883     |
| - Normal / Flood Mode   | :31883 (QoS1) +-----------------+----------------+
+-------------------------+                                 | $share/processor-group/datacenter/#
                                                            v
                                          +----------------------------------+
                                          | Deployment: iot-processor (HPA)  |
                                          | - Replicas: 2..6 (min 2, max 6)  |
                                          | - Tag processed_by, app_version  |
                                          +-----------------+----------------+
                                                            | InfluxDB Line Protocol
                                                            v
                                          +----------------------------------+
                                          | StatefulSet: influxdb-0          |
                                          | - Service: ClusterIP :8086       |
                                          | - PVC: influxdb-data (1Gi)       |
                                          +-----------------+----------------+
                                                            | Flux Query (Internal DNS)
                                                            v
                                          +----------------------------------+
                                          | Deployment: grafana (Recreate)   |
                                          | - Provisioned + PVC (1Gi)        |
                                          | - Ingress Traefik (:80)          |
                                          +----------------------------------+
```

## Struktur Direktori

- `esp32_simulator/` — Simulator 3 sensor DHT22 (`dht22-01` `core-network`, `dht22-02` `storage-area`, `dht22-03` `power-ups`) mendukung mode normal, deterministik suhu, dan *flood* (`main.py`, `requirements.txt`).
- `processor/` — Worker MQTT v5.0 *Shared Subscription* yang memeriksa kesiapan InfluxDB (`/ping`) saat startup, mengevaluasi ambang suhu (`TEMP_THRESHOLD`), menandai versi (`APP_VERSION`), dan menulis ke InfluxDB (`Dockerfile`, `processor.py`, `requirements.txt`).
- `k3s/` — Seluruh manifest deklaratif Kubernetes/K3s:
  - `00-secrets.yaml` — Secret kredensial InfluxDB dan Grafana.
  - `01-mosquitto.yaml` — Broker `eclipse-mosquitto:2.0` (`NodePort 31883`, config di `/etc/mosquitto/mosquitto.conf`, resource limits, readiness/liveness probes).
  - `02-influxdb.yaml` — `StatefulSet` `influxdb:2.7` dengan PVC `1Gi` (`local-path`), `ClusterIP` internal, dan `appArmorProfile: Unconfined`.
  - `03-processor.yaml` — `Deployment` `iot-processor` (`RollingUpdate` `maxUnavailable: 0`, `readinessProbe` `/tmp/mqtt_ready`, resource limits).
  - `04-grafana.yaml` — `Deployment` `grafana/grafana:13.3.2` (`strategy: Recreate`, PVC `1Gi`, ConfigMap provisioning datasource + dashboard `now-5m`, probes, Ingress).
  - `05-processor-hpa.yaml` — `HorizontalPodAutoscaler` (`minReplicas: 2`, `maxReplicas: 6`, target CPU `50%`).
- `grafana/dashboards/iot-datacenter.json` — Salinan JSON dashboard Grafana terbaca manusia yang selaras dengan `ConfigMap` di `k3s/04-grafana.yaml`.
- `docker-lab/` — Lab pembanding *non-orchestrated container* menggunakan Docker Compose (`docker-compose.yml`, `mosquitto.conf`, provisioning Grafana, `README.md`).
- `scripts/` — Utilitas reproduksibilitas:
  - `build_and_import.sh` — Build image `iot-processor:v1`, impor ke `containerd` K3s, dan bersihkan `.tar` sementara otomatis.
  - `export_csv.py` — Ekspor bucket `data-sensor` InfluxDB ke berkas CSV 9 kolom terstruktur.
- `examples/sample_sensor_data.csv` — Sampel referensi 18 baris hasil ekspor CSV terverifikasi.
- `exports/` — Direktori penyimpanan output ekspor CSV lokal (diabaikan oleh `.gitignore`).
- `docs/` — Bahan modul praktikum:
  - [docs/DASAR_TEORI.md](docs/DASAR_TEORI.md) — Dasar teori: edge computing, kontainer, Kubernetes, K3s, MQTT, InfluxDB, dan Grafana.
  - [docs/TUGAS_PENDAHULUAN.md](docs/TUGAS_PENDAHULUAN.md) — Tiga soal tugas pendahuluan.
  - [docs/LANGKAH_PERCOBAAN.md](docs/LANGKAH_PERCOBAAN.md) — Sebelas percobaan dari instalasi sampai uji HPA, lembar pengamatan, dan penanganan masalah.
  - `docs/gambar-dasar-teori/` — Gambar referensi dasar teori (SVG/WebP asli dan versi PNG).

## Quick Start

```bash
# 0. Unduh proyek
git clone https://github.com/indonumberone/k3s_simulation.git ~/k3s_iot
cd ~/k3s_iot

# 1. Siapkan virtual environment simulator (sekali di host baru)
python3 -m venv esp32_simulator/.venv
esp32_simulator/.venv/bin/pip install -r esp32_simulator/requirements.txt

# 2. Build & impor image lokal ke containerd K3s
./scripts/build_and_import.sh

# 3. Terapkan seluruh manifest K3s
kubectl apply -f k3s/
kubectl rollout status deploy/mosquitto deploy/iot-processor deploy/grafana --timeout=180s
kubectl rollout status sts/influxdb --timeout=180s
kubectl get deploy,sts,pods,svc,pvc,hpa,ingress

# 4. Jalankan simulator (port default NodePort 31883)
./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py

# 5. (Opsional) Ekspor data InfluxDB ke CSV via port-forward
kubectl port-forward svc/influxdb 8086:8086 &
python3 scripts/export_csv.py --start -1h --output exports/sensor_data_latest.csv
```

## Akses Layanan & Kredensial Default

| Layanan | URL | Kredensial / Catatan |
| :--- | :--- | :--- |
| **Grafana** | `http://localhost` (atau `http://<IP-NODE>`) | `admin` / `admin123` (via Traefik `Ingress` port `80`) |
| **InfluxDB UI** | `http://localhost:8086` *(via `port-forward`)* | `admin` / `admin12345` \| Org: `iot-org` \| Bucket: `data-sensor` \| Token: `token-rahasia-kamu` |
| **Mosquitto MQTT** | `127.0.0.1:31883` | `NodePort` `31883` $\rightarrow$ `1883` (tanpa auth untuk lab lokal) |

Untuk panduan praktikum langkah demi langkah dan lembar pengamatan, lihat [docs/LANGKAH_PERCOBAAN.md](docs/LANGKAH_PERCOBAAN.md).

## Catatan Ubuntu 26.04

Manifest `01-mosquitto.yaml` dan `02-influxdb.yaml` sudah disesuaikan untuk AppArmor bawaan Ubuntu 26.04. Mosquitto membaca konfigurasi dari `/etc/mosquitto/mosquitto.conf`, satu-satunya lokasi yang diizinkan oleh profil AppArmor `mosquitto` milik host. Pod InfluxDB memakai `appArmorProfile: Unconfined`, karena profil AppArmor kontainer menolak sinyal antar-proses yang dibutuhkan skrip inisialisasi InfluxDB.
