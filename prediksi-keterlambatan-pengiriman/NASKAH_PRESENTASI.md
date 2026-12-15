# Naskah Presentasi

Naskah ini mengikuti 18 slide utama dan dua lampiran dalam deck revisi. Durasi slide utama 18 menit, dengan sekitar 2 menit tersisa dari jatah 20 menit. Buka lampiran hanya jika ditanya.

Jawaban untuk pertanyaan lain yang mungkin muncul ada di [KARTU_EKSPERIMEN.md](KARTU_EKSPERIMEN.md).

---

## Pembuka

### Slide 1 · Judul (30 detik)

Selamat pagi/siang, Bapak/Ibu dan teman-teman. Saya akan mempresentasikan proyek akhir Kecerdasan Buatan berjudul *Prediksi Risiko Keterlambatan Pengiriman*.

Saat pembeli baru saja checkout, bisakah kita memperkirakan apakah pesanannya berisiko terlambat? Untuk menjawabnya saya membandingkan Random Forest dan XGBoost, memakai data e-commerce Olist dari Brasil tahun 2016 sampai 2018.

### Slide 2 · Latar belakang (50 detik)

Dari sekitar 96 ribu pesanan yang sudah sampai, 6,8% tiba melewati tanggal estimasi yang dijanjikan. Kira-kira satu dari lima belas pesanan.

Masalahnya, keterlambatan baru diketahui setelah terjadi. Saat itu penjual dan marketplace sudah tidak bisa berbuat banyak. Tujuan proyek ini adalah memberi tanda risiko sejak pesanan dibuat, hanya dari informasi yang tersedia pada saat itu. Lalu saya membandingkan model mana yang lebih cocok untuk tugas ini.

---

## Data

### Slide 3 · Dataset (60 detik)

Datanya adalah Brazilian E-Commerce Public Dataset dari Olist di Kaggle. Notebook membaca 8 tabel CSV yang dihubungkan lewat ID, dengan 99.441 pesanan awal.

Dari 96.478 pesanan berstatus delivered, 96.470 punya data tanggal yang cukup untuk diberi label. Grafik di kanan menunjukkan distribusi kelas. Sekitar 93% pesanan tiba tepat waktu dan 7% terlambat.

Saya memakai data Brasil karena dataset ini memuat dua tanggal yang menjadi dasar label: tanggal estimasi yang dijanjikan ke pembeli dan tanggal pesanan benar-benar sampai.

**Jika ditanya: kenapa tidak memakai dataset Indonesia?**

Ada tiga alasan:

1. **Labelnya butuh data yang jarang dibuka.** Untuk menentukan terlambat atau tidak, setiap pesanan harus punya tanggal estimasi dan tanggal sampai. Model juga butuh lokasi penjual dan pembeli, berat barang, serta ongkir. Marketplace Indonesia seperti Tokopedia, Shopee, dan Lazada tidak merilis data transaksi semacam ini karena berisi data pelanggan dan rahasia bisnis. Dataset e-commerce Indonesia yang tersedia publik umumnya berupa ulasan produk atau hasil scraping katalog, tanpa tanggal estimasi dan tanggal sampai per pesanan.
2. **Olist adalah data transaksi nyata.** Isinya sekitar 100 ribu pesanan yang sudah dianonimkan, dalam 8 tabel yang saling terhubung. Datanya juga terbuka untuk penelitian, sehingga hasilnya bisa diulang orang lain.
3. **Polanya mirip dengan Indonesia, dan metodenya bisa dipindahkan.** Brasil negara yang luas dengan penjual terpusat di São Paulo. Di Indonesia, penjual juga banyak terpusat di Jawa dan kiriman ke wilayah timur lebih lama. Fitur yang saya pakai (jarak, wilayah, estimasi hari, ongkir, berat) juga tersedia di marketplace Indonesia. Jika datanya ada, pipeline yang sama cukup dilatih ulang dengan data Indonesia.

### Slide 4 · Persiapan data dan definisi label (80 detik)

Delapan tabel mentah memuat 99.441 pesanan dan 112.650 baris barang, karena satu pesanan bisa berisi beberapa barang. Langkah pertama setelah menghubungkan tabel adalah memberi label. Tanggal estimasi selalu tercatat pukul 00:00. Jika jam ikut dibandingkan, pesanan yang tiba siang hari pada tanggal estimasi masuk kelompok terlambat dan angkanya menjadi 8,11%. Karena pesanan itu masih sesuai janji, saya membandingkan tanggal saja. Hasilnya 6,77% terlambat.

Pembeli dan penjual dipetakan dengan median koordinat per prefix kode pos, lalu jaraknya dihitung dengan rumus Haversine. Barang diringkas menjadi satu baris per pesanan. Penjual utama diambil dari barang termahal dan jarak diambil dari penjual terjauh. Hasil akhirnya 23 fitur kandidat.

Fitur batas kirim perlu diperiksa. Sebanyak 78,96% nilainya jatuh tepat kelipatan 24 jam setelah pembayaran disetujui, sehingga kemungkinan baru ditetapkan setelah checkout.

### Slide 5 · Keterlambatan per bulan (55 detik)

Grafik ini menunjukkan persentase terlambat setiap bulan, dan ternyata tidak stabil.

Pada November 2017, saat Black Friday, keterlambatan naik ke 12,4%. Puncaknya Maret 2018 dengan 19,0%. Lalu pada Juni 2018 turun ke 1,2%. Pola yang berubah-ubah ini akan penting nanti, karena model harus memprediksi pesanan dari periode yang belum pernah dilihatnya.

### Slide 6 · Analisis geografis dan jarak (70 detik)

Setiap titik pada peta kiri mewakili median koordinat satu prefix kode pos. Pembeli tersebar sampai ke utara dan barat Brasil, dari 14.994 prefix. Penjual berasal dari 2.246 prefix dan terkonsentrasi di tenggara. Sebanyak 70,9% pesanan punya penjual utama di São Paulo.

Grafik kanan memakai jarak pembeli ke penjual terjauh. Tingkat keterlambatan naik dari sekitar 4,5% pada jarak di bawah 50 km menjadi 10,4% pada jarak di atas 1.000 km. Dilihat dari lokasi pembeli, 21,4% pesanan terlambat di Alagoas dan 4,5% di São Paulo, dengan rata-rata nasional 6,8%. Karena pola ini sudah tampak dari informasi yang tersedia saat checkout, jarak dan lokasi pembeli layak diuji sebagai fitur.

---

## Metode

### Slide 7 · Kandidat fitur (55 detik)

Dari data tadi saya menyusun 23 kandidat fitur. Fiturnya terbagi dalam lima kelompok, yaitu lokasi, barang, pembayaran, waktu, dan riwayat penjual.

Riwayat penjual hanya menghitung pesanan yang sudah tiba sebelum checkout. Kotak gelap berisi kolom yang baru diketahui setelah pesanan dibuat, yaitu waktu approval, tanggal serah ke kurir, tanggal sampai, dan ulasan. Memasukkan kolom itu akan membuat model menggunakan informasi dari masa depan. Ini yang disebut *data leakage*. Hasil seleksi kandidat ada di slide 9.

### Slide 8 · Alur eksperimen (70 detik)

Data dibagi berdasarkan waktu checkout dengan proporsi 60/20/20. Sebanyak 3.688 pesanan training dikeluarkan karena belum sampai saat validation dimulai sehingga labelnya belum diketahui saat itu. Setelah penyaringan, training berisi 54.194 pesanan. Validation dan testing masing-masing berisi 19.294 pesanan.

Pilihan balancing, fitur, hyperparameter, dan threshold ditentukan di validation. Threshold dipilih dari F1 tertinggi. Testing hanya dipakai sekali di akhir. Split acak dibuat sebagai pembanding.

### Slide 9 · Eksperimen pendukung dan feature selection (75 detik)

Metode balancing terbaik berbeda untuk tiap model. Random Forest memakai Random Undersampling 1:1 dengan AP 0,1762. XGBoost memakai Class Weighting dengan AP 0,1783.

Pada grafik, 23 fitur menghasilkan AP XGBoost 0,3020 pada split acak dan 0,1783 pada split waktu. Bulan dan volume pesanan tujuh hari membantu mengenali periode yang sama. Dengan 10 fitur logistik pada skenario G, AP XGBoost di split waktu naik ke 0,2036. Rata-rata AP waktu kedua model juga lebih baik, 0,199 dibanding 0,190 pada kandidat aturan.

PCA dan fitur turunan rute atau fisik tidak menaikkan AP waktu kedua model. Karena itu, saya mempertahankan sepuluh fitur logistik.

### Slide 10 · Random Forest, XGBoost, dan tuning (75 detik)

Kedua model menggabungkan pohon keputusan. Random Forest memakai bagging. Dua ratus pohon dilatih paralel pada sampel berbeda, lalu hasilnya dirata-rata. Random Undersampling menyamakan jumlah sampel kelas mayoritas dengan kelas terlambat. XGBoost memakai boosting. Tiga ratus pohon dibangun berurutan untuk memperbaiki kesalahan sebelumnya, dengan learning rate 0,05 dan scale_pos_weight 18,76.

Grafik menunjukkan AP pada validation split waktu. Random Forest mencapai AP 0,2076 pada min_samples_leaf 20. Grid di grafik berasal dari notebook utama. Pada eksperimen model lain, grid diperluas sampai 200. Nilai 20 tetap terbaik dan AP turun ke 0,1918 pada nilai 200. Pada XGBoost, pohon dengan max_depth 3 memberi AP tertinggi, 0,2167. AP turun ketika pohonnya dibuat lebih dalam.

### Slide 11 · Pemilihan model (50 detik)

Saat membandingkan dua model utama, XGBoost unggul dengan AP validation 0,2167 dibanding 0,2076. Selisihnya 0,0091 dan melewati batas 0,005.

F1 Random Forest sedikit lebih tinggi, 0,3002 dibanding 0,2972. F1 hanya menjadi penentu jika AP hampir sama. Threshold XGBoost 0,6239 dipilih dari F1 tertinggi di validation dan dikunci sebelum masuk ke testing.

---

## Hasil

### Slide 12 · Hasil testing dan confusion matrix (85 detik)

Jika semua pesanan ditebak tepat waktu, akurasinya sudah 96,5%. Random Forest mencapai akurasi 82,9% dan hanya menemukan 19,3% pesanan terlambat. XGBoost mencapai akurasi 77,3% dan menemukan 52,1% pesanan terlambat.

Confusion matrix di kiri menunjukkan rinciannya. Dari 674 pesanan terlambat, XGBoost mendeteksi 351 dan melewatkan 323. Model mengeluarkan 4.407 peringatan. Sebanyak 4.056 di antaranya keliru, sehingga precision XGBoost 8,0%. Precision Random Forest 4,5%.

AP XGBoost 0,0771, di atas 0,0467 untuk Random Forest dan sekitar 2,2 kali baseline tebakan acak 0,0349. Model menangkap sebagian sinyal risiko. Banyak penyebab keterlambatan, seperti kendala pengemasan, kurir, dan cuaca, baru muncul setelah checkout.

### Slide 13 · Batas model (65 detik)

Banyak penyebab terlambat baru terjadi setelah pesanan dibuat, seperti cuaca, banjir, kendaraan rusak, kurir terlambat, atau penjual yang lambat mengemas. Semua itu tidak tersedia di data saat checkout. Lonjakan musiman seperti November 2017 dan Maret 2018 juga tidak terbaca.

Yang bisa dibaca model ada di kolom kiri. Angka di sana menunjukkan seberapa besar AP turun kalau fitur itu diacak. Jarak paling berpengaruh, lalu estimasi hari, negara bagian pembeli, dan ongkir.

Cara membacanya mirip asuransi mobil. Perusahaan asuransi memperkirakan profil mana yang lebih berisiko. Skor yang tinggi berarti pesanan perlu dipantau lebih awal.

### Slide 14 · Split waktu dan split acak (65 detik)

Dengan split acak, AP XGBoost di testing 0,1588. Dengan split waktu, 0,0771. Selisihnya besar.

Proporsi terlambat berubah tiap periode, dari 5,1% di training ke 9,9% di validation dan 3,5% di testing. Baseline AP ikut turun dari 0,0677 pada split acak ke 0,0349 pada split waktu. Dibandingkan dengan baseline masing-masing, lift-nya lebih dekat, yaitu 2,34 kali dan 2,21 kali. Split acak mencampur pesanan dari periode yang sama sehingga skornya tampak lebih tinggi. Split waktu meniru cara model dipakai untuk pesanan baru.

### Slide 15 · Validasi bergulir (60 detik)

Untuk menguji hasil dari satu periode validation, saya memakai validasi bergulir pada empat jendela waktu berurutan. Di setiap jendela, model dilatih ulang dengan semua data berlabel yang tersedia sebelum jendela itu, lalu diuji pada jendela tersebut. Testing tetap disisihkan.

XGBoost mengalahkan Random Forest di keempat jendela, dengan rata-rata AP 0,2053 dibanding 0,1894. Konfigurasi max_depth 3, Class Weighting, dan 10 fitur logistik juga bertahan saat diuji ulang.

### Slide 16 · Dari notebook ke aplikasi (65 detik)

Hasil akhir notebook adalah satu pipeline lengkap yang disimpan ke model_final.pkl. Isinya imputasi median, one-hot encoding, dan model XGBoost, dengan threshold 0,6239. Preprocessing di-fit hanya pada training sehingga data validation dan testing tidak ikut memengaruhi transformasi.

Pipeline ini dipakai di demo Streamlit. Pesanan di dalam kota São Paulo berjarak 4,60 km mendapat skor 0,408. Skornya di bawah threshold sehingga diprediksi tepat waktu. Pesanan dari São Paulo ke São Luís di Maranhão berjarak 2.352,51 km. Skornya 0,840 sehingga ditandai berpotensi terlambat. Kedua angka itu masih berupa skor mentah XGBoost. Skor perlu dikalibrasi sebelum dibaca sebagai peluang.

---

## Penutup

### Slide 17 · Kesimpulan (55 detik)

Pertama, XGBoost memiliki AP validation 0,2167 dan menang atas Random Forest pada semua jendela bergulir. Kedua, split waktu lebih mencerminkan pemakaian model. AP testing waktu 0,0771, sekitar 2,2 kali baseline, sementara split acak memberi 0,1588.

Ketiga, menebak semua pesanan tepat waktu sudah 96,5% akurat. AP dan lift lebih membantu untuk membaca kinerja pada kelas terlambat. Keempat, precision sekitar 8% menunjukkan batas informasi saat checkout. Banyak penyebab terlambat baru muncul setelah pesanan dibuat.

Untuk pengembangan, model bisa diberi bobot pesanan terbaru, skornya dikalibrasi untuk aplikasi, dan dilatih ulang secara berkala.

### Slide 18 · Terima kasih (15 detik)

Sekian presentasi dari saya. Notebook, kode, dan demo aplikasinya tersedia di repositori GitHub yang tertera di slide. Terima kasih, dan saya persilakan jika ada pertanyaan.

---

## Lampiran · Hanya jika ditanya

### Slide 19 · Lampiran A — Jarak pengiriman (45 detik, hanya jika ditanya)

Model menghitung jarak garis lurus antara dua titik koordinat dengan rumus Haversine. Dari São Paulo ke São Luís di Maranhão, jaraknya 2.352,51 km.

Google Maps memberi rute mobil 2.941 km, sekitar 1,25 kali lebih panjang. Model memakai garis lurus karena perhitungannya cukup dengan koordinat yang sudah ada di data. Ukuran ini membantu membedakan pesanan dekat dan jauh.

### Slide 20 · Lampiran B — Eksperimen lanjutan (60 detik, hanya jika ditanya)

Semua alternatif dinilai di validation dan jendela bergulir. Data testing tetap disisihkan. Bobot pesanan terbaru dengan half-life 3 bulan menaikkan rata-rata AP 0,0081. Platt scaling menurunkan Brier score dari 0,2117 ke 0,0971. Threshold F1 maksimum tetap dipakai. Target terlambat lebih dari 3 atau 7 hari tidak lolos ambang. Logistic Regression lolos aturan pemilihan, sementara LightGBM dan CatBoost tidak lolos.

**Kenapa tidak memakai Logistic Regression?**

Logistic Regression lolos aturan pemilihan. AP validation-nya 0,2243, unggul 0,0075. Di validasi bergulir, rata-rata AP-nya 0,2065 dibanding 0,2053 untuk XGBoost, dengan selisih 0,0012. Karena selisih bergulir kecil dan pipeline XGBoost sudah dipakai di aplikasi, kelompok mempertahankan XGBoost untuk demo. Logistic Regression menjadi kandidat pengembangan.
