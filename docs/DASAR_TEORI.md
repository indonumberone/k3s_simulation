# 3. DASAR TEORI

## 3.1 Edge Computing

*Edge computing* adalah pendekatan komputasi yang memproses data di dekat sumbernya, misalnya di server lokal atau *gateway*, alih-alih mengirim semuanya ke *cloud*. Karena data diolah di lokasi, latensi menjadi lebih rendah, pemakaian *bandwidth* internet berkurang, dan sistem tetap bisa bekerja ketika koneksi ke *cloud* terputus.

Konsekuensinya, perangkat *edge* umumnya memiliki CPU, RAM, dan penyimpanan yang terbatas. Perangkat lunak yang berjalan di atasnya harus ringan dan mampu bekerja tanpa diawasi terus-menerus. Pada praktikum ini, perangkat *edge* diwakili oleh satu VM Ubuntu yang berperan sebagai server monitoring ruang server (*datacenter*). VM ini menerima data suhu dan kelembapan dari sensor, memprosesnya, menyimpannya, lalu menampilkannya dalam *dashboard*.

## 3.2 Virtualisasi dan Kontainer

Cara menjalankan aplikasi di server berkembang dalam tiga tahap. Pada *traditional deployment*, aplikasi dipasang langsung di sistem operasi. Semua aplikasi berbagi *library* yang sama sehingga mudah terjadi konflik versi, dan satu aplikasi yang boros sumber daya dapat mengganggu aplikasi lain di server yang sama.

Tahap berikutnya adalah *virtualized deployment*. Setiap aplikasi dijalankan di dalam *Virtual Machine* (VM) yang memiliki sistem operasinya sendiri di atas *hypervisor*. Isolasinya kuat, tetapi setiap VM harus membawa satu sistem operasi lengkap sehingga boros RAM dan disk, serta lambat dinyalakan.

Tahap terakhir adalah *container deployment*. Aplikasi dikemas bersama *library* dan dependensinya ke dalam sebuah kontainer, lalu dijalankan oleh *container runtime*. Berbeda dengan VM, semua kontainer berbagi kernel sistem operasi host sehingga jauh lebih ringan dan dapat dinyalakan dalam hitungan detik. Walaupun berbagi kernel, setiap kontainer tetap terisolasi berkat dua fitur kernel Linux: *namespaces* yang memisahkan proses, jaringan, dan sistem berkas, serta *cgroups* yang membatasi pemakaian CPU dan memori setiap kontainer.

![Gambar 3.1 Evolusi deployment aplikasi](gambar-dasar-teori/png/01-evolusi-deployment-vm-container.png)

*Gambar 3.1 Evolusi deployment aplikasi: tradisional, virtualisasi, dan kontainer (Sumber: [kubernetes.io](https://kubernetes.io/docs/concepts/overview/))*

## 3.3 Docker dan Docker Compose

Docker adalah platform yang paling banyak digunakan untuk membangun dan menjalankan kontainer. Prosesnya dimulai dari *Dockerfile*, yaitu berkas berisi instruksi untuk menyusun sebuah *image*. *Image* adalah cetakan aplikasi yang bersifat *read-only* dan memuat semua yang dibutuhkan aplikasi untuk berjalan. Ketika *image* dijalankan, terbentuklah sebuah *container*. Pada praktikum ini, *worker* pemroses data dibangun dari `processor/Dockerfile` dengan *image* dasar `python:3.11-slim` dan menghasilkan *image* `iot-processor:v1`.

Aplikasi IoT biasanya terdiri dari beberapa layanan yang saling terhubung, seperti broker, *database*, dan *dashboard*. Docker Compose memudahkan hal ini dengan mendefinisikan semua layanan dalam satu berkas `docker-compose.yml`, sehingga seluruh layanan dapat dijalankan dengan satu perintah.

Meski praktis, Docker dan Docker Compose hanya mengelola kontainer di satu host dan tidak memiliki pengawas yang terus memastikan sistem berjalan sesuai rencana. *Restart policy* pada Docker memang dapat menyalakan ulang kontainer yang mati, tetapi Docker tidak dapat menambah jumlah kontainer secara otomatis saat beban naik. Docker juga tidak memiliki mekanisme *rolling update* untuk memperbarui aplikasi tanpa menghentikan layanan. Keterbatasan inilah yang akan dibuktikan pada lab pembanding `docker-lab/` sebelum beralih ke K3s.

## 3.4 Orkestrasi Kontainer dan Kubernetes

Ketika jumlah kontainer bertambah, mengelolanya satu per satu menjadi sulit. Orkestrasi kontainer adalah otomatisasi pengelolaan kontainer, mulai dari penempatan (*deploy*), penambahan kapasitas (*scaling*), pengaturan jaringan, hingga pemulihan ketika terjadi kegagalan. Kubernetes, yang sering disingkat K8s, adalah platform orkestrasi kontainer yang paling banyak digunakan saat ini.

Kubernetes bekerja secara deklaratif. Pengguna tidak memberi perintah langkah demi langkah, melainkan menuliskan kondisi yang diinginkan (*desired state*) dalam berkas YAML, misalnya "aplikasi ini harus selalu berjalan dengan dua Pod". Kubernetes kemudian terus membandingkan kondisi aktual klaster dengan *desired state* tersebut dan memperbaiki setiap perbedaan yang ditemukan. Proses berulang ini disebut *reconciliation loop*, dan menjadi dasar kemampuan Kubernetes memulihkan dirinya sendiri.

Sebuah klaster Kubernetes terdiri atas *control plane* dan *node*. *Control plane* berperan sebagai otak klaster. Di dalamnya, `kube-apiserver` menjadi pintu masuk semua perintah, termasuk perintah `kubectl` yang diketik pengguna. Seluruh *state* klaster disimpan di `etcd`, sebuah *database key-value*. `kube-scheduler` bertugas memilih *node* tempat Pod baru dijalankan, sedangkan `kube-controller-manager` menjalankan berbagai *controller* yang menjaga agar *desired state* terpenuhi, misalnya memastikan jumlah replika selalu sesuai.

*Node* adalah mesin tempat aplikasi benar-benar berjalan. Setiap *node* menjalankan `kubelet`, yaitu agen yang menerima perintah dari *control plane* lalu menjalankan dan memantau Pod. Selain itu ada `kube-proxy` yang mengatur aturan jaringan agar Service dapat diakses, serta *container runtime* seperti `containerd` yang menjalankan kontainer.

![Gambar 3.2 Komponen klaster Kubernetes](gambar-dasar-teori/png/02-komponen-kubernetes.png)

*Gambar 3.2 Komponen klaster Kubernetes (Sumber: [kubernetes.io](https://kubernetes.io/docs/concepts/overview/components/))*

Pada Kubernetes standar, misalnya yang dipasang dengan `kubeadm`, setiap komponen di atas berjalan sebagai proses terpisah dan membutuhkan `etcd` tersendiri. Konfigurasi ini cocok untuk *data center* besar, tetapi terlalu berat untuk perangkat *edge* dengan sumber daya terbatas.

## 3.5 K3s

K3s adalah distribusi Kubernetes ringan yang tetap kompatibel penuh dengan Kubernetes standar, sehingga manifest YAML dan perintah `kubectl` yang sama tetap dapat digunakan. K3s dirancang untuk lingkungan dengan sumber daya terbatas seperti *edge*, IoT, perangkat ARM, dan lingkungan pengembangan. Namanya berasal dari gagasan "setengah ukuran Kubernetes": Kubernetes adalah kata sepuluh huruf yang disingkat K8s, maka sesuatu yang berukuran setengahnya menjadi kata lima huruf, K3s.

K3s menjadi ringan karena tiga keputusan desain. Pertama, seluruh komponen *control plane* dikemas ke dalam satu biner berukuran kurang dari 100 MB dan berjalan sebagai satu proses. Kedua, K3s secara bawaan menyimpan *state* klaster di SQLite melalui lapisan penerjemah bernama Kine, sehingga tidak perlu menjalankan `etcd`; pilihan `etcd`, MySQL, atau PostgreSQL tetap tersedia untuk klaster yang lebih besar. Ketiga, K3s bersifat *batteries included*, artinya komponen pendukung yang pada Kubernetes standar harus dipasang terpisah sudah tersedia sejak instalasi. Hasilnya, sebuah server K3s cukup membutuhkan minimal 2 *core* CPU dan 2 GB RAM, sedangkan *agent* cukup 1 *core* dan 512 MB RAM.

K3s membagi *node* menjadi dua jenis. *Server node* menjalankan *control plane* dan *datastore*, sedangkan *agent node* hanya menjalankan *workload* aplikasi. Keduanya sama-sama menjalankan `kubelet`, `containerd`, dan Flannel. Praktikum ini memakai konfigurasi *single-server*, yaitu satu *node* yang berperan sebagai server sekaligus menjalankan seluruh aplikasi, dengan *database* SQLite bawaan.

![Gambar 3.3 Cara kerja K3s](gambar-dasar-teori/png/03-cara-kerja-k3s.png)

*Gambar 3.3 Cara kerja K3s: komponen dalam proses server dan agent (Sumber: [docs.k3s.io](https://docs.k3s.io/architecture))*

![Gambar 3.4 Arsitektur K3s single-server](gambar-dasar-teori/png/04-k3s-single-server.png)

*Gambar 3.4 Arsitektur K3s single-server dengan embedded SQLite (Sumber: [docs.k3s.io](https://docs.k3s.io/architecture))*

Beberapa komponen bawaan K3s berperan langsung dalam praktikum ini. `containerd` menjalankan seluruh Pod, dan *image* `iot-processor:v1` yang dibangun dengan Docker harus diimpor ke dalamnya terlebih dahulu. Flannel menyediakan jaringan antar-Pod, sedangkan CoreDNS menyediakan DNS internal sehingga Pod dapat memanggil layanan lain cukup dengan namanya, misalnya `mosquitto` atau `influxdb`. Traefik berperan sebagai *Ingress controller* yang membuka akses ke Grafana melalui port 80. `local-path-provisioner` menyediakan penyimpanan permanen di disk *node* untuk InfluxDB dan Grafana. Terakhir, `metrics-server` mengumpulkan data pemakaian CPU dan memori setiap Pod, yang dibutuhkan oleh HPA dan perintah `kubectl top`.

## 3.6 Objek Kubernetes yang Digunakan

Di Kubernetes, setiap komponen sistem didefinisikan sebagai objek di dalam berkas YAML. Seluruh manifest praktikum ini berada di folder `k3s/`.

Pod adalah unit terkecil di Kubernetes. Satu Pod berisi satu atau lebih kontainer yang berbagi alamat IP dan penyimpanan. Pod jarang dibuat secara langsung, karena biasanya dikelola oleh objek yang lebih tinggi. Deployment digunakan untuk aplikasi *stateless*, yaitu aplikasi yang tidak menyimpan data penting di dalam dirinya. Deployment mengatur jumlah replika Pod, membuat ulang Pod yang mati, dan menjalankan *rolling update*. Pada praktikum ini, Mosquitto, `iot-processor`, dan Grafana dijalankan sebagai Deployment. Untuk aplikasi *stateful* seperti *database*, digunakan StatefulSet. StatefulSet memberi nama yang tetap kepada setiap Pod, misalnya `influxdb-0`, dan memasangkan penyimpanan yang sama setiap kali Pod tersebut dibuat ulang. Karena alasan inilah InfluxDB dijalankan sebagai StatefulSet.

Setiap kali dibuat ulang, Pod mendapat alamat IP baru. Agar aplikasi lain tetap dapat menemukannya, digunakan Service yang memiliki nama dan alamat tetap, lalu meneruskan trafik ke Pod yang sedang aktif. Service bertipe ClusterIP hanya dapat diakses dari dalam klaster. Tipe ini dipakai oleh InfluxDB (`influxdb:8086`) agar *database* tidak terbuka ke luar. Service bertipe NodePort membuka sebuah port pada *node* dalam rentang 30000–32767 sehingga dapat diakses dari luar klaster. Tipe ini dipakai oleh Mosquitto pada port 31883 agar simulator di host dapat mengirim data. Untuk akses HTTP dari luar, digunakan Ingress, yaitu aturan *routing* yang dijalankan oleh *Ingress controller* Traefik. Grafana diakses melalui Ingress pada port 80.

![Gambar 3.5 Alur Ingress](gambar-dasar-teori/png/05-ingress.png)

*Gambar 3.5 Alur trafik dari client melalui Ingress dan Service menuju Pod (Sumber: [kubernetes.io](https://kubernetes.io/docs/concepts/services-networking/ingress/))*

Konfigurasi aplikasi disimpan terpisah dari *image* menggunakan ConfigMap dan Secret. ConfigMap menyimpan konfigurasi yang tidak rahasia, seperti `mosquitto.conf` serta definisi *data source* dan *dashboard* Grafana. Secret menyimpan data sensitif seperti token InfluxDB dan *password* Grafana. Perlu diingat bahwa Secret hanya di-*encode* dengan base64, bukan dienkripsi, sehingga siapa pun yang memiliki akses ke klaster tetap dapat membacanya.

Data yang ditulis di dalam kontainer akan hilang ketika Pod dihapus. Untuk menyimpan data secara permanen, digunakan PersistentVolumeClaim (PVC), yaitu permintaan penyimpanan dengan ukuran tertentu yang dipenuhi otomatis oleh `local-path-provisioner`. InfluxDB dan Grafana masing-masing menggunakan PVC berukuran 1 Gi. Objek terakhir adalah HorizontalPodAutoscaler (HPA), yang mengubah jumlah replika sebuah Deployment secara otomatis berdasarkan beban CPU. HPA dipasang pada `iot-processor` dengan rentang 2 sampai 6 Pod.

## 3.7 Probe dan Batas Resource

Kubernetes perlu mengetahui apakah sebuah kontainer sehat. Untuk itu `kubelet` menjalankan pemeriksaan berkala yang disebut *probe*. *Readiness probe* memeriksa apakah Pod sudah siap bekerja. Jika gagal, Pod dianggap belum siap, tetapi tidak di-*restart*. Pada `iot-processor`, *readiness probe* memeriksa keberadaan file `/tmp/mqtt_ready` yang baru dibuat setelah Pod berhasil terhubung dan *subscribe* ke broker MQTT. *Liveness probe* memeriksa apakah kontainer masih hidup. Jika gagal berulang kali, kontainer di-*restart* oleh Kubernetes.

Setiap kontainer juga diberi jatah sumber daya melalui *requests* dan *limits*. *Requests* adalah jatah minimum yang dijamin. Nilai ini dipakai *scheduler* untuk memilih *node*, dan dipakai HPA sebagai acuan persentase pemakaian CPU. *Limits* adalah batas maksimum yang boleh dipakai, dan diterapkan melalui *cgroups*. Kontainer yang memakai CPU melebihi *limit* hanya akan diperlambat (*throttled*). Sebaliknya, kontainer yang memakai memori melebihi *limit* akan dihentikan paksa oleh kernel dengan status `OOMKilled` dan *exit code* 137, yaitu 128 ditambah nomor sinyal SIGKILL (9). Pada praktikum ini, `iot-processor` memiliki *request* 50m CPU dan 64Mi memori, serta *limit* 200m CPU dan 128Mi memori.

## 3.8 Mekanisme Kendali K3s

Ada empat mekanisme kendali yang akan diuji dalam percobaan. Yang pertama adalah *self-healing*. Deployment selalu menjaga agar jumlah Pod sama dengan nilai `replicas` yang ditulis di manifest. Jika sebuah Pod dihapus atau mengalami *crash*, *controller* langsung membuat Pod pengganti tanpa campur tangan manusia.

Mekanisme kedua adalah *rolling update* dan *rollback*. Saat versi aplikasi diperbarui, Deployment tidak mematikan semua Pod sekaligus, melainkan menggantinya secara bertahap. Pada `iot-processor` digunakan pengaturan `maxSurge: 1` dan `maxUnavailable: 0`. Artinya, satu Pod versi baru dibuat dan harus lolos *readiness probe* terlebih dahulu, baru kemudian satu Pod lama dimatikan. Dengan cara ini selalu ada Pod yang melayani sehingga layanan tidak pernah berhenti. Jika versi baru ternyata bermasalah, perintah `kubectl rollout undo` mengembalikan Deployment ke versi sebelumnya.

![Gambar 3.6 Rolling update](gambar-dasar-teori/png/06-rolling-update-2.png)

*Gambar 3.6 Rolling update: Pod versi baru menggantikan Pod lama secara bertahap (Sumber: [kubernetes.io](https://kubernetes.io/docs/tutorials/kubernetes-basics/update/update-intro/))*

Mekanisme ketiga adalah *Horizontal Pod Autoscaler*. Setiap 15 detik, HPA mengambil data pemakaian CPU dari `metrics-server`, lalu menghitung jumlah replika yang dibutuhkan dengan rumus berikut.

```
desiredReplicas = ceil( currentReplicas × currentMetricValue / desiredMetricValue )
```

Sebagai contoh, jika saat ini ada 2 Pod dengan rata-rata pemakaian CPU 100% dari *request*, sedangkan targetnya 50%, maka jumlah Pod yang dibutuhkan adalah ceil(2 × 100 / 50) = 4 Pod. Pada praktikum ini jumlah Pod dibatasi antara 2 dan 6. Ketika beban turun, HPA menunggu selama 30 detik (`stabilizationWindowSeconds`) sebelum mengurangi Pod, agar jumlah Pod tidak naik-turun terlalu cepat.

Mekanisme keempat adalah persistensi data. Karena data di dalam kontainer hilang saat Pod dihapus, StatefulSet InfluxDB memasang PVC ke Pod `influxdb-0`. Penyimpanan ini disediakan oleh `local-path-provisioner` di disk *node*, tepatnya di direktori `/var/lib/rancher/k3s/storage`. Ketika Pod dibuat ulang, PVC yang sama dipasang kembali sehingga data lama tetap utuh.

## 3.9 MQTT

MQTT (*Message Queuing Telemetry Transport*) adalah protokol komunikasi ringan yang dirancang untuk perangkat IoT dengan sumber daya dan jaringan terbatas. MQTT berjalan di atas TCP pada port 1883 dan distandarkan oleh OASIS. Versi yang digunakan pada praktikum ini adalah MQTT v5.0.

MQTT menggunakan pola *publish/subscribe*. Pengirim data disebut *publisher*, penerima data disebut *subscriber*, dan di antara keduanya terdapat *broker*. *Publisher* tidak mengirim data langsung ke *subscriber*, melainkan ke broker dengan menyertakan sebuah *topic*. Broker kemudian meneruskan pesan tersebut ke semua *subscriber* yang berlangganan *topic* itu. Dengan pola ini *publisher* dan *subscriber* tidak perlu saling mengenal, sehingga keduanya dapat ditambah atau diganti tanpa saling memengaruhi. Pada praktikum ini, `esp32_simulator` berperan sebagai *publisher*, `iot-processor` sebagai *subscriber*, dan Eclipse Mosquitto sebagai broker.

![Gambar 3.7 Pola publish/subscribe MQTT](gambar-dasar-teori/png/07-mqtt-publish-subscribe.png)

*Gambar 3.7 Pola publish/subscribe pada MQTT (Sumber: [HiveMQ](https://www.hivemq.com/blog/mqtt-essentials-part2-publish-subscribe/))*

*Topic* adalah alamat pesan yang tersusun bertingkat dengan pemisah garis miring, misalnya `datacenter/core-network/dht22-01`. Saat *subscribe*, dapat digunakan *wildcard*. Tanda `+` mewakili tepat satu tingkat, sehingga `datacenter/+/dht22-01` cocok dengan sensor `dht22-01` di zona mana pun. Tanda `#` mewakili semua tingkat di bawahnya, sehingga `datacenter/#` menerima seluruh data sensor.

MQTT menyediakan tiga tingkat jaminan pengiriman yang disebut *Quality of Service* (QoS). Pada QoS 0, pesan dikirim sekali tanpa konfirmasi sehingga bisa hilang. Pada QoS 1, penerima wajib membalas dengan paket PUBACK; jika balasan tidak diterima, pesan dikirim ulang. QoS 1 menjamin pesan sampai minimal satu kali, tetapi pesan yang sama bisa diterima lebih dari sekali. Pada QoS 2, pengiriman melalui empat tahap (PUBLISH, PUBREC, PUBREL, PUBCOMP) sehingga pesan dijamin sampai tepat satu kali, dengan biaya *overhead* yang lebih besar. Praktikum ini menggunakan QoS 1 sebagai titik tengah antara keandalan dan efisiensi.

![Gambar 3.8 Alur QoS 1](gambar-dasar-teori/png/08-mqtt-qos1.png)

*Gambar 3.8 Alur pengiriman QoS 1: PUBLISH dibalas PUBACK (Sumber: [HiveMQ](https://www.hivemq.com/blog/mqtt-essentials-part-6-mqtt-quality-of-service-levels/))*

MQTT v5.0 memperkenalkan fitur *shared subscription* dengan format `$share/<nama-grup>/<topic>`. Pada *subscription* biasa, setiap *subscriber* menerima semua pesan. Jika `iot-processor` dijalankan tiga replika dengan *subscription* biasa, setiap data akan diproses dan disimpan tiga kali. Pada *shared subscription*, broker membagi pesan di antara anggota grup sehingga setiap pesan hanya diterima oleh satu anggota. Fitur inilah yang membuat `iot-processor` dapat di-*scale*: semua Pod *subscribe* ke `$share/processor-group/datacenter/#`, beban terbagi rata, dan tidak ada data ganda. Pod yang memproses setiap pesan dicatat pada tag `processed_by` di InfluxDB.

![Gambar 3.9 Shared subscription](gambar-dasar-teori/png/09-mqtt-shared-subscription.png)

*Gambar 3.9 Shared subscription: setiap pesan dikirim ke satu anggota dalam grup (Sumber: [HiveMQ](https://www.hivemq.com/blog/mqtt5-essentials-part7-shared-subscriptions/))*

## 3.10 InfluxDB

InfluxDB adalah *time-series database*, yaitu *database* yang dioptimalkan untuk data yang selalu disertai waktu, seperti hasil pembacaan sensor. Praktikum ini menggunakan InfluxDB versi 2.7.

Data di InfluxDB diatur dalam beberapa tingkatan. *Organization* adalah ruang kerja pengguna, dalam praktikum ini `iot-org`. Di dalamnya terdapat *bucket*, yaitu tempat penyimpanan data, dalam praktikum ini `data-sensor`. Setiap data dikelompokkan ke dalam *measurement* yang mirip dengan tabel pada *database* relasional; seluruh data sensor disimpan di *measurement* `server_room`. Setiap baris data terdiri dari *tag*, *field*, dan *timestamp*. *Tag* adalah pasangan *key-value* yang diindeks dan digunakan untuk menyaring atau mengelompokkan data, seperti `sensor_id`, `zone`, `status`, `processed_by`, dan `app_version`. *Field* adalah nilai hasil pengukuran yang tidak diindeks, seperti `temperature`, `humidity`, dan `seq`. *Timestamp* adalah waktu data dicatat, yang pada praktikum ini diisi otomatis oleh InfluxDB saat data ditulis.

Data ditulis ke InfluxDB dalam format *line protocol*. Bagian sebelum spasi pertama berisi *measurement* dan *tag*, sedangkan bagian setelahnya berisi *field*. Contohnya sebagai berikut.

```
server_room,sensor_id=dht22-01,zone=core-network,status=NORMAL temperature=23.4,humidity=47.9,seq=12i
```

Pemilihan antara *tag* dan *field* berpengaruh besar pada kinerja. Setiap kombinasi nilai *tag* membentuk satu seri data yang disimpan di indeks. Nilai yang terus berubah tanpa batas, seperti nomor urut `seq`, harus disimpan sebagai *field*. Jika disimpan sebagai *tag*, setiap pesan baru akan membentuk seri baru, dan memori InfluxDB akan terus membengkak.

Untuk membaca data, InfluxDB 2.x menggunakan bahasa kueri Flux. Kueri berikut mengambil data suhu lima menit terakhir dari *bucket* `data-sensor`.

```
from(bucket: "data-sensor")
  |> range(start: -5m)
  |> filter(fn: (r) => r._measurement == "server_room" and r._field == "temperature")
```

## 3.11 Grafana

Grafana adalah platform visualisasi *open source* yang menampilkan data dari berbagai sumber dalam bentuk grafik. Grafana terhubung ke sebuah *data source*, dalam praktikum ini InfluxDB, lalu menjalankan kueri Flux dan menampilkan hasilnya sebagai panel di dalam *dashboard*.

Pada praktikum ini, *data source* dan *dashboard* tidak dibuat manual lewat antarmuka web, melainkan dipasang dengan cara *provisioning*, yaitu didefinisikan dalam ConfigMap. Dengan cara ini keduanya otomatis tersedia setiap kali Pod Grafana berjalan, dan konfigurasinya dapat disimpan bersama kode. *Dashboard* yang disediakan berisi enam panel: suhu terkini per zona, kelembapan terkini per zona, tren suhu dengan garis ambang 27°C, tren kelembapan, distribusi beban *worker* berdasarkan `processed_by`, serta log telemetri dan *alert* terbaru.

Deployment Grafana menggunakan strategi `Recreate`, bukan `RollingUpdate`. Dengan strategi ini Pod lama dimatikan terlebih dahulu sebelum Pod baru dibuat, sehingga tidak ada dua Pod Grafana yang memakai volume dan *database* internal yang sama secara bersamaan.

## 3.12 Arsitektur Sistem Praktikum

Seluruh konsep di atas digabungkan menjadi satu *pipeline* monitoring. Simulator `esp32_simulator` di host mensimulasikan tiga sensor DHT22 yang ditempatkan di zona `core-network`, `storage-area`, dan `power-ups`. Simulator mengirim data suhu dan kelembapan dalam format JSON ke Mosquitto melalui NodePort 31883 dengan QoS 1. Mosquitto kemudian membagikan setiap pesan ke salah satu Pod `iot-processor` melalui *shared subscription*.

Pod `iot-processor` memeriksa suhu pada setiap pesan dan menandainya sebagai `ALERT` jika melebihi 27°C, atau `NORMAL` jika tidak. Data tersebut lalu ditulis ke InfluxDB melalui Service ClusterIP `influxdb:8086`. Grafana membaca data dari InfluxDB menggunakan kueri Flux, dan pengguna membuka *dashboard* Grafana dari *browser* melalui Ingress Traefik di port 80.

Selama sistem berjalan, HPA menambah atau mengurangi jumlah Pod `iot-processor` antara 2 sampai 6 sesuai beban CPU, Deployment memulihkan Pod yang mati secara otomatis, dan PVC menjaga data InfluxDB serta Grafana tetap tersimpan walaupun Pod dibuat ulang.

![Gambar 3.10 Arsitektur sistem praktikum](gambar-dasar-teori/png/10-arsitektur-sistem-praktikum.png)

*Gambar 3.10 Arsitektur sistem monitoring suhu datacenter di K3s (Sumber: dokumentasi pribadi)*

## Referensi

1. K3s Project. *K3s – Lightweight Kubernetes*. https://docs.k3s.io/
2. K3s Project. *Architecture*. https://docs.k3s.io/architecture
3. K3s Project. *Requirements*. https://docs.k3s.io/installation/requirements
4. The Kubernetes Authors. *Overview*. https://kubernetes.io/docs/concepts/overview/
5. The Kubernetes Authors. *Kubernetes Components*. https://kubernetes.io/docs/concepts/overview/components/
6. The Kubernetes Authors. *Ingress*. https://kubernetes.io/docs/concepts/services-networking/ingress/
7. The Kubernetes Authors. *Performing a Rolling Update*. https://kubernetes.io/docs/tutorials/kubernetes-basics/update/update-intro/
8. The Kubernetes Authors. *Horizontal Pod Autoscaling*. https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/
9. HiveMQ. *MQTT Essentials Part 2: Publish & Subscribe*. https://www.hivemq.com/blog/mqtt-essentials-part2-publish-subscribe/
10. HiveMQ. *MQTT Essentials Part 6: Quality of Service Levels*. https://www.hivemq.com/blog/mqtt-essentials-part-6-mqtt-quality-of-service-levels/
11. HiveMQ. *MQTT 5 Essentials Part 7: Shared Subscriptions*. https://www.hivemq.com/blog/mqtt5-essentials-part7-shared-subscriptions/
