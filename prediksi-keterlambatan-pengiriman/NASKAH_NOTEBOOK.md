# Naskah Notebook

Naskah ini menjelaskan isi tiap sel di [notebook utama](notebooks/Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb). Nomor sel dihitung dari atas, mulai dari sel badge Colab sebagai Sel 1. Sel markdown cukup diringkas, sedangkan sel kode dijelaskan apa yang dikerjakan dan apa hasilnya.

Pembagian pembaca:

| Pembaca | Bagian notebook | Sel |
|---|---|---|
| Muhammad Aditya | Pendahuluan, 1. Instalasi, 2. Import, 3. Load Dataset | 1–8 |
| Ilham Firmansyah | 4. EDA, 5. Data Preprocessing, 6. Feature Engineering | 9–23 |
| Christopher Tupen | 7. Pembagian Dataset, 8. Training Random Forest, 9. Training XGBoost | 24–41 |
| Dafa Rafi Nur Wansyah | 10. Evaluasi dan Perbandingan Model, sampai Testing split waktu | 42–52 |
| Luqman Syahreno | Split acak vs split waktu, 11. Analisis Hasil, 12. Kesimpulan, Menyimpan Model | 53–62 |

---

## Muhammad Aditya · Pembuka sampai load dataset

**Sel 1 · Badge Colab (markdown).** Tombol ini membuka notebook langsung di Google Colab, jadi notebook bisa dijalankan tanpa instalasi di komputer sendiri.

**Sel 2 · Judul dan pendahuluan (markdown).** Notebook ini memprediksi risiko keterlambatan pesanan e-commerce Olist dari Brasil, periode 2016–2018. Skor risiko diberikan saat checkout, yaitu ketika pesanan baru dibuat. Pesanan yang tiba melewati tanggal estimasi diberi label 1, atau terlambat. Dua keputusan sudah diambil di notebook eksperimen: Random Forest memakai Random Undersampling, XGBoost memakai Class Weighting, dan input-nya 10 fitur logistik dari skenario G. Evaluasi utama memakai split waktu.

**Sel 3 · Judul bagian 1 (markdown).** Bagian ini memasang library yang belum tersedia di Colab.

**Sel 4 · `!pip install -q xgboost` (kode).** Perintah ini memasang XGBoost. Opsi `-q` membuat proses instalasi tidak menampilkan log panjang.

**Sel 5 · Judul bagian 2 (markdown).** Daftar library dan kegunaannya.

**Sel 6 · Import library (kode).** Sel ini memuat semua library yang dipakai:
- `Path` untuk mencari lokasi file, `joblib` untuk menyimpan model.
- `pandas` dan `numpy` untuk mengolah data, `matplotlib` untuk grafik.
- Dari scikit-learn: `ColumnTransformer`, `OneHotEncoder`, dan `SimpleImputer` untuk preprocessing. `Pipeline` untuk menggabungkan preprocessing dan model. `RandomForestClassifier` dan `DummyClassifier` sebagai model. `train_test_split` untuk split acak. Fungsi metrik seperti `average_precision_score`, `f1_score`, dan `confusion_matrix` untuk evaluasi.
- `XGBClassifier` dari library XGBoost.

**Sel 7 · Judul bagian 3 (markdown).** Dataset yang dipakai sudah berisi fitur, hasil dari notebook `Feature_Engineering.ipynb`.

**Sel 8 · Membaca dataset (kode).** Sel ini mencari file `data/dataset_fitur.csv.gz` mulai dari folder kerja lalu naik ke folder induknya. Kalau file tidak ditemukan, misalnya saat di Colab, data diambil dari GitHub lewat `URL_DATASET`. Saat dibaca dengan `pd.read_csv`, tiga kolom tanggal (waktu beli, waktu tiba, dan tanggal estimasi) langsung diubah menjadi tipe tanggal. Kolom `bulan`, `hari_dalam_minggu`, dan `jam` disimpan sebagai bilangan bulat. Hasilnya disimpan di DataFrame `df`.

---

## Ilham Firmansyah · EDA sampai feature engineering

**Sel 9 · Judul bagian 4 (markdown).** Bagian ini melihat jumlah pesanan tepat waktu dan terlambat.

**Sel 10 · Tabel distribusi kelas (kode).** `value_counts()` menghitung jumlah pesanan per nilai kolom `terlambat`. Label 0 dan 1 diganti menjadi "Tepat waktu" dan "Terlambat", lalu persennya dihitung dari total pesanan. Hasilnya, dari 96.470 pesanan ada 89.936 tepat waktu (93,23%) dan 6.534 terlambat (6,77%). Datanya sangat tidak seimbang.

**Sel 11 · Pengantar grafik (markdown).**

**Sel 12 · Grafik batang distribusi kelas (kode).** Tabel tadi digambar sebagai grafik batang. Batang "Terlambat" jauh lebih pendek daripada "Tepat waktu".

**Sel 13 · Pengantar grafik bulanan (markdown).**

**Sel 14 · Keterlambatan per bulan (kode).** Tanggal beli diubah menjadi periode bulan dengan `dt.to_period("M")`. Data dikelompokkan per bulan, lalu rata-rata kolom `terlambat` dikali 100 untuk mendapat persen terlambat. Hasilnya digambar sebagai grafik garis.

**Sel 15 · Interpretasi EDA (markdown).** Tingkat keterlambatan naik tajam pada awal 2018 lalu turun menjelang pertengahan tahun. Karena polanya berubah dari waktu ke waktu, model perlu diuji pada periode setelah data training.

**Sel 16 · Judul bagian 5 (markdown).** Bagian ini memeriksa nilai kosong. Pengisian nilai kosong dan encoding tidak dilakukan di sini, melainkan di dalam pipeline, supaya hanya belajar dari data training.

**Sel 17 · Daftar fitur dan cek nilai kosong (kode).** Sel ini mendefinisikan dua daftar. `fitur_numerik` berisi 8 fitur angka, dan `fitur_kategori` berisi 2 fitur negara bagian. `isna().sum()` menghitung nilai kosong di setiap fitur.

**Sel 18 · Hasil cek nilai kosong (markdown).** Hanya berat dan volume yang kosong, masing-masing pada 16 pesanan. Fitur lain lengkap.

**Sel 19 · Judul bagian 6 dan tabel fitur (markdown).** Tabel ini menjelaskan arti 10 fitur final, misalnya `jarak_km` adalah jarak garis lurus ke penjual terjauh dan `estimasi_hari` adalah jumlah hari dari pembelian sampai tanggal estimasi tiba.

**Sel 20 · Ringkasan statistik fitur (kode).** Kedua daftar fitur digabung menjadi `FITUR_FINAL`. `describe(include="all")` menampilkan statistik setiap fitur: rata-rata, minimum, dan maksimum untuk fitur angka, serta jumlah kategori unik dan kategori terbanyak untuk fitur kategori.

**Sel 21 · Pengantar grafik jarak (markdown).**

**Sel 22 · Keterlambatan menurut jarak (kode).** `pd.cut` membagi jarak menjadi lima kelompok: 0–50, 50–200, 200–500, 500–1.000, dan lebih dari 1.000 km. Persen terlambat dihitung per kelompok lalu digambar sebagai grafik batang. Grafik ini menunjukkan bahwa makin jauh jaraknya, makin tinggi persen keterlambatannya.

**Sel 23 · Alasan pemilihan fitur (markdown).** Fitur produk, harga, pembayaran, waktu beli, dan riwayat penjual dikeluarkan. Alasannya, 10 fitur logistik memberi AP split waktu yang lebih tinggi dan lebih mudah diisi saat checkout.

---

## Christopher Tupen · Pembagian dataset sampai training XGBoost

**Sel 24 · Judul bagian 7 (markdown).** Data dibagi 60/20/20 menurut urutan waktu pembelian. Split acak dengan proporsi yang sama dipakai sebagai pembanding.

**Sel 25 · Split waktu (kode).** Dataset sudah urut berdasarkan waktu beli. Batas dihitung di 60% dan 80% jumlah baris, lalu data dipotong dengan `iloc` menjadi training, validation, dan testing. Setelah itu ada satu langkah penting: pesanan training yang belum tiba sebelum awal validation dibuang. Di dunia nyata, label pesanan seperti itu belum diketahui pada saat model dilatih. Sel ini mencetak tanggal awal validation dan jumlah pesanan yang dibuang.

**Sel 26 · Split acak (kode).** `train_test_split` dipanggil dua kali. Pemanggilan pertama memisahkan 20% data untuk testing. Pemanggilan kedua mengambil 25% dari sisanya untuk validation, sehingga hasil akhirnya 60/20/20. `stratify` menjaga proporsi kelas terlambat tetap sama di setiap bagian, dan `random_state=42` membuat hasilnya bisa diulang.

**Sel 27 · Ringkasan split waktu (kode).** Untuk setiap subset, sel ini mencatat tanggal awal, tanggal akhir, jumlah pesanan, dan persen terlambat, lalu menampilkannya dalam satu tabel.

**Sel 28 · Interpretasi split (markdown).** Persen terlambat di validation hampir dua kali lipat training, lalu turun lagi di testing. Preprocessor hanya belajar dari data training.

**Sel 29 · Fungsi `buat_preprocessor()` (kode).** Fungsi ini membuat `ColumnTransformer` dengan dua langkah:
- Fitur kategori diubah dengan `OneHotEncoder`. Kategori yang muncul kurang dari 100 kali digabung menjadi satu kelompok "jarang". `handle_unknown="infrequent_if_exist"` membuat kategori baru yang tidak ada di training ikut masuk kelompok itu, sehingga tidak menyebabkan error.
- Nilai kosong pada fitur numerik diisi dengan median dari data training lewat `SimpleImputer`.

Kolom lain dibuang (`remainder="drop"`). Preprocessor dibuat sebagai fungsi supaya setiap model mendapat preprocessor baru yang belum pernah melihat data lain.

**Sel 30 · Memisahkan X dan y (kode).** `X` berisi 10 fitur final, sedangkan `y` berisi label `terlambat`. Ini dilakukan untuk training dan validation.

**Sel 31 · Judul bagian 8 (markdown).** Random Forest dilatih dengan data yang sudah diseimbangkan, lalu lima nilai `min_samples_leaf` dicoba.

**Sel 32 · Fungsi `undersampling(X, y)` (kode).** Fungsi ini mengambil semua pesanan terlambat, lalu mengambil pesanan tepat waktu secara acak dengan jumlah yang sama. Keduanya digabung, urutannya diacak, dan fungsi mengembalikan `X` dan `y` baru dengan perbandingan kelas 1:1.

**Sel 33 · Fungsi `buat_rf()` dan hasil undersampling (kode).** `buat_rf(min_samples_leaf)` membuat `Pipeline` yang berisi preprocessor lalu `RandomForestClassifier` dengan 200 pohon. `min_samples_leaf` adalah jumlah minimum data di setiap daun pohon. Makin besar nilainya, makin sederhana pohonnya. Sel ini juga menjalankan undersampling dan membandingkan jumlah kelas sebelum dan sesudahnya.

**Sel 34 · Tuning Random Forest (kode).** Loop mencoba `min_samples_leaf` = 1, 3, 5, 10, dan 20. Pada setiap percobaan, model dilatih pada data undersampling, memprediksi peluang terlambat di validation dengan `predict_proba`, lalu AP-nya dihitung. `np.argmax` memilih nilai dengan AP tertinggi, dan model terbaik disimpan di variabel `rf`. `%%time` menampilkan lama prosesnya.

**Sel 35 · Grafik tuning Random Forest (kode).** Grafik AP validation untuk setiap nilai `min_samples_leaf`.

**Sel 36 · Hasil tuning Random Forest (markdown).** AP tertinggi adalah 0,2076 pada `min_samples_leaf=20`.

**Sel 37 · Judul bagian 9 (markdown).** XGBoost tidak memakai undersampling. Sebagai gantinya, kesalahan pada kelas terlambat diberi bobot lebih besar. Ada empat nilai `max_depth` yang dicoba.

**Sel 38 · Fungsi `buat_xgb()` dan bobot kelas (kode).** `buat_xgb(max_depth, bobot_positif)` membuat `Pipeline` yang berisi preprocessor lalu `XGBClassifier` dengan 300 pohon dan learning rate 0,05. Setiap pohon hanya memakai 80% data dan 80% fitur supaya tidak overfitting. `scale_pos_weight` diisi dengan `bobot_positif`, yaitu jumlah pesanan tepat waktu dibagi jumlah pesanan terlambat di training. Dengan begitu, satu pesanan terlambat dianggap setara dengan sekitar 18,76 pesanan tepat waktu.

**Sel 39 · Tuning XGBoost (kode).** Polanya sama dengan Random Forest. `max_depth` = 3, 4, 6, dan 8 dicoba, tetapi model dilatih pada data training asli tanpa undersampling. Model dengan AP validation tertinggi disimpan di variabel `xgb`.

**Sel 40 · Grafik tuning XGBoost (kode).** Grafik AP validation untuk setiap nilai `max_depth`.

**Sel 41 · Hasil tuning XGBoost (markdown).** AP tertinggi adalah 0,2167 pada `max_depth=3`. Hasil ini lebih tinggi daripada Random Forest.

---

## Dafa Rafi Nur Wansyah · Evaluasi dan pemilihan model

**Sel 42 · Judul bagian 10 (markdown).** Threshold setiap model dipilih dari F1 tertinggi di validation. Dua model dummy dipakai sebagai pembanding minimum: `most_frequent` selalu menebak tepat waktu, sedangkan `stratified` menebak acak sesuai proporsi kelas.

**Sel 43 · Fungsi `cari_threshold()` (kode).** Model mengeluarkan peluang antara 0 dan 1, jadi kita perlu menentukan batas peluang yang dianggap "terlambat". `precision_recall_curve` menghitung precision dan recall untuk setiap kemungkinan threshold, lalu F1 dihitung dari keduanya. Angka `1e-12` mencegah pembagian dengan nol. Elemen terakhir dibuang karena tidak memiliki threshold. Fungsi ini mengembalikan threshold dengan F1 tertinggi beserta nilai F1-nya.

**Sel 44 · Fungsi `hitung_metrik()` (kode).** Peluang diubah menjadi prediksi 0 atau 1 dengan threshold. Fungsi ini lalu mengembalikan Accuracy, Precision, Recall, F1, ROC-AUC, dan AP, ditambah isi confusion matrix (TN, FP, FN, TP). Perlu dicatat bahwa ROC-AUC dan AP dihitung dari peluang, jadi tidak bergantung pada threshold.

**Sel 45 · Menyiapkan model dan threshold (kode).** Random Forest, XGBoost, dan dua dummy dimasukkan ke dictionary `model_waktu`. Setiap model memprediksi peluang di validation. Model asli mendapat threshold dari `cari_threshold`, sedangkan dummy memakai threshold bawaan 0,5.

**Sel 46 · Tabel metrik validation (kode).** `hitung_metrik` dijalankan untuk setiap model, lalu hasilnya ditampilkan dalam tabel berisi threshold, AP, ROC-AUC, Precision, Recall, dan F1.

**Sel 47 · Aturan pemilihan model (markdown).** Model dipilih berdasarkan AP validation tertinggi. Kalau selisih AP kedua model kurang dari 0,005, F1 yang dipakai sebagai penentu. Model dan threshold dikunci sebelum melihat data testing.

**Sel 48 · Memilih model final (kode).** Sel ini menghitung selisih AP Random Forest dan XGBoost. Selisihnya 0,0091, lebih dari 0,005, jadi AP yang dipakai. `idxmax()` memilih XGBoost. Pipeline dan threshold-nya disimpan sebagai `pipeline_final` dan `threshold_final`, yaitu 0,6239.

**Sel 49 · Ketahanan pilihan model (markdown).** Pilihan ini diuji ulang di notebook validasi bergulir pada empat periode berbeda. XGBoost tetap unggul di keempatnya, dengan rata-rata AP 0,2053 dibanding 0,1894. Jadi pilihan model tidak hanya kebetulan cocok dengan satu periode.

**Sel 50 · Pengantar testing (markdown).** Testing dijalankan sekali dengan threshold yang sudah dikunci. Periode testing pernah dipakai di versi proyek sebelumnya, jadi hasilnya bersifat retrospektif.

**Sel 51 · Metrik testing split waktu (kode).** Semua model memprediksi data testing, lalu `hitung_metrik` dijalankan dengan threshold dari validation. Kolom TN, FP, FN, dan TP diubah menjadi bilangan bulat. XGBoost mendapat AP 0,0771, atau 2,21 kali baseline 0,0349. Dummy `most_frequent` punya accuracy tertinggi (0,9651), tetapi recall-nya 0 karena tidak pernah menebak terlambat. Ini alasan accuracy tidak dipakai sebagai metrik utama.

**Sel 52 · Confusion matrix (kode).** Confusion matrix Random Forest dan XGBoost ditampilkan berdampingan dengan `ConfusionMatrixDisplay`. XGBoost menangkap 351 dari 674 pesanan terlambat, dengan 4.056 peringatan palsu.

---

## Luqman Syahreno · Split acak, analisis, kesimpulan, dan penyimpanan model

**Sel 53 · Pengantar split acak (markdown).** Kedua model dilatih ulang pada split acak dengan hyperparameter yang sama, supaya kita bisa melihat seberapa besar pengaruh cara membagi data.

**Sel 54 · Melatih ulang di split acak (kode).** Sel ini memisahkan X dan y untuk training, validation, dan testing acak. Undersampling dijalankan lagi untuk Random Forest, dan bobot kelas dihitung ulang untuk XGBoost. Model dibuat dengan `leaf_terbaik` dan `depth_terbaik` dari tuning split waktu. Dua dummy juga dilatih ulang.

**Sel 55 · Tabel perbandingan waktu vs acak (kode).** Untuk setiap model, threshold dicari dari validation acak (dummy tetap 0,5), lalu metrik dihitung di testing acak. `pd.concat` menggabungkan hasil testing waktu dan acak ke dalam satu tabel. AP XGBoost di split acak 0,1588, sekitar dua kali lipat split waktu.

**Sel 56 · Judul bagian 11 (markdown).** AP model yang menebak asal sama dengan proporsi kelas terlambat. Karena itu AP model dibagi dengan proporsi tersebut untuk mendapatkan lift, yaitu berapa kali model lebih baik daripada tebakan.

**Sel 57 · Tabel lift AP (kode).** Untuk validation waktu, testing waktu, dan testing acak, sel ini mengambil proporsi terlambat (baseline) dan AP model final, lalu membaginya. Lift testing waktu 2,21 kali dan testing acak 2,34 kali. Angkanya berdekatan, jadi turunnya AP di split waktu sebagian besar karena data testing memang lebih sedikit yang terlambat.

**Sel 58 · Performa per bulan (kode).** Skor model di testing waktu disalin ke tabel `df_uji` bersama bulan beli dan prediksi 0/1. Untuk setiap bulan, sel ini menghitung jumlah pesanan, persen terlambat, AP, dan recall. Kalau suatu bulan tidak punya pesanan terlambat, AP dan recall diisi kosong (`NaN`) karena tidak bisa dihitung.

**Sel 59 · Analisis hasil (markdown).** Persen terlambat bergeser dari 5,06% (training) ke 9,93% (validation), lalu ke 3,49% (testing). Split acak terlihat lebih bagus karena data training dan testing-nya berasal dari periode yang sama. Split waktu lebih jujur karena model diuji pada periode yang belum pernah dilihat. Recall per bulan bervariasi dari 0 di akhir Mei sampai 0,58 di Agustus.

**Sel 60 · Kesimpulan (markdown).** XGBoost dengan `max_depth=3` terpilih, dengan threshold 0,6239. Di testing waktu, AP-nya 0,0771 dibanding baseline 0,0349. Keluaran model adalah skor risiko yang belum dikalibrasi, cocok untuk memprioritaskan pemantauan tetapi belum untuk keputusan otomatis. Data hanya mencakup Brasil 2016–2018, jadi penggunaannya terbatas pada demonstrasi akademis.

**Sel 61 · Pengantar penyimpanan model (markdown).** Pipeline yang disimpan adalah pipeline yang diuji pada testing, yang hanya dilatih pada training split waktu.

**Sel 62 · Menyimpan model (kode).** Sel ini menentukan folder proyek: folder induk kalau dijalankan lokal, atau folder kerja kalau di Colab. Folder `models` dibuat jika belum ada. `joblib.dump` menyimpan pipeline, threshold, daftar fitur, dan nama model ke `models/model_final.pkl`. File inilah yang dibaca aplikasi demo `app.py`.
