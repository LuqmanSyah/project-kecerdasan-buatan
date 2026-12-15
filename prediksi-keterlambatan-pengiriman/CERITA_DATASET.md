# Cerita dataset Olist

[Notebook Feature Engineering](notebooks/Feature_Engineering.ipynb) mengolah tabel mentah Olist menjadi [dataset fitur](data/dataset_fitur.csv.gz) untuk eksperimen dan notebook utama. Alurnya dimulai dari pertanyaan tentang informasi apa yang sudah bisa diketahui saat pembeli checkout.

## Berangkat dari tabel mentah

Data yang dipakai adalah [Brazilian E-Commerce Public Dataset by Olist, versi 2](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce/versions/2), yang mencatat transaksi e-commerce di Brasil pada 2016–2018. Notebook membaca delapan tabel yang memuat pesanan, barang dalam pesanan, produk, pembeli, penjual, pembayaran, geolokasi, dan terjemahan kategori produk. Tanggal di tabel pesanan dan barang dibaca sebagai datetime agar bisa dibandingkan dan dihitung selisihnya.

Tabel pesanan berisi 99.441 baris dan tabel barang berisi 112.650 baris. Karena satu pesanan bisa memuat beberapa barang dari penjual berbeda, rincian barang nantinya diringkas berdasarkan identitas pesanan.

## Membuat label dari pesanan yang sudah sampai

Ada 96.478 pesanan berstatus `delivered`. Dari jumlah itu, 96.470 memiliki tanggal sampai dan tanggal estimasi yang lengkap. Pesanan diberi label terlambat jika tanggal sampainya lewat dari tanggal estimasi. Jam kedatangan diabaikan sehingga pesanan yang tiba pada hari estimasi tetap dianggap tepat waktu.

Hasilnya, 89.936 pesanan tepat waktu (93,2269%) dan 6.534 terlambat (6,7731%). Karena kelas terlambat jauh lebih kecil, model yang selalu menebak tepat waktu bisa terlihat akurat meski tidak mendeteksi keterlambatan. Ketimpangan ini menjadi alasan notebook utama memakai Average Precision (AP).

![Distribusi kelas pesanan](images/distribusi_kelas.png)

## Menempatkan pesanan di peta

Titik geolokasi disaring berdasarkan batas lintang dan bujur Brasil. Notebook mengambil median koordinat per prefix kode pos dan memakai median negara bagian ketika prefix tidak ditemukan. Referensinya mencakup 19.010 prefix kode pos dan 27 negara bagian. Referensi yang sama dipakai untuk mencari koordinat pembeli dan penjual.

Setelah lokasi dipasangkan ke setiap baris barang, jarak garis lurus dari penjual ke pembeli dihitung dengan rumus Haversine. Baris barang juga ditandai jika negara bagian penjual berbeda dari negara bagian pembeli. Kedua informasi ini kemudian diringkas untuk pesanan dengan beberapa penjual.

Peta di bawah memakai koordinat yang sama. Pembeli berasal dari 14.994 prefix kode pos dan tersebar sampai ke utara dan barat Brasil. Penjual hanya berasal dari 2.246 prefix dan menumpuk di tenggara, terutama di sekitar São Paulo. Sebanyak 70,89% pesanan memiliki penjual utama di negara bagian SP, sehingga sebagian besar pesanan ke wilayah utara dan timur laut harus menempuh jarak jauh.

![Sebaran lokasi pembeli dan penjual](images/peta_sebaran_lokasi.png)

Dua contoh dari aplikasi memperlihatkan rentang jaraknya. Pesanan dari prefix `01310` ke `04029`, sama-sama di kota São Paulo, berjarak 4,60 km. Pesanan dari `01310` ke `65010` di São Luís, Maranhão, berjarak 2.352,51 km. Jarak ini adalah garis lurus antara dua titik median koordinat, sehingga lebih pendek dari jarak tempuh jalan yang sebenarnya.

![Contoh rute pengiriman dari São Paulo](images/peta_contoh_rute.png)

Sebagai pembanding, Google Maps memberi jarak tempuh mobil 2.941 km untuk rute dari kode pos 01310-000 di São Paulo ke 65010-000 di São Luís, atau sekitar 1,25 kali jarak garis lurus. Model tidak memakai jarak jalan karena hanya membutuhkan koordinat yang tersedia di data. Jarak garis lurus sudah cukup untuk membedakan pesanan dekat dan jauh.

<img src="images/google_maps_rute_sp_ma.png" alt="Rute mobil São Paulo ke São Luís di Google Maps" width="45%">

*Sumber: Google Maps, data peta ©2026 Google. Screenshot diambil pada 15 Desember 2026.*

## Merangkum barang menjadi satu baris per pesanan

Kategori produk diterjemahkan, dengan `unknown` sebagai cadangan jika terjemahannya kosong. Berat diubah ke kilogram dan volume dihitung dari dimensi barang dalam liter. Setiap pesanan kemudian diringkas menjadi jumlah barang dan penjual unik, total harga, ongkir, berat dan volume, jarak penjual terjauh, indikator adanya penjual di negara bagian lain, serta batas kirim paling awal. Jika semua barang dalam pesanan kehilangan data berat atau volume, total untuk ukuran tersebut tetap kosong. Kategori serta negara bagian penjual diambil dari barang termahal, yang penjualnya dianggap sebagai penjual utama.

Untuk pembayaran, metode dari catatan bernilai terbesar dipakai bersama jumlah metode unik dan cicilan maksimum. Jika catatan pembayaran kosong, notebook mengisi metode dengan `not_defined` serta memakai satu metode dan satu cicilan sebagai nilai default. Dari waktu pembelian, notebook mengambil bulan, hari dalam minggu, dan jam, lalu menghitung estimasi hari serta selisih waktu menuju batas kirim. Ongkir total juga dibagi dengan harga total untuk memperoleh rasio ongkir.

Volume pesanan 7 hari dihitung dari seluruh catatan pembelian sebelum checkout, dengan mengecualikan pesanan pada timestamp yang sama. Riwayat penjual utama dirangkum menurut waktu sampai. Dengan `merge_asof`, tiap checkout mengambil catatan terbaru dari penjual yang sama, selama catatan itu sudah diketahui sebelum checkout. Jumlah pesanan yang sudah sampai dan yang terlambat dipakai untuk memperbarui rasio keterlambatan penjual. Smoothing memakai rasio awal 0,07 dan bobot awal 10 agar riwayat yang masih sedikit punya nilai awal.

## Memeriksa hasil penggabungan

Setelah diurutkan menurut waktu pembelian, hasilnya berisi 96.470 pesanan dengan `order_id` unik dan 23 fitur kandidat. Berat total dan volume total masing-masing memiliki 16 nilai kosong. Fitur lainnya lengkap. Median jarak penjual terjauh adalah 436,9195 km dan median estimasi pengiriman adalah 24 hari.

## Memeriksa ketersediaan fitur saat checkout

Alamat, isi pesanan, katalog, rincian biaya, pilihan pembayaran, dan estimasi tiba menyediakan sebagian besar kandidat fitur. Volume pesanan memerlukan catatan pembelian sebelumnya. Riwayat penjual memerlukan catatan kedatangan yang sudah tersedia sebelum checkout, termasuk kedatangan selama periode evaluasi jika sudah diketahui ketika pesanan berikutnya dibuat.

Ketersediaan `batas_kirim_hari` diragukan. Dari 96.456 pesanan yang memiliki timestamp persetujuan pembayaran dan batas kirim, 76.165 (78,9635%) memiliki batas kirim tepat pada kelipatan 24 jam sejak persetujuan. Pola ini mendukung dugaan bahwa batas kirim ditetapkan setelah persetujuan pembayaran.

Tanggal sampai dipakai untuk membuat label, menghitung riwayat penjual, dan memeriksa cutoff training. Status akhir dipakai untuk menyaring pesanan, sedangkan tanggal persetujuan dipakai untuk audit batas kirim. Tanggal sampai, status akhir, tanggal persetujuan, tanggal serah ke kurir, dan ulasan dikeluarkan dari input model. Notebook menyimpan identitas pesanan, timestamp pembelian, kedatangan dan estimasi, label, serta nilai asli fitur kandidat tanpa kolom indeks di [data/dataset_fitur.csv.gz](data/dataset_fitur.csv.gz).

## Melihat pola keterlambatan

Grafik menurut bulan pembelian memperlihatkan lonjakan pada awal 2018, diikuti penurunan tajam menjelang pertengahan tahun. Perubahan ini memberi alasan untuk menguji model pada pesanan dari periode berikutnya.

![Keterlambatan per bulan pembelian](images/keterlambatan_per_bulan.png)

Pada pengelompokan menurut jarak penjual terjauh, persentase keterlambatan meningkat dari kelompok terdekat ke kelompok terjauh. Kelompok sampai 50 km memiliki persentase terendah, sementara kelompok di atas 1.000 km memiliki persentase tertinggi. Jarak pun menjadi salah satu fitur yang diuji pada tahap pemilihan fitur.

![Keterlambatan menurut kelompok jarak penjual terjauh](images/keterlambatan_jarak.png)

Pola yang sama terlihat jika keterlambatan dipetakan menurut negara bagian pembeli. SP memiliki pesanan terbanyak (40.494) dengan persentase terlambat 4,49%, dekat dengan pusat penjual. Persentase tertinggi ada di timur laut, seperti AL (21,41%), MA (17,43%), dan SE (15,22%). RJ juga cukup tinggi (12,11%) meski letaknya dekat dengan São Paulo, sehingga jarak bukan satu-satunya faktor. Beberapa negara bagian di utara seperti AM, AP, dan RO memiliki persentase rendah, tetapi jumlah pesanannya kurang dari 250 sehingga angkanya mudah berubah. Karena itu negara bagian pembeli tetap dipakai sebagai fitur bersama jarak.

![Keterlambatan pesanan menurut negara bagian pembeli](images/peta_keterlambatan_negara_bagian.png)

## Memilih 10 fitur logistik

Eksperimen feature selection membandingkan subset dari 23 fitur kandidat. Skenario G yang dipilih berisi delapan fitur numerik, yaitu jarak penjual terjauh, indikator adanya penjual di negara bagian lain, jumlah barang, jumlah penjual, berat total, volume total, ongkir total, dan estimasi hari. Dua fitur kategori melengkapinya, yaitu negara bagian pembeli dan negara bagian penjual utama.

Fitur logistik ini bisa dihitung dari informasi saat checkout. Harga barang digunakan untuk menentukan penjual utama. Fitur penanda periode seperti bulan dan volume pesanan 7 hari membantu model mengenali pola periode yang tercampur pada split acak. Pada split waktu, pola itu kurang membantu ketika pesanan berasal dari periode berikutnya. Ringkasan hasilnya ada di [KARTU_EKSPERIMEN.md](KARTU_EKSPERIMEN.md) dan tabel lengkapnya ada di [lampiran README](README.md#lampiran-hasil-eksperimen).

## Membagi data menurut waktu

[Notebook utama](notebooks/Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb) membagi data menurut urutan pembelian dengan rasio awal 60/20/20. Sebanyak 3.688 pesanan kemudian dikeluarkan dari training karena belum sampai saat validation dimulai. Pada saat itu, label pesanan tersebut belum diketahui. Pemotongan ini membuat data training sesuai dengan informasi yang tersedia sebelum validation.

| Subset split waktu | Periode pembelian | Pesanan | Terlambat |
|---|---|---:|---:|
| Training | 2016-09-15 – 2018-03-01 | 54.194 | 5,0614% |
| Validation | 2018-03-03 – 2018-05-26 | 19.294 | 9,9305% |
| Testing | 2018-05-26 – 2018-08-29 | 19.294 | 3,4933% |

Proporsi pesanan terlambat naik dari training ke validation, lalu turun pada testing. Perubahan distribusi ini disebut drift. Karena AP baseline mengikuti proporsi kelas positif, evaluasi perlu melihat perubahan baseline bersama perubahan AP model. Split acak berstratifikasi dengan rasio 60/20/20 menjadi pembanding. Pada split tersebut, pesanan dari periode yang sama bisa muncul di training dan testing, sementara proporsi kelas relatif serupa di setiap subset.

## Cakupan data dan evaluasi

Dataset hanya memuat pesanan `delivered` dengan tanggal sampai dan estimasi yang lengkap. Hasilnya menggambarkan pesanan e-commerce historis di Brasil pada 2016–2018. Periode testing split waktu juga pernah dipakai pada versi proyek sebelumnya, sehingga pengujiannya bersifat retrospektif dan independensinya sebagai holdout baru terbatas. [Cerita notebook utama](CERITA_NOTEBOOK_UTAMA.md) menjelaskan bagaimana batasan ini memengaruhi pembacaan hasil.
