# Naskah Penjelasan Notebook

Setelah menyelesaikan slide bagiannya, setiap pembicara beralih ke Colab, menunjukkan sel yang sudah disiapkan, lalu kembali ke slide untuk membaca kalimat **Oper** jika ada. Jika waktunya digabung dengan jatah presentasi slide, pakai versi singkat dengan satu perhentian per orang, total sekitar **2 menit 30 detik**. Jika ada waktu tambahan, pakai versi lengkap dengan semua perhentian, total sekitar **6 menit 40 detik**. Kedua perkiraan sudah mencakup kegiatan menunjuk sel dan berpindah tampilan. Bagian **Jika ditanya tentang kode** dipakai saat tanya jawab.

## Persiapan sebelum presentasi

- Buka [notebook di Google Colab](https://colab.research.google.com/github/LuqmanSyah/project-kecerdasan-buatan/blob/main/klasifikasi-email-spam/Klasifikasi_Email_Spam_NB_SVM.ipynb). Pakai output yang sudah tersimpan. Hindari **Run all** saat presentasi karena unduhan Kaggle dan stemming dapat memakan beberapa menit.
- Buka **Daftar isi** lewat ikon di sisi kiri Colab. Klik judul bagian sesuai tabel untuk langsung melompat ke sel yang akan ditunjukkan. Perbesar tampilan dengan **Ctrl +** agar kode dan hasil terbaca dari jauh.
- Sepakati siapa yang memegang laptop dan menyiapkan bagian berikutnya. Buka slide dan Colab di dua tab, lalu letakkan masing-masing tab di jendela terpisah agar bisa berpindah dengan **Alt+Tab**.

## 🎤 Christopher Tupen · slide 1–4

| Bagian notebook | Yang ditunjuk di layar | Durasi |
|---|---|---:|
| 1. Download Dataset dari Kaggle | Pemanggilan `kagglehub.dataset_download` dan output `Path to dataset files`. | 12 detik |
| 2. Import Library | Baris impor `pandas`, `StemmerFactory`, dan `TfidfVectorizer`. | 8 detik |
| 3. Load Dataset | Output `File dataset` dan tabel `df.head()` dengan kolom `Kategori` dan `Pesan`. | 11 detik |
| 4. Memeriksa Data (EDA) | Output `df.info()`, tabel `value_counts()`, dan median pada tabel `describe()`. | 17 detik |
| 5. Membersihkan Data | Output jumlah data awal dan akhir serta tabel `df["label"].value_counts()`. | 13 detik |
| 8. Membagi Data Training dan Testing | Sel `train_test_split` dan output ukuran serta distribusi kelas train dan test. | 17 detik |

### Versi singkat · 30 detik

*Buka **8. Membagi Data Training dan Testing** dan tunjukkan jumlah serta distribusi kelas.*

Di sel ini saya memakai `train_test_split` untuk membagi email menjadi 2.096 data latih dan 524 data uji. Saya memakai `stratify=y` supaya proporsi spam dan ham tetap mirip di kedua kelompok. Pembagian ini juga memakai email yang sama untuk versi dengan stemming dan versi tanpa stemming, jadi hasil keduanya bisa dibandingkan.

*Kembali ke slide.*

### Versi lengkap · 1 menit 18 detik

#### 1. Download Dataset dari Kaggle

Saya mengunduh dataset email terjemahan Enron dengan `kagglehub.dataset_download`. Output ini menunjukkan folder tempat dataset tersimpan.

#### 2. Import Library

Di sini saya menyiapkan pustaka untuk membaca data, mengolah kata, dan melatih model. `pandas` dipakai untuk tabel, Sastrawi untuk prapemrosesan, dan scikit-learn untuk pemodelan.

#### 3. Load Dataset

Saya membaca `email_spam_indo.csv` dengan `pd.read_csv`. Dari `df.head()`, terlihat kolom `Kategori` untuk label dan `Pesan` untuk isi email.

#### 4. Memeriksa Data (EDA)

Saya memeriksa ukuran, distribusi kelas, dan panjang pesan. Data awal berisi 2.636 email, dengan median 179 kata untuk ham dan 117 kata untuk spam.

#### 5. Membersihkan Data

Saya membuang 16 teks duplikat, lalu mengubah kategori menjadi label angka. Tersisa 2.620 email, terdiri dari 1.368 spam dan 1.252 ham.

#### 8. Membagi Data Training dan Testing

Setelah prapemrosesan yang akan dijelaskan Ilham, saya membagi data dengan `train_test_split` dan `stratify=y`. Hasilnya 2.096 email latih dan 524 email uji dengan proporsi kelas yang mirip.

*Kembali ke slide.*

### Jika ditanya tentang kode

**Kenapa duplikat dibuang sebelum data dibagi?** Saya memakai `drop_duplicates` pada kolom pesan supaya salinan email yang sama tidak tersebar ke data latih dan data uji. Kalau itu terjadi, skor uji bisa terlalu tinggi.

**Apa fungsi `stratify=y`?** Saya memakai label di `y` untuk menjaga agar proporsi spam dan ham di data latih dan data uji mendekati proporsi data sebelum dibagi.

**Kenapa menetapkan `random_state`?** Saya menetapkannya supaya pembagian acak bisa diulang dengan hasil yang sama jika data masukannya sama. Dengan begitu, kedua model bisa dibandingkan pada email uji yang sama.

## 🎤 Ilham Firmansyah · slide 5–8

| Bagian notebook | Yang ditunjuk di layar | Durasi |
|---|---|---:|
| 6. Prapemrosesan Teks | Output `len(daftar_stopword)` serta contoh baris Asli, Dibersihkan, dan Stemming. | 15 detik |
| 7. Pisahkan Feature dan Label | Penetapan `X`, `X_stem`, dan `y`. | 8 detik |
| 9. TF-IDF | Sel `tfidf.fit_transform` dan `tfidf.transform`, lalu output jumlah fitur. | 12 detik |
| 10. Membuat Model | Deklarasi `nb` dengan `MultinomialNB` dan `svm` dengan `SVC`. | 8 detik |
| 11. Training Model | Sel `nb.fit` dan `svm.fit` beserta output objek model. | 7 detik |
| 12. Prediksi Data Testing | Sel `predict` dan output cuplikan `y_pred_nb`. | 7 detik |
| 13. Evaluasi Model | Grafik confusion matrix dan array keluaran `confusion_matrix`. | 15 detik |
| 14. Perbandingan Kedua Model | Tabel `hasil` dan kolom Precision, Recall, serta F1-score. | 14 detik |

### Versi singkat · 30 detik

*Buka **13. Evaluasi Model** dan tunjukkan grafik confusion matrix.*

Saya membandingkan label asli di baris dengan hasil prediksi di kolom. Naive Bayes salah menandai 3 ham dan meloloskan 3 spam, sedangkan SVM salah menandai 6 ham dan hanya meloloskan 1 spam. Jadi SVM menangkap lebih banyak spam, dengan konsekuensi lebih banyak email biasa masuk ke folder spam.

*Kembali ke slide.*

### Versi lengkap · 1 menit 26 detik

#### 6. Prapemrosesan Teks

Saya merapikan teks dan menyaring kata umum dengan daftar berisi 809 stopword. Pada contoh stemming, Sastrawi mengubah “tertahankan” menjadi “tahan”.

#### 7. Pisahkan Feature dan Label

Saya pisahkan masukan dari label. `X` berisi teks bersih, `X_stem` berisi teks hasil stemming, dan `y` berisi label spam atau ham.

#### 9. TF-IDF

Saya mempelajari kosakata dan bobot lewat `fit_transform` pada data latih, lalu menerapkannya ke data uji dengan `transform`. Hasilnya, kedua matriks punya 9.488 fitur.

#### 10. Membuat Model

Saya membuat `nb` sebagai Multinomial Naive Bayes dan `svm` sebagai SVM dengan kernel linear. Ini model awal yang akan disetel lagi oleh Aditya.

#### 11. Training Model

Saya panggil `fit` dengan `X_train_tfidf` dan `y_train`. Output memperlihatkan objek model yang sudah dilatih.

#### 12. Prediksi Data Testing

Saya panggil `predict` dengan `X_test_tfidf`. Cuplikan `y_pred_nb` menampilkan label prediksi Naive Bayes sebagai angka.

#### 13. Evaluasi Model

Saya lihat kotak kesalahan pada confusion matrix. Naive Bayes salah menandai 3 ham dan meloloskan 3 spam, sedangkan SVM salah menandai 6 ham dan meloloskan 1 spam.

#### 14. Perbandingan Kedua Model

Saya ringkas metrik dengan spam sebagai kelas positif. Tabel menunjukkan recall SVM lebih tinggi, tetapi F1 Naive Bayes, 0,9891, sedikit lebih tinggi.

*Kembali ke slide.*

### Jika ditanya tentang kode

**Kenapa data uji hanya memakai `transform`?** Saya memakai `fit_transform` untuk belajar kosakata dan bobot dari data latih. Dengan `transform`, data uji memakai kosakata dan bobot yang sama tanpa ikut menentukan keduanya.

**Apa fungsi `min_df`, `max_df`, dan `sublinear_tf`?** Saya memakai `min_df` untuk menyaring kata yang muncul di terlalu sedikit dokumen dan `max_df` untuk menyaring kata yang terlalu umum. `sublinear_tf=True` memakai skala log supaya pengulangan kata dalam satu email tidak menaikkan bobotnya secara linear.

**Kenapa memakai `pos_label` di `hitung_metrik`?** Saya tetapkan spam sebagai kelas positif, supaya precision, recall, dan F1 menjawab seberapa baik model menandai spam.

## 🎤 Muhammad Aditya · slide 9–12

| Bagian notebook | Yang ditunjuk di layar | Durasi |
|---|---|---:|
| 15. Cross-Validation (5-Fold) | Definisi `pipeline_nb` dan `pipeline_svm`, lalu kolom `f1` pada tabel dari `ringkas_cv`. | 18 detik |
| 16. Mencari Parameter Terbaik (Hyperparameter Tuning Sederhana) | Puncak grafik tuning dan output `Alpha terbaik` serta `C terbaik`. | 22 detik |
| 17. Evaluasi Model Setelah Tuning | Tabel `hasil_tuning`, terutama kolom F1-score sebelum dan sesudah tuning. | 20 detik |
| 18. Pengaruh Stemming dan N-gram | Tabel `hasil_skenario`, terutama baris Naive Bayes dengan unigram. | 18 detik |

### Versi singkat · 30 detik

*Buka **17. Evaluasi Model Setelah Tuning** dan tunjukkan kolom F1-score.*

Setelah memilih parameter dengan validasi silang pada data latih, saya melatih ulang model dan membandingkan F1 pada email uji yang sama. Naive Bayes naik dari 0,9891 ke 0,9927, sedangkan SVM turun dari 0,9873 ke 0,9838. Jadi pilihan terbaik di validasi silang belum tentu menaikkan skor pada data uji.

*Kembali ke slide.*

### Versi lengkap · 1 menit 18 detik

#### 15. Cross-Validation (5-Fold)

Saya memakai `cross_validate` pada data latih dengan `StratifiedKFold`. TF-IDF ada di dalam `Pipeline` supaya dipelajari ulang dari bagian latih tiap lipatan. Rata-rata F1 kedua model berdekatan, yaitu 0,9864 untuk Naive Bayes dan 0,9873 untuk SVM.

#### 16. Mencari Parameter Terbaik (Hyperparameter Tuning Sederhana)

Saya mencoba beberapa nilai `alpha` dan `C` dengan `cross_val_score` pada data latih. Dari rata-rata F1 tertinggi, saya memperoleh `alpha_terbaik` sebesar 0,05 dan `C_terbaik` sebesar 10.

#### 17. Evaluasi Model Setelah Tuning

Saya melatih ulang kedua pipeline dengan parameter terpilih, lalu mengeceknya pada email uji yang sama seperti Ilham. F1 Naive Bayes naik ke 0,9927, sedangkan F1 SVM turun ke 0,9838.

#### 18. Pengaruh Stemming dan N-gram

Saya membandingkan kata tunggal dan penambahan pasangan kata, masing-masing dengan dan tanpa stemming. Dengan kata tunggal, F1 Naive Bayes tetap 0,9927 setelah stemming. Saya pilih unigram tanpa stemming untuk pipeline final.

*Kembali ke slide.*

### Jika ditanya tentang kode

**Kenapa memakai `cross_validate` dengan `StratifiedKFold`?** Saya memakai `cross_validate` untuk menghitung beberapa metrik di setiap lipatan. `StratifiedKFold` menjaga proporsi kelas di tiap lipatan, dan `Pipeline` membuat TF-IDF belajar dari bagian latihnya saja.

**Kenapa `alpha_terbaik` kecil?** Nilai `alpha` mengatur seberapa kuat penghalusan peluang kata pada Naive Bayes. Saya memilih 0,05 karena memberi rata-rata F1 tertinggi di antara nilai yang dicoba pada validasi silang data latih.

**Apa yang diatur oleh `C` pada SVM?** `C` mengatur penalti pelanggaran margin saat pelatihan. Makin besar nilainya, makin besar penalti ketika ada contoh yang masuk ke dalam margin atau salah diklasifikasikan. Saya memilihnya berdasarkan rata-rata F1 validasi silang di data latih.

## 🎤 Luqman Syahreno · slide 13–16

| Bagian notebook | Yang ditunjuk di layar | Durasi |
|---|---|---:|
| 19. Analisis Kesalahan Prediksi | Output jumlah kesalahan dan kolom `label_asli` serta prediksi pada tabel `salah_nb` dan `salah_svm`. | 16 detik |
| 20. Kata yang Paling Berpengaruh | Daftar `Kata paling khas HAM` dari `top_ham_nb` dan `top_ham_svm`. | 18 detik |
| 22. Uji Generalisasi pada SMS Spam Bahasa Indonesia Asli | Tabel `hasil_sms` dan grafik confusion matrix SMS, terutama baris ham. | 24 detik |
| 23. Apakah Penurunan Disebabkan Pesan yang Pendek? | Baris 10 kata di tabel `hasil_potong` dan garis putus-putus pada grafik `Email dipotong vs SMS asli`. | 22 detik |

### Versi singkat · 30 detik

*Buka **22. Uji Generalisasi pada SMS Spam Bahasa Indonesia Asli** dan tunjukkan tabel `hasil_sms` serta grafik confusion matrix SMS.*

Saya memakai model final yang dilatih pada email untuk memprediksi 1.142 SMS Indonesia asli tanpa pelatihan ulang. Akurasinya turun ke 0,6760 untuk Naive Bayes dan 0,5604 untuk SVM. Di baris ham terlihat banyak SMS biasa masuk ke kolom spam, sejalan dengan dugaan bahwa model terbiasa mengenali ham dari ciri email Enron.

*Kembali ke slide.*

### Versi lengkap · 1 menit 20 detik

#### 19. Analisis Kesalahan Prediksi

Saya bandingkan label asli dengan prediksi akhir. Naive Bayes salah pada 4 email dan SVM pada 9 email, termasuk buletin teknologi yang ditandai spam oleh kedua model.

#### 20. Kata yang Paling Berpengaruh

Saya urutkan kata dari selisih log peluang pada Naive Bayes dan dari koefisien pada SVM. Nama seperti Enron, Vince, dan Kaminski muncul sebagai petunjuk ham. Daftar ini sejalan dengan dugaan bahwa model mengandalkan ciri dari email Enron.

#### 22. Uji Generalisasi pada SMS Spam Bahasa Indonesia Asli

Saya menerapkan model email tanpa pelatihan ulang pada 1.142 SMS asli setelah membuang duplikat. Akurasi turun ke 0,6760 untuk Naive Bayes dan 0,5604 untuk SVM. Di matriks, banyak SMS normal yang masuk kolom spam.

#### 23. Apakah Penurunan Disebabkan Pesan yang Pendek?

Saya potong email uji menjadi 10 kata pertama, lalu memprediksinya lagi dengan model yang sama. Akurasi Naive Bayes masih 0,9408 pada potongan itu dan kurva kedua model masih di atas hasil SMS. Ini menunjukkan bahwa panjang pesan hanya menjelaskan sebagian kecil penurunan.

*Kembali ke slide.*

### Jika ditanya tentang kode

**Kenapa model tidak dilatih ulang untuk uji SMS?** Saya ingin mengukur bagaimana model yang belajar dari email bekerja saat langsung menerima SMS asli. Karena itu, saya hanya memanggil `predict` pada `pipe_nb_final` dan `pipe_svm_final`. Dafa menunjukkan pembanding yang dilatih dengan SMS.

**Bagaimana arah bobot kata dibaca?** Untuk Naive Bayes, saya mengurangi log peluang kata pada ham dari log peluangnya pada spam lewat `feature_log_prob_`. Untuk SVM, saya memakai `coef_`. Pada kedua daftar, nilai positif mengarah ke spam dan nilai negatif ke ham.

**Kenapa email dipotong sebelum dibersihkan?** Saya ingin mengubah panjang pesan awal, jadi `potong_kata` mengambil kata pertama dari teks asli sesuai batas yang ditetapkan. Setelah itu, saya tetap memakai `bersihkan_teks` dan `hapus_stopword` seperti pada prediksi biasa.

## 🎤 Dafa Rafi Nur Wansyah · slide 17–19

| Bagian notebook | Yang ditunjuk di layar | Durasi |
|---|---|---:|
| 24. Pembanding In-Domain: Model Dilatih Langsung dengan SMS | Grafik dan tabel `perbandingan_domain`, terutama kolom akurasi saat dilatih dengan SMS. | 23 detik |
| 21. Prediksi Email Baru | Sel `prediksi_email` dan output spam serta ham dari `email_baru`. | 19 detik |
| 25. Menyimpan Model | Kedua panggilan `joblib.dump` dan output `['model_svm_spam.pkl']`. | 12 detik |
| 26. Kesimpulan | Poin tentang hasil uji email, uji SMS, dan saran di sel markdown terakhir. | 24 detik |

### Versi singkat · 30 detik

*Buka **24. Pembanding In-Domain: Model Dilatih Langsung dengan SMS** dan tunjukkan tabel `perbandingan_domain`.*

Setelah melihat hasil uji lintas domain dari Luqman, saya membandingkannya dengan model yang dilatih dan divalidasi langsung pada SMS. Akurasi Naive Bayes naik dari 0,6760 menjadi rata-rata 0,9343, sementara SVM naik dari 0,5604 menjadi rata-rata 0,9632. Jadi kedua model bekerja lebih baik pada SMS ketika data latihnya juga berupa SMS.

*Kembali ke slide.*

### Versi lengkap · 1 menit 18 detik

#### 24. Pembanding In-Domain: Model Dilatih Langsung dengan SMS

Saya memakai pipeline dan parameter yang sama untuk melatih dan menguji model langsung pada SMS lewat validasi silang berstrata. Rata-rata akurasi mencapai 0,9343 untuk Naive Bayes dan 0,9632 untuk SVM. Keduanya lebih tinggi dari hasil uji SMS yang tadi ditunjukkan Luqman.

#### 21. Prediksi Email Baru

Saya memakai `prediksi_email` pada contoh ini untuk membersihkan teks dan meneruskannya ke pipeline final. Di output, kedua model menandai pesan hadiah sebagai spam dan undangan rapat sebagai ham.

#### 25. Menyimpan Model

Saya menyimpan pipeline final dengan `joblib.dump`, sehingga TF-IDF dan model bisa dimuat bersama. Output ini menampilkan nama file dari panggilan terakhir, `model_svm_spam.pkl`.

#### 26. Kesimpulan

Saya rangkum hasilnya di sel terakhir. Naive Bayes mencapai F1 0,9927 pada email uji, tetapi akurasinya turun ke 0,6760 pada SMS asli. Ketika dilatih dengan SMS, akurasinya naik ke 0,9343 untuk Naive Bayes dan 0,9632 untuk SVM. Karena itu, saran kami adalah melatih ulang model dengan data Indonesia asli.

*Kembali ke slide.*

### Jika ditanya tentang kode

**Kenapa `alpha` dan `C` tidak disetel ulang untuk SMS?** Saya memakai `alpha_terbaik` dan `C_terbaik` dari eksperimen email untuk mempertahankan pengaturan model saat membandingkan sumber data latih. Skor ini berasal dari pengaturan tersebut, sehingga saya belum tahu apakah penyetelan khusus SMS akan memberi skor lebih tinggi.

**Apakah `prediksi_email` mengembalikan probabilitas spam?** Fungsi ini memanggil `predict`, lalu membaca hasilnya dari `nama_label`. Keluarannya berupa label “spam” atau “ham”.

**Apa yang tersimpan lewat `joblib.dump`?** Saya menyimpan pipeline final yang berisi TF-IDF dan model terlatih. Saat memprediksi email baru, `bersihkan_teks` dan `hapus_stopword` tetap dipanggil oleh `prediksi_email` sebelum teks masuk ke pipeline.

## Jika diminta menjalankan satu sel

Buka **21. Prediksi Email Baru** dan jalankan sel terakhir yang dimulai dengan `for teks in email_baru:`. Sel ini hanya membersihkan dan memprediksi contoh email, jadi cepat jika sel-sel di atasnya sudah dijalankan di sesi Colab yang sama. Di sesi baru, output tersimpan bisa dibaca, tetapi fungsi, contoh email, dan model baru tersedia setelah sel-sel sebelumnya dijalankan. Proses itu bisa memakan beberapa menit. Jika sudah sepakat untuk demo langsung, jalankan **Run all** sekitar **10 menit sebelum presentasi** dan pertahankan sesi Colab yang sama.
