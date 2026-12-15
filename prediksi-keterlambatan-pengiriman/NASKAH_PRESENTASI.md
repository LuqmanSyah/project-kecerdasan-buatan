# Naskah Presentasi

Naskah ini mengikuti 25 slide di [Presentasi_Prediksi_Keterlambatan_Pengiriman.pptx](Presentasi_Prediksi_Keterlambatan_Pengiriman.pptx). Total durasi sekitar 20 menit. Perkiraan waktu ditulis di samping judul setiap slide. Jika waktu terbatas, slide bertanda *(opsional)* bisa dilewati cepat.

Angka di naskah sama dengan angka di slide. Jawaban untuk pertanyaan yang mungkin muncul ada di [KARTU_EKSPERIMEN.md](KARTU_EKSPERIMEN.md).

---

## Pembuka

### Slide 1 · Judul (30 detik)

Selamat pagi/siang, Bapak/Ibu dan teman-teman. Saya akan mempresentasikan proyek akhir Kecerdasan Buatan berjudul *Prediksi Risiko Keterlambatan Pengiriman*.

Proyek ini mencoba menjawab satu pertanyaan: saat pembeli baru saja checkout, bisakah kita memperkirakan apakah pesanannya berisiko terlambat? Untuk menjawabnya saya membandingkan dua model, Random Forest dan XGBoost, memakai data e-commerce Olist dari Brasil tahun 2016 sampai 2018.

### Slide 2 · Latar belakang (50 detik)

Dari sekitar 96 ribu pesanan yang sudah sampai, 6,8% tiba melewati tanggal estimasi yang dijanjikan. Kira-kira satu dari lima belas pesanan.

Masalahnya, keterlambatan baru diketahui setelah terjadi. Saat itu penjual dan marketplace sudah tidak bisa berbuat banyak. Tujuan proyek ini adalah memberi tanda risiko sejak pesanan dibuat, hanya dari informasi yang tersedia pada saat itu. Lalu saya membandingkan model mana yang lebih cocok untuk tugas ini.

---

## Data

### Slide 3 · Dataset (45 detik)

Datanya adalah Brazilian E-Commerce Public Dataset dari Olist di Kaggle. Notebook membaca 8 tabel CSV yang dihubungkan lewat ID, dengan 99.441 pesanan awal.

Hanya pesanan berstatus delivered dengan tanggal lengkap yang bisa diberi label, jadi tersisa 96.470 pesanan. Grafik di kanan menunjukkan masalah pertama yang harus dihadapi: datanya tidak seimbang. 93% tepat waktu dan hanya 7% terlambat.

### Slide 4 · Perjalanan data (60 detik)

Data mentahnya tidak bisa langsung dipakai, jadi ada lima langkah sebelum siap untuk model.

Pertama, 8 tabel mentah, berisi 99.441 pesanan dan 112.650 baris barang, karena satu pesanan bisa berisi beberapa barang. Kedua, pemberian label: pesanan terlambat jika tanggal sampai melewati tanggal estimasi. Ketiga, setiap pembeli dan penjual ditempatkan di peta lewat 19.010 prefix kode pos, lalu jaraknya dihitung dengan rumus Haversine. Keempat, barang-barang diringkas menjadi satu baris per pesanan. Penjual utama diambil dari barang termahal dan jarak diambil dari penjual terjauh. Hasil akhirnya 23 fitur kandidat.

Di bawah ada satu temuan penting. Fitur batas kirim ternyata 78,96% nilainya jatuh tepat kelipatan 24 jam setelah pembayaran disetujui. Artinya batas kirim kemungkinan baru ditetapkan setelah checkout, jadi fitur ini diragukan untuk dipakai.

### Slide 5 · Definisi label (40 detik)

Ada detail kecil yang ternyata berpengaruh. Tanggal estimasi di data selalu tercatat pukul 00:00.

Kalau waktu sampai dibandingkan langsung dengan jamnya, pesanan yang tiba di hari estimasi, misalnya pukul dua siang, ikut dihitung terlambat. Hasilnya 8,11%. Padahal pesanan itu tiba sesuai janji. Jadi saya membandingkan tanggalnya saja, dan proporsi terlambat menjadi 6,77%.

### Slide 6 · Keterlambatan per bulan (45 detik)

Grafik ini menunjukkan persentase terlambat setiap bulan, dan ternyata tidak stabil.

Pada November 2017, saat Black Friday, keterlambatan naik ke 12,4%. Puncaknya Maret 2018 dengan 19,0%. Lalu pada Juni 2018 turun ke 1,2%. Pola yang berubah-ubah ini akan penting nanti, karena model harus memprediksi pesanan dari periode yang belum pernah dilihatnya.

### Slide 7 · Lokasi pembeli dan penjual (45 detik)

Peta ini dibuat dari koordinat setiap prefix kode pos di data. Di kiri, pembeli tersebar sampai ke utara dan barat Brasil, dari 14.994 prefix kode pos. Di kanan, penjual hanya dari 2.246 prefix dan menumpuk di tenggara, terutama di sekitar São Paulo.

Sebanyak 70,9% pesanan punya penjual utama di São Paulo. Akibatnya pesanan ke utara dan timur laut harus menempuh jarak yang jauh.

### Slide 8 · Jarak dan wilayah (45 detik)

Dampaknya terlihat di slide ini. Di kiri, semakin jauh jarak penjual ke pembeli, semakin tinggi persentase terlambat: dari sekitar 4,5% untuk jarak di bawah 50 km sampai 10,4% untuk jarak di atas 1.000 km.

Di kanan, wilayah timur laut paling sering terlambat. Alagoas mencapai 21,4% dan Maranhão 17,4%, jauh di atas rata-rata nasional 6,8%.

### Slide 9 · Jarak garis lurus dan jarak jalan (45 detik) *(opsional)*

Di slide ini saya bandingkan jarak yang dipakai model dengan jarak sebenarnya. Model menghitung garis lurus antara dua titik koordinat. Dari São Paulo ke São Luís di Maranhão, jaraknya 2.352,51 km.

Google Maps memberi rute mobil 2.941 km, sekitar 1,25 kali lebih panjang. Model tetap memakai garis lurus karena hanya butuh koordinat yang sudah ada di data, dan itu sudah cukup untuk membedakan pesanan yang dekat dan yang jauh.

---

## Metode

### Slide 10 · Kandidat fitur (50 detik)

Dari data tadi saya menyusun 23 kandidat fitur yang diketahui saat checkout. Fiturnya terbagi dalam lima kelompok: lokasi, barang, pembayaran, waktu, dan riwayat penjual.

Riwayat penjual hanya menghitung pesanan yang sudah tiba sebelum checkout. Kotak gelap di kanan bawah berisi kolom yang sengaja tidak dipakai: waktu approval, tanggal serah ke kurir, tanggal sampai, dan ulasan. Semuanya baru diketahui setelah pesanan dibuat. Kalau dipakai, model akan "menyontek" dari masa depan. Ini yang disebut data leakage.

### Slide 11 · Alur eksperimen (60 detik)

Ini keputusan metodologi yang paling penting. Data dibagi berdasarkan waktu, tidak secara acak.

Pesanan diurutkan menurut waktu checkout, lalu dibagi 60/20/20: training 54.194 pesanan, validation 19.294, dan testing 19.294. Dari training, 3.688 pesanan dikeluarkan karena belum sampai saat periode validation dimulai, sehingga labelnya belum bisa diketahui pada saat itu.

Semua pilihan, yaitu balancing, fitur, hyperparameter, dan threshold, ditentukan di validation. Testing hanya dipakai sekali di akhir. Split acak tetap saya buat, tapi hanya sebagai pembanding.

### Slide 12 · Eksperimen pendukung (50 detik)

Sebelum notebook utama, ada tiga eksperimen yang menentukan konfigurasi.

Class balancing: metode terbaik ternyata berbeda untuk tiap model. Random Forest paling baik dengan Random Undersampling, AP 0,1762, sedangkan XGBoost dengan Class Weighting, AP 0,1783. Feature selection: dari 23 fitur, 10 fitur logistik memberi rata-rata AP waktu tertinggi, 0,1990. Feature extraction: PCA dan fitur turunan sudah dicoba, tapi tidak ada yang menaikkan AP waktu kedua model, jadi 10 fitur logistik dipertahankan.

### Slide 13 · Fitur penanda periode (50 detik)

Slide ini menjelaskan kenapa fitur dikurangi. Dengan 23 fitur, AP XGBoost di split acak terlihat tinggi, 0,3020. Tapi di split waktu hanya 0,1783.

Penyebabnya fitur seperti bulan dan volume pesanan tujuh hari. Fitur ini membantu model mengenali periode yang sudah pernah dilihatnya, tetapi tidak berguna untuk periode berikutnya. Dengan 10 fitur logistik, AP split acak memang turun, tapi AP split waktu naik ke 0,2036. Split waktulah yang mewakili pemakaian nyata.

### Slide 14 · Dua model (50 detik)

Kedua model sama-sama menggabungkan banyak pohon keputusan, tapi caranya berbeda.

Random Forest memakai bagging: 200 pohon dilatih paralel pada sampel data yang berbeda, lalu hasilnya dirata-rata. Ketidakseimbangan kelas diatasi dengan undersampling. XGBoost memakai boosting: 300 pohon dibangun berurutan, dan setiap pohon memperbaiki kesalahan pohon sebelumnya. Pohonnya dangkal, dengan max_depth 3 dan learning rate 0,05. Ketidakseimbangan diatasi dengan scale_pos_weight 18,76, sehingga pesanan terlambat diberi bobot lebih besar.

### Slide 15 · Tuning hyperparameter (45 detik)

Setiap model dicoba dengan beberapa nilai hyperparameter dan dinilai dengan AP di validation.

Pada Random Forest, AP terus naik saat min_samples_leaf diperbesar dan paling tinggi di 20, yaitu 0,2076. Daun yang lebih besar membuat pohon tidak menghafal detail training. Nilai 20 ada di ujung grid, jadi nilai yang lebih besar belum diuji. Pada XGBoost, pohon paling dangkal, max_depth 3, justru paling baik dengan AP 0,2167, dan AP turun saat pohon dibuat lebih dalam. Untuk data ini, model yang lebih sederhana lebih baik.

### Slide 16 · Pemilihan model (45 detik)

Model final dipilih dari AP validation tertinggi. XGBoost unggul dengan 0,2167 dibanding 0,2076, selisih 0,0091. Aturannya, selisih minimal 0,005 baru dianggap berarti, dan selisih ini melewatinya.

F1 Random Forest memang sedikit lebih tinggi, 0,3002 dibanding 0,2972, tapi F1 hanya dipakai sebagai penentu jika AP hampir sama. Threshold XGBoost 0,6239 dipilih dari F1 tertinggi di validation dan dikunci sebelum masuk ke testing.

---

## Hasil

### Slide 17 · Akurasi menipu (50 detik)

Sekarang hasil di data testing. Slide ini menunjukkan kenapa saya tidak memakai akurasi.

Model yang selalu menebak "tepat waktu" sudah mendapat akurasi 96,5% tanpa belajar apa pun, karena pesanan terlambat jarang. Random Forest akurasinya 82,9%, tapi hanya menemukan 19,3% pesanan terlambat. XGBoost akurasinya lebih rendah, 77,3%, tapi menemukan 52,1% pesanan terlambat. Untuk masalah ini, recall dan AP lebih penting daripada akurasi.

### Slide 18 · Confusion matrix XGBoost (60 detik)

Ini rincian XGBoost di testing. Dari 674 pesanan terlambat, 351 berhasil terdeteksi, sekitar separuh.

Tapi ada harganya. Model mengeluarkan 4.407 peringatan, dan 4.056 di antaranya ternyata tiba tepat waktu. Hanya sekitar 8% peringatan yang benar. Meski begitu, AP-nya 0,0771, sekitar 2,2 kali tebakan acak yang hanya 0,0349. Jadi model punya sinyal, tapi jauh dari pasti. Kenapa precision-nya rendah? Itu yang saya jelaskan di slide berikutnya.

### Slide 19 · Batas model (60 detik)

Banyak penyebab terlambat baru terjadi setelah pesanan dibuat: cuaca, banjir, kendaraan rusak, kurir terlambat, atau penjual yang lambat mengemas. Semua itu tidak ada di data saat checkout, jadi model tidak bisa melihatnya. Lonjakan musiman seperti November 2017 dan Maret 2018 juga tidak terbaca.

Yang bisa dibaca model ada di kolom kiri. Angka di sana menunjukkan seberapa besar AP turun kalau fitur itu diacak. Jarak paling berpengaruh, lalu estimasi hari, negara bagian pembeli, dan ongkir.

Cara membacanya mirip asuransi mobil. Perusahaan asuransi tidak tahu siapa yang akan kecelakaan, tapi tahu profil mana yang lebih berisiko. Skor tinggi berarti pesanan perlu dipantau lebih awal, bukan pasti terlambat.

### Slide 20 · Split waktu dan split acak (55 detik)

Di sini saya bandingkan dua cara membagi data. Dengan split acak, AP XGBoost di testing 0,1588. Dengan split waktu, 0,0771. Selisihnya besar.

Penyebabnya terlihat di kanan. Proporsi terlambat berubah tiap periode: 5,1% di training, 9,9% di validation, lalu hanya 3,5% di testing. Baseline AP ikut turun dari 0,0677 ke 0,0349. Kalau dibandingkan dengan baseline masing-masing, lift-nya hampir sama, 2,34 kali dan 2,21 kali. Split acak terlihat lebih bagus karena mencampur pesanan dari periode yang sama. Split waktu lebih jujur karena meniru cara model dipakai untuk pesanan baru.

### Slide 21 · Validasi bergulir (45 detik) *(opsional)*

Pilihan model tadi bertumpu pada satu periode validation saja. Untuk mengujinya, saya memakai validasi bergulir pada empat jendela waktu yang berurutan. Di setiap jendela, model dilatih ulang dengan semua data sebelum jendela itu, lalu diuji pada jendela tersebut. Testing tetap disisihkan.

Hasilnya, XGBoost menang di keempat jendela, dengan rata-rata AP 0,2053 dibanding 0,1894. Konfigurasi max_depth 3, class weighting, dan 10 fitur logistik juga bertahan.

### Slide 22 · Eksperimen lanjutan (50 detik) *(opsional)*

Saya juga mencoba beberapa alternatif. Semuanya dinilai di validation dan jendela bergulir, tanpa menyentuh testing.

Memberi bobot lebih besar pada pesanan terbaru, dengan half-life 3 bulan, menaikkan rata-rata AP 0,0081, sehingga ini menjadi saran pengembangan. Platt scaling memperbaiki kalibrasi skor, dengan Brier score turun dari 0,2117 ke 0,0971. Target alternatif seperti terlambat lebih dari 3 atau 7 hari tidak lolos ambang. Logistic Regression sempat mencapai AP 0,2243 di validation, tapi di jendela bergulir hasilnya setara dengan XGBoost. Jadi model final tetap XGBoost.

### Slide 23 · Dari notebook ke aplikasi (55 detik)

Hasil akhir notebook adalah satu pipeline lengkap yang disimpan ke model_final.pkl. Isinya imputasi median, one-hot encoding, model XGBoost, dan threshold 0,6239. Karena preprocessing ada di dalam pipeline dan di-fit hanya pada training, data validation dan testing tidak ikut memengaruhi transformasi.

Pipeline ini dipakai di demo Streamlit. Contohnya, pesanan di dalam kota São Paulo berjarak 4,60 km mendapat skor 40,8%, di bawah threshold, jadi diprediksi tepat waktu. Pesanan dari São Paulo ke Maranhão berjarak 2.352,51 km mendapat skor 84,0% dan ditandai berpotensi terlambat. Perlu dicatat, skor ini masih skor mentah dan belum bisa dibaca sebagai peluang sebelum dikalibrasi.

---

## Penutup

### Slide 24 · Kesimpulan (60 detik)

Ada empat hal yang saya pelajari dari proyek ini.

Pertama, XGBoost dipilih dan tahan uji. AP validation-nya 0,2167 dan menang di keempat jendela bergulir. Kedua, split waktu lebih jujur. AP testing waktu 0,0771, sekitar 2,2 kali baseline, sedangkan split acak memberi 0,1588 yang terlalu optimistis. Ketiga, akurasi bukan ukuran yang tepat untuk data tidak seimbang. Menebak "tepat waktu" terus saja sudah 96,5% akurat, jadi saya memakai AP dan lift. Keempat, keterbatasannya ada pada informasi saat checkout. Precision hanya 8% karena banyak penyebab terlambat baru muncul setelah pesanan dibuat.

Untuk pengembangan berikutnya, model bisa diberi bobot pesanan terbaru, skornya dikalibrasi untuk aplikasi, dan dilatih ulang secara berkala.

### Slide 25 · Terima kasih (15 detik)

Sekian presentasi dari saya. Notebook, kode, dan demo aplikasinya tersedia di repositori GitHub yang tertera di slide. Terima kasih, dan saya persilakan jika ada pertanyaan.
