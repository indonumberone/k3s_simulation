# 5. LANGKAH PERCOBAAN

Praktikum ini terdiri dari sebelas percobaan yang harus dikerjakan berurutan. Percobaan 1 sampai 4 menyiapkan lingkungan dan menjalankan sistem, sedangkan Percobaan 5 sampai 11 menguji fitur-fitur K3s. Catat setiap hasil pengamatan pada Tabel 5.1 di akhir bagian ini.

Beberapa percobaan membutuhkan dua terminal yang terbuka bersamaan. Perintah ditandai dengan **Terminal 1** dan **Terminal 2**. Semua perintah dijalankan dari direktori `~/k3s_iot` kecuali disebutkan lain.

Modul ini dapat dijalankan pada Ubuntu Server 22.04, 24.04, atau 26.04 LTS.

---

## Percobaan 1: Menyiapkan Host, Docker, dan K3s

Percobaan ini menyiapkan VM Ubuntu agar siap menjalankan Docker dan klaster K3s.

**Langkah:**

1. Periksa jumlah CPU, RAM, dan sisa disk pada VM. Pastikan minimal 2 CPU, 4 GB RAM, dan 20 GB disk kosong.

   ```bash
   nproc
   free -h
   df -h /
   ```

   Jika RAM VM hanya 2 GB, buat *swap* 2 GB terlebih dahulu.

   ```bash
   sudo fallocate -l 2G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   ```

2. Pasang paket dasar yang dibutuhkan.

   ```bash
   sudo apt-get update
   sudo apt-get install -y python3 python3-venv python3-pip curl git ca-certificates
   ```

3. Pasang Docker Engine beserta plugin Docker Compose, lalu tambahkan pengguna aktif ke grup `docker` agar Docker dapat dipakai tanpa `sudo`.

   ```bash
   curl -fsSL https://get.docker.com | sudo sh
   sudo usermod -aG docker "$USER"
   ```

4. Aktifkan keanggotaan grup `docker` pada terminal saat ini. Jalankan perintah ini sendirian, karena `newgrp` membuka *shell* baru.

   ```bash
   newgrp docker
   ```

   Setelah itu periksa apakah Docker sudah berjalan.

   ```bash
   docker --version
   docker compose version
   docker ps
   ```

5. Pasang K3s *single-node*. Opsi `--write-kubeconfig-mode 644` membuat berkas konfigurasi klaster dapat dibaca oleh pengguna biasa.

   ```bash
   curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--write-kubeconfig-mode 644" sh -
   ```

6. Salin konfigurasi klaster ke `~/.kube/config` agar perintah `kubectl` dapat dipakai tanpa `sudo`.

   ```bash
   mkdir -p ~/.kube
   sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
   sudo chown "$(id -u):$(id -g)" ~/.kube/config
   chmod 600 ~/.kube/config
   echo 'export KUBECONFIG=~/.kube/config' >> ~/.bashrc
   export KUBECONFIG=~/.kube/config
   ```

7. Pastikan *node* berstatus `Ready` dan semua Pod bawaan K3s di *namespace* `kube-system` berjalan.

   ```bash
   kubectl get nodes
   kubectl get pods -n kube-system
   ```

8. Periksa status *firewall* dengan `sudo ufw status`. Jika UFW aktif, tambahkan aturan berikut sesuai dokumentasi K3s agar jaringan Pod tidak terblokir. Jika UFW tidak aktif, lewati langkah ini.

   ```bash
   sudo ufw allow 22/tcp
   sudo ufw allow 6443/tcp
   sudo ufw allow 80/tcp
   sudo ufw allow 31883/tcp
   sudo ufw allow from 10.42.0.0/16 to any
   sudo ufw allow from 10.43.0.0/16 to any
   ```

**Hasil yang diharapkan:** Perintah `kubectl get nodes` menampilkan satu *node* dengan status `Ready`. Pod `coredns`, `traefik`, `metrics-server`, dan `local-path-provisioner` di `kube-system` berstatus `Running`. Pod dengan awalan `helm-install` berstatus `Completed`, dan itu normal.

---

## Percobaan 2: Menyiapkan Proyek dan Simulator Sensor

Percobaan ini menyiapkan *source code* proyek dan lingkungan Python untuk simulator sensor.

**Langkah:**

1. Unduh *source code* proyek dari GitHub ke folder `~/k3s_iot`, lalu masuk ke direktorinya.

   ```bash
   git clone https://github.com/indonumberone/k3s_simulation.git ~/k3s_iot
   cd ~/k3s_iot
   ls
   ```

   Pastikan terdapat folder `esp32_simulator`, `processor`, `k3s`, `docker-lab`, `grafana`, `scripts`, dan `exports`.

2. Buat *virtual environment* Python untuk simulator, lalu pasang pustaka `paho-mqtt`.

   ```bash
   python3 -m venv esp32_simulator/.venv
   ./esp32_simulator/.venv/bin/pip install --upgrade pip
   ./esp32_simulator/.venv/bin/pip install -r esp32_simulator/requirements.txt
   ```

3. Tampilkan opsi yang tersedia pada simulator.

   ```bash
   ./esp32_simulator/.venv/bin/python esp32_simulator/main.py --help
   ```

   Opsi yang akan sering dipakai adalah `--port` (port broker), `--interval` (jeda antar pengiriman), `--count` (jumlah siklus), `--temp` (memaksa suhu tertentu), `--sensor` (memilih satu sensor), dan `--mode flood` (mengirim data sangat cepat).

4. Beri izin eksekusi pada skrip *build*, lalu periksa skrip ekspor CSV.

   ```bash
   chmod +x scripts/build_and_import.sh
   python3 scripts/export_csv.py --help
   ```

**Hasil yang diharapkan:** Perintah `--help` pada simulator dan skrip ekspor menampilkan daftar opsi tanpa pesan *error*.

---

## Percobaan 3: Lab Pembanding dengan Docker Compose

Sebelum memakai K3s, sistem yang sama dijalankan dengan Docker Compose. Tujuannya adalah membuktikan bahwa kontainer tanpa orkestrator tidak dapat memulihkan dirinya sendiri. Pada lab ini, setiap layanan diatur dengan `restart: "no"` dan broker MQTT dibuka di port `1883`.

**Langkah:**

1. Jalankan seluruh layanan Docker Compose. Proses pertama kali akan memakan waktu karena Docker mengunduh *image* dan membangun *image* `iot-processor:v1`.

   ```bash
   cd ~/k3s_iot/docker-lab
   docker compose up -d --build
   docker compose ps
   ```

   Jika port `3000` sudah dipakai aplikasi lain, jalankan `GRAFANA_PORT=3003 docker compose up -d --build`.

2. Pantau log *worker* sampai muncul baris `Terhubung ke mosquitto:1883`. Setelah baris itu muncul, tekan `Ctrl+C` untuk keluar dari tampilan log.

   ```bash
   docker compose logs -f processor
   ```

3. Kirim 3 siklus data (9 pesan) ke broker Docker di port `1883`, lalu ekspor data dari InfluxDB ke CSV untuk memastikan data tersimpan.

   ```bash
   cd ~/k3s_iot
   ./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --port 1883 --interval 0.5 --count 3
   sleep 2
   python3 scripts/export_csv.py --start -5m --output /tmp/docker_lab_test.csv
   cat /tmp/docker_lab_test.csv
   ```

4. Hapus paksa kontainer *worker*, lalu periksa statusnya.

   ```bash
   docker rm -f "$(docker compose -f docker-lab/docker-compose.yml ps -q processor)"
   docker compose -f docker-lab/docker-compose.yml ps -a
   ```

5. Kirim lagi 1 siklus data dan periksa apakah data baru masih tersimpan.

   ```bash
   ./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --port 1883 --interval 0.5 --count 1
   sleep 2
   python3 scripts/export_csv.py --start -5m --output /tmp/docker_lab_after.csv
   wc -l /tmp/docker_lab_test.csv /tmp/docker_lab_after.csv
   ```

6. Matikan dan hapus seluruh layanan Docker Compose beserta volumenya, agar port `1883`, `8086`, dan `3000` kembali bebas sebelum beralih ke K3s.

   ```bash
   docker compose -f docker-lab/docker-compose.yml down -v
   docker ps -a
   ```

**Hasil yang diharapkan:** Pada langkah 3, berkas CSV berisi 9 baris data dan satu baris judul kolom. Setelah langkah 4, kontainer `processor` hilang dan tidak dibuat ulang oleh Docker. Pada langkah 5, jumlah baris CSV tidak bertambah karena tidak ada *worker* yang memproses pesan baru. Layanan hanya bisa pulih jika operator menjalankan `docker compose up -d` secara manual.

---

## Percobaan 4: Deploy Sistem ke Klaster K3s

Percobaan ini membangun *image worker*, memasukkannya ke K3s, lalu menerapkan seluruh manifest di folder `k3s/`.

**Langkah:**

1. Bangun *image* `iot-processor:v1` dan impor ke `containerd` milik K3s. Langkah ini wajib, karena manifest `03-processor.yaml` memakai `imagePullPolicy: Never`, yang berarti K3s tidak akan mengunduh *image* dari internet.

   ```bash
   cd ~/k3s_iot
   ./scripts/build_and_import.sh
   ```

   Skrip ini membangun *image* dengan Docker, menyimpannya sementara sebagai berkas `.tar`, mengimpornya ke K3s, lalu menghapus berkas `.tar` tersebut. Di akhir, skrip menampilkan daftar *image* di K3s, dan `iot-processor` harus ada di dalamnya.

2. Jika RAM VM hanya 4 GB atau kurang, matikan Docker setelah impor selesai agar RAM tidak terbagi antara Docker dan K3s.

   ```bash
   sudo systemctl disable --now docker docker.socket containerd
   ```

3. Baca isi keenam manifest di folder `k3s/` sebelum diterapkan, dan perhatikan jenis objek di setiap berkas.

   ```bash
   ls k3s/
   ```

   Berkas `00-secrets.yaml` berisi kredensial, `01-mosquitto.yaml` berisi broker MQTT, `02-influxdb.yaml` berisi *database*, `03-processor.yaml` berisi *worker*, `04-grafana.yaml` berisi *dashboard*, dan `05-processor-hpa.yaml` berisi pengaturan *autoscaling*.

4. Terapkan seluruh manifest sekaligus, lalu tunggu sampai semua komponen siap. Batas waktu dibuat 300 detik karena *image* publik diunduh pertama kali.

   ```bash
   kubectl apply -f k3s/
   kubectl rollout status sts/influxdb --timeout=300s
   kubectl rollout status deploy/mosquitto deploy/iot-processor deploy/grafana --timeout=300s
   ```

5. Tampilkan semua objek yang sudah dibuat.

   ```bash
   kubectl get deploy,sts,pods,svc,pvc,hpa,ingress
   ```

6. Periksa log *worker* untuk melihat urutan *startup*-nya.

   ```bash
   kubectl logs -l app=iot-processor --tail=20
   ```

7. Periksa pemakaian CPU dan memori. Jika muncul pesan *error* atau HPA masih menampilkan `<unknown>`, tunggu sekitar satu menit sampai `metrics-server` mengumpulkan data.

   ```bash
   kubectl top nodes
   kubectl top pods
   ```

**Hasil yang diharapkan:** Semua Pod berstatus `Running` dan `READY 1/1`. Ada dua Pod `iot-processor`, satu `influxdb-0`, satu `mosquitto`, dan satu `grafana`. Kedua PVC (`influxdb-data-influxdb-0` dan `grafana-pvc`) berstatus `Bound`. Log *worker* menunjukkan beberapa baris "Menunggu InfluxDB", lalu "InfluxDB siap", lalu *worker* terhubung ke Mosquitto. Ini membuktikan *worker* tidak menyentuh broker sebelum *database* siap.

```
[iot-processor-xxxxx][v1] Menunggu InfluxDB http://influxdb:8086 siap...
[iot-processor-xxxxx][v1] InfluxDB siap di http://influxdb:8086 (/ping OK).
[iot-processor-xxxxx][v1] Terhubung ke mosquitto:1883 | Subscribe=$share/processor-group/datacenter/# | Threshold=27.0°C
```

---

## Percobaan 5: Uji Pipeline End-to-End dan Dashboard Grafana

Percobaan ini memastikan data mengalir dari simulator sampai tampil di Grafana, dan bahwa *worker* menandai suhu di atas 27°C sebagai `ALERT`.

**Langkah:**

1. Kirim 2 siklus data normal, lalu 2 siklus data dengan suhu dipaksa 31,5°C. Simulator kini mengirim ke K3s melalui NodePort `31883`, yang merupakan port bawaan simulator.

   ```bash
   cd ~/k3s_iot
   ./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --interval 0.5 --count 2
   ./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --temp 31.5 --interval 0.5 --count 2
   ```

2. Periksa log *worker*. Perhatikan status setiap pesan, serta nama Pod di awal baris yang menunjukkan Pod mana yang memproses pesan tersebut.

   ```bash
   kubectl logs -l app=iot-processor --tail=20
   ```

3. Cari alamat IP VM, lalu buka Grafana dari *browser* di `http://<IP-VM>`. Masuk dengan *username* `admin` dan *password* `admin123`.

   ```bash
   hostname -I
   ```

   *Dashboard* **IoT Datacenter Monitoring (DHT22)** langsung tampil sebagai halaman utama. Perhatikan keenam panelnya. Jika data belum terlihat, kirim ulang data dengan langkah 1, karena rentang waktu *dashboard* hanya 5 menit terakhir.

4. Verifikasi Grafana dari terminal.

   ```bash
   curl -s -o /dev/null -w "Grafana health HTTP %{http_code}\n" http://localhost/api/health
   curl -s -u admin:admin123 http://localhost/api/dashboards/uid/iot-datacenter | head -c 180; echo
   ```

5. Ekspor data dari InfluxDB ke CSV. Karena InfluxDB memakai Service ClusterIP dan tidak bisa diakses dari luar klaster, akses dibuka sementara dengan `kubectl port-forward`, lalu ditutup kembali setelah ekspor selesai.

   ```bash
   kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
   PF_PID=$!
   sleep 2
   python3 scripts/export_csv.py --start -10m --output /tmp/uji5.csv
   kill $PF_PID
   cat /tmp/uji5.csv
   ```

**Hasil yang diharapkan:** CSV berisi 12 baris. Keenam pesan bersuhu 31,5°C berstatus `ALERT`. Pada pesan normal, sensor `dht22-01` dan `dht22-02` umumnya `NORMAL`. Sensor `dht22-03` (zona `power-ups`) bersuhu dasar tepat 27,0°C, sehingga sekitar separuh pesannya berstatus `ALERT`. Selain itu, setiap sensor punya peluang 10% mengalami lonjakan suhu acak. Kolom `processed_by` berisi nama kedua Pod *worker* secara bergantian, karena Mosquitto membagi pesan secara bergiliran. Perintah `curl` pertama menampilkan `HTTP 200`, dan keenam panel Grafana menampilkan data.

---

## Percobaan 6: Self-Healing

Percobaan ini menguji kemampuan K3s membuat ulang Pod yang hilang secara otomatis. Hasilnya dibandingkan dengan Percobaan 3.

**Langkah:**

1. Di **Terminal 1**, pantau Pod *worker* secara langsung.

   ```bash
   kubectl get pods -l app=iot-processor -w
   ```

2. Di **Terminal 2**, hapus paksa salah satu Pod *worker*.

   ```bash
   kubectl delete pod "$(kubectl get pods -l app=iot-processor -o jsonpath='{.items[0].metadata.name}')"
   ```

3. Amati **Terminal 1**. Catat nama Pod yang dihapus, nama Pod pengganti, dan berapa detik sampai Pod pengganti berstatus `1/1 Running`. Tekan `Ctrl+C` setelah kembali ada dua Pod yang `Running`.

4. Pastikan jumlah Pod kembali sesuai.

   ```bash
   kubectl get pods -l app=iot-processor
   ```

**Hasil yang diharapkan:** Pod yang dihapus berubah menjadi `Terminating` lalu hilang. Pada saat yang sama, langsung muncul Pod baru dengan nama berbeda. Pod baru melewati status `Pending`, `ContainerCreating`, lalu `Running 0/1`, dan akhirnya `Running 1/1` setelah lolos *readiness probe*. Seluruh proses selesai dalam hitungan detik tanpa campur tangan operator. Bandingkan dengan Percobaan 3, ketika *worker* yang dihapus tidak pernah kembali.

---

## Percobaan 7: Scaling dan Shared Subscription

Percobaan ini membuktikan bahwa menambah jumlah *worker* tidak membuat data tersimpan ganda, berkat *shared subscription* MQTT v5.0.

**Langkah:**

1. Tambah jumlah *worker* menjadi 3 replika.

   ```bash
   cd ~/k3s_iot
   kubectl scale deploy/iot-processor --replicas=3
   kubectl rollout status deploy/iot-processor --timeout=120s
   ```

2. Catat waktu mulai, lalu kirim 10 siklus data (30 pesan). Variabel `T_START` dipakai untuk mengambil hanya data dari percobaan ini.

   ```bash
   sleep 1 && T_START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
   ./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --interval 0.1 --count 10
   sleep 2
   ```

3. Ekspor data sejak `T_START`.

   ```bash
   kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
   PF_PID=$!
   sleep 2
   python3 scripts/export_csv.py --start "$T_START" --output /tmp/uji7.csv
   kill $PF_PID
   ```

4. Hitung jumlah baris, jumlah `seq` unik, dan sebaran pesan per Pod.

   ```bash
   python3 -c '
   import csv, collections
   rows = list(csv.DictReader(open("/tmp/uji7.csv")))
   seqs = [int(r["seq"]) for r in rows]
   print("Baris:", len(rows), "| Unik seq:", len(set(seqs)), "| Min..Max:", min(seqs), "..", max(seqs))
   print("Sebaran processed_by:", dict(collections.Counter(r["processed_by"] for r in rows)))
   '
   ```

5. Buka Grafana dan perhatikan panel **Distribusi Beban Worker K3s (processed_by)**.

6. Kembalikan jumlah *worker* ke 2 replika sebelum lanjut.

   ```bash
   kubectl scale deploy/iot-processor --replicas=2
   kubectl rollout status deploy/iot-processor --timeout=120s
   ```

**Hasil yang diharapkan:** Hasil langkah 4 menunjukkan `Baris: 30 | Unik seq: 30 | Min..Max: 1 .. 30`. Artinya setiap pesan tersimpan tepat satu kali walaupun ada tiga *subscriber*. Pesan tersebar merata di ketiga Pod, sekitar 10 pesan per Pod. Seandainya *worker* tidak memakai `$share/`, setiap pesan akan tersimpan tiga kali sehingga jumlah barisnya menjadi 90.

---

## Percobaan 8: Batas Resource dan OOMKilled

Percobaan ini membuktikan bahwa batas memori (*limit*) 128Mi benar-benar ditegakkan oleh kernel. Pod yang melanggar dihentikan, tetapi tidak mengganggu Pod lain.

**Langkah:**

1. Ubah *environment variable* `SIMULATE_ALLOC_MB` menjadi 150. Dengan nilai ini, *worker* baru akan mencoba memakai memori 150 MiB, melebihi *limit*-nya.

   ```bash
   kubectl set env deploy/iot-processor SIMULATE_ALLOC_MB=150
   ```

2. Pantau Pod *worker* selama 10 sampai 15 detik sampai muncul status `OOMKilled` atau `CrashLoopBackOff`, lalu tekan `Ctrl+C`.

   ```bash
   kubectl get pods -l app=iot-processor -w
   ```

3. Periksa semua Pod dan detail penyebab Pod baru dihentikan.

   ```bash
   kubectl get pods
   kubectl describe pod -l app=iot-processor | grep -B 2 -A 8 -E "OOMKilled|Last State"
   ```

4. Kembalikan nilai `SIMULATE_ALLOC_MB` ke 0 agar *worker* kembali normal.

   ```bash
   kubectl set env deploy/iot-processor SIMULATE_ALLOC_MB=0
   kubectl rollout status deploy/iot-processor --timeout=120s
   kubectl get pods
   ```

**Hasil yang diharapkan:** Pod *worker* baru terus dihentikan dengan `Reason: OOMKilled` dan `Exit Code: 137`, lalu berstatus `CrashLoopBackOff`. Dua Pod *worker* lama tetap `Running` dan data tetap diproses. Ini terjadi karena `maxUnavailable: 0`, sehingga Pod lama tidak dimatikan sebelum Pod baru siap. Pod `mosquitto`, `influxdb-0`, dan `grafana` tetap `Running` dengan `RESTARTS` 0.

---

## Percobaan 9: Rolling Update dan Rollback

Percobaan ini memperbarui *worker* dari versi `v1` (ambang 27,0°C) ke `v2` (ambang 32,0°C), lalu mengembalikannya ke `v1`. Selama proses berlangsung, data terus dikirim dengan suhu 29,0°C untuk membuktikan tidak ada pesan yang hilang.

**Langkah:**

1. Di **Terminal 1**, catat waktu mulai lalu jalankan simulator dengan suhu tetap 29,0°C hanya untuk sensor `dht22-01`. Biarkan simulator terus berjalan.

   ```bash
   cd ~/k3s_iot
   sleep 1 && T_START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
   ./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --temp 29.0 --interval 0.5 --sensor dht22-01
   ```

2. Di **Terminal 2**, perbarui *worker* ke versi `v2` dan tunggu sampai selesai.

   ```bash
   kubectl set env deploy/iot-processor TEMP_THRESHOLD=32.0 APP_VERSION=v2
   kubectl rollout status deploy/iot-processor --timeout=120s
   ```

3. Masih di **Terminal 2**, tunggu 5 detik, lihat riwayat versi, lalu kembalikan ke versi sebelumnya.

   ```bash
   sleep 5
   kubectl rollout history deploy/iot-processor
   kubectl rollout undo deploy/iot-processor
   kubectl rollout status deploy/iot-processor --timeout=120s
   ```

   Perintah `rollout undo` menampilkan peringatan `resource deployments/iot-processor was previously managed with 'kubectl apply'`. Peringatan ini normal dan tidak menghentikan proses *rollback*.

4. Kembali ke **Terminal 1**. Tunggu beberapa detik, lalu tekan `Ctrl+C` untuk menghentikan simulator. Di terminal yang sama, ekspor data sejak `T_START`.

   ```bash
   kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
   PF_PID=$!
   sleep 2
   python3 scripts/export_csv.py --start "$T_START" --output /tmp/uji9.csv
   kill $PF_PID
   ```

5. Periksa apakah ada `seq` yang hilang, dan bagaimana sebaran versi serta status pesan.

   ```bash
   python3 -c '
   import csv, collections
   rows = [r for r in csv.DictReader(open("/tmp/uji9.csv")) if r["sensor_id"] == "dht22-01"]
   seqs = sorted(int(r["seq"]) for r in rows)
   gapless = bool(seqs) and (seqs == list(range(1, len(seqs) + 1)))
   print("Total:", len(rows), "| Gapless:", gapless)
   print("Distribusi (app_version, status):", dict(collections.Counter((r["app_version"], r["status"]) for r in rows)))
   '
   ```

**Hasil yang diharapkan:** Hasil langkah 5 menunjukkan `Gapless: True`, artinya tidak ada satu pun pesan yang hilang selama *update* dan *rollback*. Pesan yang diproses `v1` berstatus `ALERT` (29,0 > 27,0), sedangkan pesan yang diproses `v2` berstatus `NORMAL` (29,0 < 32,0). Perubahan status ini juga terlihat di panel log Grafana. `kubectl rollout history` menampilkan beberapa *revision*, dan setelah `undo` *worker* kembali ke `v1`.

---

## Percobaan 10: Persistensi Data dengan PVC

Percobaan ini membuktikan bahwa data InfluxDB tidak hilang walaupun Pod *database*, Grafana, dan *worker* dihapus bersamaan.

**Langkah:**

1. Ekspor seluruh data sebelum Pod dihapus. Tutup *port-forward* sebelum lanjut, karena Pod `influxdb-0` akan dihapus.

   ```bash
   cd ~/k3s_iot
   kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
   PF_PID=$!
   sleep 2
   python3 scripts/export_csv.py --start 0 --output /tmp/pre_uji10.csv
   kill $PF_PID
   ```

2. Hapus Pod `influxdb-0`, Pod Grafana, dan satu Pod *worker* sekaligus, lalu tunggu semuanya pulih.

   ```bash
   kubectl delete pod influxdb-0 \
     "$(kubectl get pod -l app=grafana -o jsonpath='{.items[0].metadata.name}')" \
     "$(kubectl get pod -l app=iot-processor -o jsonpath='{.items[0].metadata.name}')"
   kubectl rollout status sts/influxdb deploy/grafana deploy/iot-processor --timeout=180s
   ```

3. Periksa log *worker* baru dan status PVC.

   ```bash
   kubectl logs -l app=iot-processor --tail=20
   kubectl get pvc,pods
   ```

4. Ekspor ulang seluruh data dan bandingkan jumlah barisnya.

   ```bash
   kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
   PF_PID=$!
   sleep 2
   python3 scripts/export_csv.py --start 0 --output /tmp/post_uji10.csv
   kill $PF_PID
   wc -l /tmp/pre_uji10.csv /tmp/post_uji10.csv
   ```

5. Buka kembali Grafana di *browser*. Login dan *dashboard* masih tersedia tanpa perlu diatur ulang.

**Hasil yang diharapkan:** Semua Pod kembali `Running` dalam beberapa belas detik. Pod InfluxDB yang baru tetap bernama `influxdb-0`, dan PVC tetap `Bound`. Log *worker* baru menampilkan `InfluxDB siap ... (/ping OK)` sebelum `Terhubung ke mosquitto:1883`. Jika InfluxDB belum siap saat *worker* menyala, baris itu didahului beberapa baris "Menunggu InfluxDB". Jumlah baris CSV sebelum dan sesudah penghapusan sama persis, jadi tidak ada data yang hilang.

---

## Percobaan 11: Autoscaling dengan HPA dan Ekspor CSV Akhir

Percobaan ini membebani *worker* dengan trafik tinggi agar HPA menambah jumlah Pod secara otomatis dari 2 hingga 6, lalu menguranginya kembali ketika beban turun.

**Langkah:**

1. Tambahkan beban komputasi pada setiap pesan dengan mengatur `CPU_BURN_ITER`. Perubahan ini membuat Pod *worker* diganti, sehingga HPA perlu waktu untuk membaca metrik Pod baru. Jika kolom `TARGETS` masih `<unknown>`, tunggu 30 sampai 60 detik lalu jalankan ulang `kubectl get hpa iot-processor-hpa` sampai muncul persentase.

   ```bash
   cd ~/k3s_iot
   kubectl set env deploy/iot-processor CPU_BURN_ITER=15000
   kubectl rollout status deploy/iot-processor --timeout=120s
   kubectl get hpa iot-processor-hpa
   ```

2. Jalankan dua simulator dalam mode *flood* di latar belakang. Lognya diarahkan ke berkas agar tidak memenuhi layar.

   ```bash
   ./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --mode flood --client-id flood-1 > /tmp/flood1.log 2>&1 &
   F1=$!
   ./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --mode flood --client-id flood-2 > /tmp/flood2.log 2>&1 &
   F2=$!
   ```

3. Pantau HPA. Catat persentase CPU tertinggi dan jumlah replika maksimum. Tekan `Ctrl+C` setelah `REPLICAS` mencapai 6, biasanya dalam 1 sampai 2 menit.

   ```bash
   kubectl get hpa iot-processor-hpa -w
   ```

4. Hentikan kedua simulator, kembalikan `CPU_BURN_ITER` ke 0, lalu pantau HPA sampai `REPLICAS` kembali ke 2. Setelah itu tekan `Ctrl+C`.

   ```bash
   kill $F1 $F2
   kubectl set env deploy/iot-processor CPU_BURN_ITER=0
   kubectl rollout status deploy/iot-processor --timeout=120s
   kubectl get hpa iot-processor-hpa -w
   ```

5. Ekspor seluruh isi *bucket* ke berkas CSV akhir.

   ```bash
   kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
   PF_PID=$!
   sleep 2
   python3 scripts/export_csv.py --start 0 --output exports/sensor_data.csv
   kill $PF_PID
   head -n 10 exports/sensor_data.csv
   wc -l exports/sensor_data.csv
   ```

**Hasil yang diharapkan:** Dalam kurang dari satu menit setelah *flood* dimulai, kolom `TARGETS` naik hingga ratusan persen (misalnya `cpu: 401%/50%`). HPA lalu menaikkan replika ke 6. Kenaikannya bisa langsung dari 2 ke 6, karena hasil rumus HPA, ceil(2 × 401 / 50) = 17, melebihi batas `maxReplicas` sehingga dipotong menjadi 6. Panel distribusi beban di Grafana menampilkan lebih banyak nama Pod. Setelah beban dihentikan, CPU turun ke sekitar 10%, dan jumlah replika turun bertahap (misalnya 6 ke 3 lalu ke 2) dalam sekitar satu menit. Berkas `exports/sensor_data.csv` berisi seluruh data praktikum dengan 9 kolom: `timestamp`, `sensor_id`, `zone`, `temperature`, `humidity`, `processed_by`, `app_version`, `status`, dan `seq`.

---

## Tabel Pengamatan

**Tabel 5.1 Lembar Pengamatan Praktikum**

| Percobaan | Aksi Utama | Hasil Pengamatan | Bukti |
|---|---|---|---|
| 3. Docker Compose | `docker rm -f processor` | Status *worker* setelah dihapus: ______ ; Pulih otomatis? (Ya/Tidak) | Screenshot `docker compose ps -a` |
| 4. Deploy K3s | `kubectl apply -f k3s/` | Jumlah Pod `Running`: ______ ; Status PVC: ______ | Screenshot `kubectl get ...` |
| 5. End-to-End | `--temp 31.5 --count 2` | Jumlah baris CSV: ______ ; Jumlah `ALERT`: ______ ; Panel Grafana tampil: ___ / 6 | Screenshot Grafana |
| 6. Self-Healing | `kubectl delete pod` | Pod lama / baru: ______ / ______ ; Waktu pulih: ______ detik | Screenshot `get pods -w` |
| 7. Shared Subscription | `--replicas=3`, `--count 10` | Baris / unik: ______ / ______ ; Sebaran 3 Pod: ___ / ___ / ___ | Screenshot panel distribusi |
| 8. OOMKilled | `SIMULATE_ALLOC_MB=150` | Reason: ______ ; Exit Code: ______ ; Restart Pod lain: ______ | Screenshot `describe pod` |
| 9. Rolling Update | `v1 → v2 → undo` | Total pesan: ______ ; Gapless: (Ya/Tidak) ; v1 ALERT / v2 NORMAL: ___ / ___ | Screenshot panel log |
| 10. Persistensi PVC | `delete pod influxdb-0 ...` | Baris sebelum / sesudah: ______ / ______ | Screenshot `get pvc,pods` |
| 11. HPA | `CPU_BURN_ITER=15000` + *flood* | CPU puncak: ______ % ; Replika maks / akhir: ___ / ___ ; Total baris CSV: ______ | Screenshot `get hpa -w` |

---

## Penanganan Masalah

**Tabel 5.2 Masalah yang Sering Terjadi**

| Gejala | Penyebab | Solusi |
|---|---|---|
| Pod `iot-processor` berstatus `ErrImageNeverPull` | *Image* `iot-processor:v1` belum diimpor ke K3s | Jalankan `./scripts/build_and_import.sh`, lalu `kubectl rollout restart deploy/iot-processor` |
| Simulator terus menampilkan `Menunggu broker` | Pod Mosquitto belum siap atau port 31883 terblokir | Periksa `kubectl get pods -l app=mosquitto` dan aturan UFW pada Percobaan 1 |
| HPA menampilkan `<unknown>` | `metrics-server` belum mengumpulkan data | Tunggu sekitar 1 menit, lalu periksa dengan `kubectl top pods` |
| PVC berstatus `Pending` | `local-path` baru membuat volume ketika Pod pemakainya dijadwalkan | Normal, PVC menjadi `Bound` setelah Pod berjalan |
| Grafana `502 Bad Gateway` atau `kubectl top` `401 Unauthorized` setelah VM di-*suspend* | Jam VM bergeser sehingga token layanan dianggap belum berlaku | `kubectl delete pod -n kube-system -l app.kubernetes.io/name=traefik` dan `kubectl delete pod -n kube-system -l k8s-app=metrics-server` |
| `port-forward` gagal karena port 8086 sudah dipakai | Lab Docker Compose masih berjalan, atau `port-forward` lama belum ditutup | Jalankan `docker compose -f docker-lab/docker-compose.yml down -v` atau `pkill -f "port-forward svc/influxdb"` |
