# 4. TUGAS PENDAHULUAN

1. Jelaskan perbedaan antara menjalankan aplikasi menggunakan *Virtual Machine*, kontainer Docker, dan klaster K3s. Mengapa K3s lebih cocok dipakai di perangkat *edge* dibandingkan Kubernetes standar? Sebutkan minimal tiga perbedaan K3s dengan Kubernetes standar.

2. Pada praktikum ini, InfluxDB dijalankan sebagai StatefulSet dengan Service bertipe ClusterIP, sedangkan Mosquitto dijalankan sebagai Deployment dengan Service bertipe NodePort. Jelaskan alasan pemilihan kedua konfigurasi tersebut, dan apa yang terjadi pada data InfluxDB jika Pod `influxdb-0` dihapus ketika tidak menggunakan PVC.

3. Misalkan `iot-processor` berjalan dengan 3 replika dan setiap Pod *subscribe* ke topik `datacenter/#` tanpa *shared subscription*.
   a. Apa yang terjadi pada data yang tersimpan di InfluxDB? Jelaskan bagaimana *shared subscription* `$share/processor-group/datacenter/#` mengatasi masalah tersebut.
   b. Saat mode *flood*, 2 Pod `iot-processor` memakai CPU rata-rata 150% dari *request*-nya, dengan target HPA 50%. Hitung jumlah replika yang akan dibuat oleh HPA, dan jelaskan apakah hasilnya dibatasi oleh `maxReplicas: 6`.
