# Naskah Presentasi

Naskah ini mengikuti 19 slide dalam deck final. Total durasi presentasi 16 menit 50 detik, ditambah sekitar 20 detik untuk empat kali pergantian pembicara, sehingga tersisa sekitar 2 menit 50 detik untuk tanya jawab dari jatah 20 menit. Blok **Jika ditanya** disiapkan untuk sesi tanya jawab dan dijawab oleh pembicara bagian tersebut. Naskah penjelasan notebook ada di [NASKAH_NOTEBOOK.md](NASKAH_NOTEBOOK.md).

## Pembagian pembicara

| Slide | Bagian | Pembicara | Durasi |
|---|---|---|---|
| 1–4 | Pembuka, latar belakang, dataset, alur eksperimen | Christopher Tupen | 3:10 |
| 5–8 | Prapemrosesan, TF-IDF dan model, hasil awal, confusion matrix | Ilham Firmansyah | 3:35 |
| 9–12 | Cross-validation, tuning, evaluasi akhir, stemming dan bigram | Muhammad Aditya | 3:35 |
| 13–16 | Kata berpengaruh, analisis kesalahan, uji SMS, uji panjang pesan | Luqman Syahreno | 3:40 |
| 17–19 | Pembanding in-domain, demo aplikasi, kesimpulan | Dafa Rafi Nur Wansyah | 2:50 |

Kalimat **Oper** di akhir setiap bagian dibacakan oleh pembicara yang sedang tampil untuk menyerahkan giliran ke pembicara berikutnya.

---

## Pembuka

> 🎤 **Christopher Tupen** · slide 1–4

### Slide 1 · Judul (35 detik)

Selamat pagi/siang, Bapak/Ibu dan teman-teman. Saya mewakili kelompok untuk mempresentasikan proyek Kecerdasan Buatan berjudul *Evaluasi Generalisasi Model Naive Bayes dan Support Vector Machine dalam Deteksi Spam Berbahasa Indonesia Menggunakan TF-IDF*.

Seperti tertulis di bawah judul, kedua model dilatih pada email spam berbahasa Indonesia, lalu diuji pada SMS Indonesia asli. Saya akan menunjukkan hasil Multinomial Naive Bayes dan SVM linear pada email, menguji generalisasinya pada SMS beserta penyebab penurunannya, lalu memperlihatkan aplikasinya.

### Slide 2 · Latar belakang (45 detik)

Di sisi kanan, saya mulai dari masalah yang sering muncul di kotak masuk. Email penting bisa bercampur dengan promosi atau penipuan. Memilah semuanya satu per satu memakan waktu. Saat memeriksa pesan, pengguna juga bisa terlanjur membuka tautan berbahaya.

Tujuan saya adalah menyaring pesan itu secara otomatis. Di proyek ini, email biasa disebut *ham*, dan pesan yang perlu disaring diberi label *spam*. Panel kiri merangkum cara saya membandingkan kedua model. Data, fitur, dan pembagiannya sama, sehingga perbandingan berfokus pada cara masing-masing model membuat prediksi.

---

## Data & Metode

### Slide 3 · Dataset (60 detik)

Saya memakai *Indonesian Email Spam* dari Gevabriel di Kaggle. Isinya email dari korpus Enron berbahasa Inggris yang sudah diterjemahkan ke bahasa Indonesia. Kartu di kiri menunjukkan bahwa awalnya ada 2.636 email. Kolom pesan dan label terisi semua. Setelah saya membuang 16 teks duplikat, tersisa 2.620 email.

Grafik di kanan menunjukkan pembagian kelas setelah pembersihan. Ada 1.368 spam dan 1.252 ham, jadi jumlahnya cukup seimbang. Di bagian bawah ada catatan tentang panjang pesan di data awal. Median panjang ham adalah 179 kata, sedangkan median spam 117 kata. Asal emailnya akan penting saat saya membahas kata yang dipelajari model.

**Jika ditanya: Kenapa memakai dataset terjemahan, bukan email Indonesia asli?**

Dataset publik berisi email Indonesia dengan label spam dan ham sangat jarang. Email asli juga bisa memuat data pribadi. Dataset ini tersedia terbuka di Kaggle dan labelnya sudah tersedia, sehingga orang lain bisa mengulang eksperimen dengan data yang sama. Saya bahas dampak asal data itu pada slide kata paling berpengaruh, uji generalisasi SMS di slide 15, dan kesimpulan.

### Slide 4 · Alur eksperimen (50 detik)

Saya membaca alur ini dari kiri ke kanan. Setelah membuang duplikat dan merapikan teks, saya membagi data menjadi 2.096 email latih dan 524 email uji, dengan perbandingan 80 banding 20. Proporsi spam dan ham tetap terjaga di kedua bagian.

Naive Bayes dan SVM memakai bobot TF-IDF dari data latih. Saya memilih pengaturan model berdasarkan F1 dari validasi silang lima lipatan, juga pada data latih. Sesuai catatan di bawah, data uji dipakai untuk evaluasi. Dari sana saya memeriksa contoh kesalahan dan pengaruh cara menyiapkan teks.

**Oper:** Selanjutnya, Ilham akan menjelaskan bagaimana teks email dibersihkan dan diubah menjadi fitur.

**Jika ditanya: Kenapa duplikat dibuang sebelum data dibagi?**

Kalau pesan yang sama muncul di data latih dan data uji, model bisa diuji pada pesan yang sudah pernah dilihat. Itu kebocoran data dan bisa membuat skor terlalu optimistis.

> 🎤 **Ilham Firmansyah** · slide 5–8

### Slide 5 · Prapemrosesan (50 detik)

Di kiri saya tampilkan pesan yang sama pada beberapa tahap. Baris atas adalah teks asli. Pada baris tengah, teks sudah dibuat huruf kecil. Saya juga menghapus tautan, alamat email, angka, dan tanda baca. Panel kanan menunjukkan daftar 809 *stopword* dari Sastrawi. Itu kata umum yang saya saring, seperti *Anda* dan *yang*.

Baris bawah menunjukkan hasil *stemming*, yaitu mengubah kata ke bentuk dasar. Misalnya, *tertahankan* menjadi *tahan* dan *menarik* menjadi *tarik*. Saya menguji langkah itu secara terpisah. Untuk model final, saya memakai teks yang sudah dibersihkan pada baris tengah.

### Slide 6 · Fitur dan model (55 detik)

Pada kartu kiri, setiap email diwakili bobot untuk 9.488 kata dari kosakata data latih. Dengan TF-IDF, kata mendapat bobot tinggi jika sering muncul dalam satu email dan jarang muncul di email lain.

Kartu tengah menunjukkan Multinomial Naive Bayes. Model ini memperkirakan kelas dari peluang kata pada spam dan ham. Parameter *alpha* membantu menangani kata yang jarang muncul dalam suatu kelas. Saya mulai dari alpha 1,0.

Di kanan, SVM linear mencari batas antara spam dan ham dengan jarak pemisah selebar mungkin. Nilai *C* mengatur penalti untuk kesalahan saat pelatihan. Saya mulai dari C 1.

**Jika ditanya: Kenapa TF-IDF dipelajari hanya dari data latih?**

TF-IDF mempelajari kosakata dan bobot dari kumpulan email. Kalau email uji ikut dipakai untuk menghitungnya, ciri data uji sudah memengaruhi model sebelum evaluasi. Saya hanya menerapkan kosakata dan bobot yang sudah dipelajari dari data latih ke email uji.

**Jika ditanya: Kenapa Naive Bayes disebut “naive”?**

Model mengasumsikan bahwa kemunculan tiap kata saling independen setelah kelasnya diketahui. Kata dalam email bisa saling berkaitan. Asumsi sederhana itu tetap bisa bekerja baik untuk klasifikasi teks. Di uji awal ini, F1-nya 0,9891.

**Jika ditanya: Kenapa memakai SVM kernel linear, bukan RBF?**

Dengan 9.488 fitur dan sebagian besar bobot per email bernilai nol, batas linear sering cukup untuk data teks seperti ini. SVM linear umumnya lebih cepat untuk kasus ini, dan koefisiennya bisa dibaca untuk melihat kata yang mendorong prediksi ke spam atau ham.

---

## Hasil

### Slide 7 · Hasil awal (50 detik)

Grafik di kiri membandingkan hasil awal pada 524 email uji. Saya pakai akurasi untuk melihat proporsi prediksi yang benar. *Precision* menunjukkan berapa banyak email yang ditandai spam memang benar spam. *Recall* menunjukkan berapa banyak spam yang berhasil ditangkap. F1 merangkum precision dan recall dalam satu skor.

Akurasi Naive Bayes 0,9885 dan SVM 0,9866. Kartu di kanan menunjukkan 6 kesalahan untuk Naive Bayes dan 7 untuk SVM. Recall SVM paling tinggi, yaitu 0,9964, sementara precision-nya lebih rendah. Jenis kesalahannya terlihat di slide berikutnya.

### Slide 8 · Confusion matrix sebelum tuning (60 detik)

Saya membaca kedua tabel ini dengan cara yang sama. Baris menunjukkan label asli dan kolom menunjukkan hasil prediksi. Kotak yang disorot menunjukkan kesalahan. Dari baris ham ke kolom spam, email biasa salah ditandai sebagai spam. Itu *false positive*. Dari baris spam ke kolom ham, spam lolos ke kotak masuk. Itu *false negative*.

Di matriks kiri, Naive Bayes salah menandai 3 ham dan meloloskan 3 spam. Di matriks kanan, SVM hanya meloloskan 1 spam, tetapi salah menandai 6 ham. Jadi recall SVM yang tinggi punya konsekuensi. Lebih banyak email biasa bisa masuk ke folder spam dan terlewat oleh pengguna.

**Oper:** Selanjutnya, Aditya akan menguji apakah hasil ini stabil dan bagaimana kedua model di-tuning.

**Jika ditanya: Mana yang lebih penting, precision atau recall untuk spam?**

Untuk penyaring ini, saya memprioritaskan precision karena email penting bisa terlewat jika salah masuk folder spam. Recall tetap penting agar spam jarang lolos. Sebelum penyetelan, SVM hanya meloloskan 1 spam, tetapi salah menandai 6 ham. Naive Bayes salah menandai 3 ham.

> 🎤 **Muhammad Aditya** · slide 9–12

### Slide 9 · Cross-validation 5-fold (50 detik)

Untuk melihat konsistensi hasil awal, saya membagi 2.096 email latih menjadi lima bagian dengan proporsi kelas yang dijaga. Tiap bagian bergantian menjadi data validasi. Pada setiap giliran, *pipeline* menghitung ulang TF-IDF hanya dari bagian yang dipakai untuk melatih model.

Di kolom F1 paling kanan, rata-ratanya 0,9864 untuk Naive Bayes dan 0,9873 untuk SVM. Selisihnya jauh lebih kecil dari simpangan baku antarlipatan, sekitar 0,005. Urutan kedua model bisa berubah saat pembagian datanya berubah.

### Slide 10 · Hyperparameter tuning (60 detik)

Saya mencoba beberapa nilai alpha dan C dengan validasi silang. Grafik kiri menunjukkan hasil Naive Bayes. Kurvanya relatif datar, jadi perubahan alpha hanya sedikit menggeser F1. Saya memilih alpha 0,05 karena rata-rata F1 tertingginya 0,98722.

Di grafik kanan, efek C pada SVM lebih terlihat. Saat C 0,01, kesalahan saat pelatihan diberi penalti kecil dan F1 hanya sekitar 0,686. Kurva mencapai puncak pada C 10, dengan rata-rata F1 0,98821, lalu turun lagi pada nilai C berikutnya.

Kedua pilihan ini diambil dari puncak grafik masing-masing. Grafiknya berasal dari data latih. Setelah pengaturannya dipilih, saya ukur hasilnya pada data uji yang sama dengan evaluasi awal.

### Slide 11 · Evaluasi setelah tuning (60 detik)

Di tabel kiri, saya bandingkan hasil uji sebelum dan sesudah penyetelan. Setelah alpha Naive Bayes diubah menjadi 0,05, akurasinya naik ke 0,9924 dan F1 menjadi 0,9927. Kartu kanan atas menunjukkan 4 kesalahan. Ada 2 ham yang salah ditandai dan 2 spam yang lolos.

Setelah C SVM diubah menjadi 10, recall tetap 0,9964 dan F1 turun ke 0,9838. Kartu kanan bawah menunjukkan 9 kesalahan. Sebanyak 8 merupakan salah alarm, dan 1 spam lolos. Jadi penurunan F1 SVM datang dari bertambahnya email biasa yang ditandai sebagai spam. Jumlah spam yang ditangkap tetap sama.

**Jika ditanya: Kenapa F1 SVM dengan C = 10 malah turun di data uji?**

Saya memilih C dari F1 validasi silang di data latih. Di data uji, F1 turun dari 0,9873 ke 0,9838 ketika jumlah kesalahan naik dari 7 ke 9 email. Besarnya penurunan masih dalam skala simpangan baku validasi silang, sekitar ±0,005. Data uji dipakai untuk mengukur hasil, sehingga nilainya tidak dipakai untuk memilih ulang C.

### Slide 12 · Eksperimen tambahan (45 detik)

Grafik kiri membandingkan empat skenario dengan dan tanpa *stemming*. Pada tiap versi, saya mencoba *unigram*, yaitu kata tunggal, lalu menambahkan *bigram*, yaitu pasangan kata berurutan seperti *klik tautan*.

Dengan unigram, F1 Naive Bayes tetap 0,9927 meski teksnya melalui stemming. Bigram sempat menaikkan skor SVM, tetapi Naive Bayes dengan unigram masih memberi skor tertinggi. Jadi saya pakai kata tunggal tanpa stemming agar pemrosesannya lebih cepat.

**Oper:** Selanjutnya, Luqman akan membahas apa yang dipelajari model dan bagaimana model bekerja pada pesan Indonesia asli.

**Jika ditanya: Kenapa stemming tidak membantu?**

Pada percobaan ini, bobot TF-IDF pada kata tunggal sudah cukup membedakan spam dan ham. Pada teks terjemahan, Sastrawi bisa menyatukan bentuk kata yang punya makna berbeda dalam konteksnya, misalnya *perusahaan* menjadi *usaha*. Dengan unigram, F1 Naive Bayes tetap 0,9927, sementara stemming menambah beberapa menit pemrosesan.

---

## Analisis

> 🎤 **Luqman Syahreno** · slide 13–16

### Slide 13 · Kata paling berpengaruh (50 detik)

Saya lihat kata yang mendorong prediksi dengan membandingkan peluang kata antarkelas pada Naive Bayes dan membaca bobot kata pada SVM. Di daftar kiri ada *viagra*, *gratis*, dan *klik*. Kata-kata itu sering muncul dalam penawaran yang ditandai sebagai spam.

Di daftar kanan, garis putus-putus menandai nama dari korpus Enron, seperti *Enron*, *Vince*, dan *Kaminski*. Ini menunjukkan bahwa model memakai ciri khas email kantor Enron sebagai petunjuk ham. Kalau nama-nama itu jarang muncul pada pesan Indonesia asli, petunjuk yang dipakai model ikut berkurang. Di slide 15 saya tunjukkan bagaimana masalah ini terlihat pada SMS Indonesia asli.

### Slide 14 · Analisis kesalahan (55 detik)

Di bagian atas terlihat bahwa Naive Bayes salah pada 4 dari 524 email uji, dan SVM salah pada 9 email. Saya ambil beberapa contoh untuk melihat pola di balik angka itu. Di kiri, kedua model mengira buletin teknologi sebagai spam. SVM juga salah menandai majalah keuangan dan undangan acara. Email yang sah bisa memakai bahasa promosi seperti *gratis* atau *langganan*.

Di kanan ada spam yang lolos. Undangan perdagangan NYMEX lolos dari kedua model, sementara undangan pengiriman makalah lolos dari Naive Bayes. Topik energi dan riset juga muncul di email kerja Enron. Contoh ini menunjukkan bahwa kata yang sama bisa memberi petunjuk berbeda tergantung isi pesannya.

### Slide 15 · Uji generalisasi SMS (60 detik)

Saya menguji kedua model final pada 1.142 SMS Indonesia asli dengan prapemrosesan yang sama, tanpa melatih ulang. Di grafik kiri, akurasi Naive Bayes turun dari 99,2 persen pada email uji ke 67,6 persen pada SMS. SVM turun dari 98,3 ke 56,0 persen.

Dua kartu di kanan menunjukkan letak masalahnya. Penipuan dan promo masih banyak tertangkap. Recall spam sekitar 0,90 untuk Naive Bayes dan 0,96 untuk SVM. Kesalahan paling banyak terjadi pada ham. Dari 568 SMS normal, Naive Bayes menandai 315 sebagai spam, dan SVM menandai 480.

Contohnya, “Kamu yah yang ngajakin mereka.” ikut ditandai spam oleh Naive Bayes. Hasil ini sejalan dengan dugaan di slide 13 bahwa model terbiasa mengenali ham dari ciri email kantor Enron. SMS juga jauh lebih pendek dan sering memakai bahasa gaul. Dua slide berikutnya menguji pengaruh panjang pesan dan apa yang terjadi ketika model dilatih dengan SMS.

**Jika ditanya: Kenapa diuji dengan SMS, bukan email Indonesia?**

Dalam pencarian kelompok, kami belum menemukan dataset terbuka berisi email spam Indonesia asli yang berlabel. Email di folder spam Gmail anggota kelompok juga hampir semuanya berbahasa Inggris. Dataset SMS dari Rahmi dan Wibisono berisi pesan Indonesia asli, berlabel, tersedia terbuka, dan banyak dipakai dalam penelitian. Model hanya membaca isi teks pesan, bukan pengirim atau header email, jadi SMS tetap bisa diprediksi dengan cara yang sama. Evaluasi utama tetap data uji email di slide 11. Uji SMS adalah uji tambahan, dan penurunannya bercampur antara dua hal: teks terjemahan Enron dibanding bahasa Indonesia asli, serta email dibanding SMS yang lebih pendek. Slide 16 dan 17 mencoba memisahkan kedua hal itu.

**Jika ditanya: Kenapa model tidak dilatih ulang dengan SMS?**

Pada uji generalisasi ini, saya memakai model final yang sudah dilatih pada email tanpa melatihnya ulang, supaya hasilnya menunjukkan langsung kinerja model saat menerima SMS Indonesia asli. Pembanding yang dilatih dengan SMS ada di slide 17.

**Jika ditanya: Kenapa SMS promo operator dihitung sebagai spam?**

Saya mengikuti label dari dataset aslinya. Dataset ini membagi SMS menjadi normal, penipuan, dan promo, lalu penipuan dan promo saya gabung sebagai pesan yang tidak diinginkan, sama seperti email promosi di dataset utama yang berlabel spam. Pilihan ini juga tidak mengubah kesimpulan. Naive Bayes menandai 93,7% SMS promo sebagai spam, jadi promo bukan sumber masalah. Kesalahan terbesar ada di SMS normal: 315 dari 568 ditandai spam.

### Slide 16 · Uji panjang pesan (55 detik)

Email uji punya median 145 kata, sedangkan median SMS 17 kata. Untuk menguji pengaruh panjang, saya ambil 10, 15, 20, dan 50 kata pertama dari setiap email uji, lalu memprediksinya ulang dengan model final. Di grafik kiri, bahkan pada 10 kata, akurasi kedua model masih jauh di atas garis putus-putus untuk hasil pada SMS.

Lihat dua kartu di kanan. Naive Bayes salah menandai 11 dari 250 email ham yang dipotong jadi 10 kata, dibanding 315 dari 568 SMS normal. Jadi panjang pesan hanya menjelaskan sebagian kecil penurunan. Email yang dipotong masih membawa kosakata Enron, sehingga hasil ini mengarah pada perbedaan bahasa dan isi sebagai faktor yang lebih besar.

**Oper:** Kalau panjang pesan bukan penyebab utamanya, bagaimana dengan data latihnya? Dafa akan melanjutkan dengan model yang dilatih langsung dengan SMS.

**Jika ditanya: Kenapa tidak dipotong juga kosakata Enron-nya?**

Menghapus kosakata Enron juga akan mengubah isi email, sehingga kita mengubah dua hal sekaligus. Eksperimen ini sengaja hanya menguji panjang pesan. Slide 17 menguji sisi data latih dengan memakai SMS untuk melatih kedua model.

> 🎤 **Dafa Rafi Nur Wansyah** · slide 17–19

### Slide 17 · Pembanding in-domain (55 detik)

Di grafik kiri, batang muda menunjukkan hasil saat model dilatih dengan email dan diuji pada SMS. Batang gelap menunjukkan hasil saat model dilatih dan diuji pada 1.142 SMS dengan validasi silang lima lipatan berstrata. Prapemrosesan, TF-IDF, alpha, dan C tetap sama.

Seperti di kartu kanan, saat memakai data latih SMS, rata-rata akurasi naik ke 0,9343 untuk Naive Bayes dan 0,9632 untuk SVM. Kedua metode bekerja jauh lebih baik ketika data latih sesuai dengan jenis pesan yang diuji. Di sini SVM lebih unggul, kebalikan dari hasil pada data uji email.

**Jika ditanya: Kenapa alpha dan C tidak di-tuning ulang?**

Agar perbandingannya adil, saya mempertahankan seluruh pipeline, termasuk alpha 0,05 dan C 10. Yang saya ubah pada pelatihan hanya sumber data latihnya. Penyetelan ulang mungkin sedikit menaikkan skor.

**Jika ditanya: Kenapa SVM unggul di SMS?**

Kami tidak menguji penyebabnya. Kemungkinan berkaitan dengan karakter data yang berbeda.

---

## Penutup

### Slide 18 · Aplikasi demo (65 detik)

Di kiri ada tangkapan layar aplikasi Streamlit. Saya bisa menempelkan isi email, lalu membaca prediksi Naive Bayes dan SVM secara berdampingan. Seperti tertulis di panel kanan, Naive Bayes menampilkan probabilitas spam. SVM menampilkan skor keputusan. Kalau skornya positif, prediksinya spam.

Di bawah hasil prediksi, saya bisa melihat kata mana yang berpengaruh pada email itu. Merah berarti kata tersebut mendorong prediksi ke spam. Biru berarti kata itu mendorong prediksi ke ham. Perintah di bagian bawah slide, `streamlit run app.py`, membuka aplikasi dengan model yang sudah tersimpan.

Kartu terakhir menunjukkan tab kedua, *Uji data asli (SMS)*. Di sana ada hasil uji SMS yang tadi dibahas Luqman, lengkap dengan confusion matrix. Saya juga bisa mengambil SMS acak, misalnya SMS normal yang salah ditandai spam, lalu melihat kata mana yang membuat model keliru. Ringkasan dua eksperimen penyebab dari slide 16 dan 17 juga ada di tab ini.

### Slide 19 · Kesimpulan (50 detik)

Di kartu kiri, Multinomial Naive Bayes dengan alpha 0,05 mencapai F1 0,9927 dan salah pada 4 dari 524 email. Selisih dengan SVM masih dalam skala simpangan baku validasi silang.

Kartu tengah merangkum uji generalisasi. Akurasi Naive Bayes turun ke 0,676 pada SMS asli, sedangkan email yang dipotong menjadi 10 kata masih mencapai 0,941. Jadi panjang pesan hanya menjelaskan sebagian kecil penurunan. Di kartu kanan, ketika dilatih dan diuji pada SMS, hasilnya naik ke 0,934 untuk Naive Bayes dan 0,963 untuk SVM. Karena itu saya menyarankan pelatihan ulang dengan data Indonesia asli.

Terima kasih atas perhatiannya. Saya persilakan Bapak/Ibu dan teman-teman jika ada pertanyaan.

**Jika ditanya: Apakah model siap dipakai untuk email Indonesia sungguhan?**

Kesiapannya belum terbukti. Pada uji lintas domain, akurasi Naive Bayes turun ke 0,676 dan 315 dari 568 SMS normal ditandai spam. Ketika dilatih dan diuji pada SMS, rata-rata akurasinya naik ke 0,9343 untuk Naive Bayes dan 0,9632 untuk SVM. Untuk menilai kesiapan pada email Indonesia asli, saya perlu menguji model langsung pada email Indonesia asli yang berlabel.
