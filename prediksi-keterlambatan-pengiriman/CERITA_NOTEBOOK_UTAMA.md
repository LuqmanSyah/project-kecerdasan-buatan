# Cerita notebook utama

[Notebook utama](notebooks/Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb) membandingkan Random Forest dan XGBoost untuk menilai risiko keterlambatan saat checkout. Pertanyaannya adalah apakah informasi yang tersedia ketika pesanan dibuat bisa membantu menempatkan pesanan yang akhirnya terlambat di urutan prioritas. Average Precision (AP) dipakai sebagai metrik utama karena pesanan terlambat jarang dan AP tebakan acak sama dengan proporsi kelas positif pada data yang sedang dievaluasi.

## 1. Instalasi library

Sel instalasi menyiapkan XGBoost lewat pip untuk sesi Colab. Dengan paket ini tersedia, notebook bisa melatih XGBoost dan membandingkannya dengan Random Forest dalam alur evaluasi yang sama.

## 2. Import library

Pandas dan NumPy dipakai untuk mengolah data, Matplotlib untuk grafik, serta scikit-learn dan XGBoost untuk preprocessing, training, dan evaluasi. Sel impor juga menyiapkan Joblib untuk menyimpan pipeline model di akhir notebook.

## 3. Load dataset

Notebook mencari [data/dataset_fitur.csv.gz](data/dataset_fitur.csv.gz) dari direktori kerja ke direktori induknya, lalu memakai salinan dari branch `main` di GitHub sebagai cadangan. Saat dibaca ke DataFrame, timestamp pembelian, kedatangan, dan estimasi diubah menjadi datetime. Hasilnya siap dikelompokkan menurut bulan pembelian dan dipotong berdasarkan waktu kedatangan.

## 4. Exploratory data analysis

Dari 96.470 pesanan, 6.534 terlambat (6,7731%). Grafik kelas memperlihatkan ketimpangan ini, sedangkan grafik bulanan menunjukkan lonjakan keterlambatan pada awal 2018 dan penurunan tajam menjelang pertengahan tahun. Perubahan tersebut mendorong pemakaian split waktu sebagai evaluasi utama. Alur pembuatan label dan grafiknya ada di [cerita dataset](CERITA_DATASET.md).

## 5. Data preprocessing

Pemeriksaan nilai kosong menemukan bahwa berat total dan volume total masing-masing kosong pada 16 pesanan. Di dalam pipeline, fitur numerik diisi dengan median training dan fitur kategori diubah dengan one-hot encoding. Encoder menggabungkan kategori yang frekuensinya di bawah batas `min_frequency=100`.

Preprocessor di-fit hanya pada data training yang masuk ke masing-masing pipeline, termasuk sampel yang sudah di-undersampling untuk Random Forest. Validation dan testing ditransformasi dengan median dan kategori yang sudah dipelajari pada training. Dengan cara ini, distribusi validation dan testing tidak ikut menentukan transformasi, sehingga mencegah leakage pada tahap preprocessing.

## 6. Feature engineering

Bagian ini memakai fitur yang sudah dibuat oleh [notebook Feature Engineering](notebooks/Feature_Engineering.ipynb). Skenario G dari [eksperimen feature selection](notebooks/eksperimen/pendukung/Eksperimen_Feature_Selection.ipynb) menetapkan 10 fitur logistik sebagai input. Fiturnya mencakup jarak penjual terjauh, indikator adanya penjual di negara bagian lain, jumlah barang dan penjual, berat dan volume total, ongkir total, estimasi hari, serta negara bagian pembeli dan penjual utama.

Notebook menampilkan ringkasan fitur dan grafik keterlambatan menurut kelompok jarak. Kelompok jarak terjauh memiliki proporsi keterlambatan tertinggi. Skenario G memberi rata-rata AP waktu yang lebih tinggi daripada kandidat aturan dan menyederhanakan input saat checkout. Dengan pilihan itu, notebook memakai daftar fitur yang sama untuk kedua model dan kedua protokol split.

## 7. Pembagian dataset

Pesanan dibagi menurut urutan pembelian dengan rasio awal 60/20/20. Training dipotong sebanyak 3.688 pesanan yang belum sampai saat validation dimulai. Label pesanan tersebut baru diketahui ketika pesanan tiba, sehingga memasukkannya akan memberi training informasi yang baru tersedia setelah cutoff.

Tabel keluaran mencatat 54.194 pesanan training serta masing-masing 19.294 pesanan validation dan testing. Proporsi terlambatnya berturut-turut 5,0614%, 9,9305%, dan 3,4933%. Validation dipakai untuk memilih konfigurasi dan threshold, lalu testing dipakai untuk evaluasi setelah pilihan tersebut dikunci. Notebook juga menyiapkan split acak berstratifikasi dengan rasio 60/20/20 sebagai pembanding.

## 8. Training Random Forest

[Eksperimen class balancing](notebooks/eksperimen/pendukung/Eksperimen_Class_Balancing.ipynb) memilih Random Undersampling untuk Random Forest berdasarkan AP validation split waktu. Notebook utama mengambil sampel dari kelas tepat waktu hingga kedua kelas training masing-masing berisi 2.743 pesanan.

Random Forest memakai 200 pohon dengan `random_state=42`. Notebook menguji `min_samples_leaf` bernilai 1, 3, 5, 10, dan 20. AP validation tertinggi adalah 0,2076 pada `min_samples_leaf=20`, nilai terbesar di grid. Hasil ini menjadi konfigurasi yang dibawa ke evaluasi, dengan ruang untuk menguji nilai yang lebih besar pada eksperimen lanjutan.

![AP validation menurut min_samples_leaf Random Forest](images/tuning_min_samples_leaf_rf.png)

## 9. Training XGBoost

[Eksperimen class balancing](notebooks/eksperimen/pendukung/Eksperimen_Class_Balancing.ipynb) memilih class weighting untuk XGBoost. Notebook melatih model dengan seluruh data training split waktu dan menetapkan `scale_pos_weight` dari rasio jumlah pesanan tepat waktu terhadap jumlah pesanan terlambat. Bobot yang dihasilkan adalah 18,7572.

XGBoost membangun 300 pohon bertahap dengan `learning_rate` 0,05, `subsample` 0,8, `colsample_bytree` 0,8, dan `random_state=42`. Grid `max_depth` mencakup 3, 4, 6, dan 8. AP validation tertinggi adalah 0,2167 pada `max_depth=3`. Pipeline ini kemudian dibandingkan dengan pipeline Random Forest terpilih.

![AP validation menurut max_depth XGBoost](images/tuning_max_depth_xgb.png)

## 10. Evaluasi dan perbandingan model

### Menentukan threshold dan memilih model

Notebook mengambil threshold yang memaksimalkan F1 masing-masing model pada validation split waktu. Dua dummy menjadi pembanding. `most_frequent` selalu memilih kelas mayoritas, sedangkan `stratified` menebak mengikuti proporsi kelas training. Keduanya memakai threshold bawaan 0,5000.

| Validation split waktu | Threshold | AP | ROC-AUC | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest | 0,5986 | 0,2076 | 0,6807 | 0,2455 | 0,3862 | 0,3002 |
| XGBoost | 0,6239 | 0,2167 | 0,7024 | 0,2372 | 0,3977 | 0,2972 |
| Dummy most_frequent | 0,5000 | 0,0993 | 0,5000 | 0,0000 | 0,0000 | 0,0000 |
| Dummy stratified | 0,5000 | 0,0990 | 0,4980 | 0,0921 | 0,0465 | 0,0618 |

Model final dipilih berdasarkan AP validation tertinggi. Jika selisih AP kurang dari 0,005, F1 validation pada threshold masing-masing menjadi penentu. XGBoost unggul dengan selisih AP 0,0091, sehingga pipeline XGBoost dan threshold 0,6239 dikunci sebelum testing.

[Validasi bergulir](notebooks/eksperimen/lanjutan/Eksperimen_Validasi_Bergulir.ipynb) menguji pilihan ini pada empat jendela berurutan selama Desember 2017–Mei 2018, sebelum periode testing. XGBoost unggul di keempat jendela, dengan rata-rata AP 0,2053 dibanding 0,1894 untuk Random Forest. Konfigurasi `max_depth=3`, class weighting, dan fitur logistik G juga bertahan.

### Testing split waktu

Model dan dummy dievaluasi sekali pada split waktu dengan threshold yang sudah ditetapkan di validation.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest | 0,8290 | 0,0451 | 0,1929 | 0,0731 | 0,6227 | 0,0467 |
| XGBoost | 0,7730 | 0,0796 | 0,5208 | 0,1382 | 0,7287 | 0,0771 |
| Dummy most_frequent | 0,9651 | 0,0000 | 0,0000 | 0,0000 | 0,5000 | 0,0349 |
| Dummy stratified | 0,9195 | 0,0445 | 0,0638 | 0,0524 | 0,5071 | 0,0355 |

Confusion matrix XGBoost menunjukkan bahwa 351 dari 674 pesanan terlambat terdeteksi, sementara 4.056 pesanan tepat waktu ikut ditandai. Ini memberi gambaran tentang banyaknya peringatan yang perlu diperiksa jika threshold dipakai untuk menentukan prioritas. Periode testing tersebut sudah pernah digunakan pada versi proyek sebelumnya sehingga pengujiannya bersifat retrospektif.

![Confusion matrix testing split waktu untuk Random Forest dan XGBoost](images/confusion_matrix_testing.png)

### Split acak dibanding split waktu

Kedua model dilatih ulang pada training split acak dengan hyperparameter dan metode balancing terpilih. Bobot kelas dihitung ulang dari training acak dan threshold kedua model diambil dari validation acak.

| Model | AP waktu | AP acak | F1 waktu | F1 acak |
|---|---:|---:|---:|---:|
| Random Forest | 0,0467 | 0,1453 | 0,0731 | 0,2194 |
| XGBoost | 0,0771 | 0,1588 | 0,1382 | 0,2359 |
| Dummy most_frequent | 0,0349 | 0,0677 | 0,0000 | 0,0000 |
| Dummy stratified | 0,0355 | 0,0680 | 0,0524 | 0,0722 |

Testing acak memiliki proporsi terlambat lebih tinggi (6,7741%) dan mencampur pesanan dari periode yang sama dengan training. Split waktu menguji model pada periode berikutnya, ketika proporsi dan pola keterlambatan bisa berubah. Kedua perbedaan ini perlu diperhitungkan saat membandingkan skor. Tabel testing lengkap dan confusion matrix tersedia di [models/metrik.json](models/metrik.json).

## 11. Analisis hasil

Notebook membagi AP XGBoost dengan proporsi terlambat pada tiap subset untuk melihat lift terhadap tebakan acak. Baseline AP ikut berubah ketika kelas positif lebih jarang.

| Subset | Baseline AP | AP XGBoost | Lift AP |
|---|---:|---:|---:|
| Validation waktu | 0,0993 | 0,2167 | 2,1824 |
| Testing waktu | 0,0349 | 0,0771 | 2,2068 |
| Testing acak | 0,0677 | 0,1588 | 2,3445 |

Lift testing waktu dan acak lebih berdekatan daripada AP mentahnya. ROC-AUC XGBoost juga lebih tinggi pada testing waktu, meski AP dan precision lebih rendah. Dengan proporsi terlambat yang berubah dari training ke validation lalu testing, membandingkan AP bersama baseline membantu membaca seberapa baik model mengurutkan pesanan di setiap periode.

Untuk melihat apa yang terjadi di dalam periode testing waktu, notebook memakai kembali skor yang sudah dihitung dan mengelompokkannya menurut bulan pembelian. Recall berubah dari 0,0000 pada bagian akhir Mei, ketika ada dua pesanan terlambat, menjadi 0,5827 pada Agustus. Hasil per bulan ini menunjukkan bahwa kemampuan mendeteksi keterlambatan pada threshold yang sama ikut berubah sepanjang periode pengujian.

### Apa yang bisa dan tidak bisa dilihat model

Precision yang rendah dan recall yang berubah per bulan berkaitan dengan batas informasi saat checkout. Sebagian penyebab keterlambatan sudah terlihat ketika pesanan dibuat, sedangkan sebagian lagi baru terjadi di perjalanan.

| Terlihat saat checkout (dipakai model) | Terjadi setelah checkout (tidak terlihat model) |
|---|---|
| Jarak penjual terjauh | Cuaca buruk, banjir, jalan tertutup |
| Estimasi hari yang dijanjikan | Kendaraan rusak atau kurir terlambat |
| Negara bagian pembeli | Penjual lambat mengemas |
| Ongkir total | Lonjakan pesanan musiman |

Permutation importance di [eksperimen feature selection](notebooks/eksperimen/pendukung/Eksperimen_Feature_Selection.ipynb) menunjukkan urutan pengaruh fitur di kolom kiri. AP XGBoost di validation turun 0,0368 saat jarak diacak, 0,0286 untuk estimasi hari, 0,0252 untuk negara bagian pembeli, dan 0,0174 untuk ongkir total. Kejadian di kolom kanan tidak tercatat di data checkout. Lonjakan musiman juga tidak terbaca. Keterlambatan mencapai 12,40% pada November 2017 dan 18,96% pada Maret 2018, lalu hanya 1,16% pada Juni 2018. Fitur bulan sudah diuji, tetapi dibuang karena pola bulan dari periode lama tidak membantu memprediksi periode berikutnya. Jadi model memberi tingkat risiko berdasarkan kondisi pesanan, mirip perusahaan asuransi yang tahu profil mana yang lebih berisiko tanpa tahu siapa yang akan mengalami kecelakaan. Skor tinggi berarti pesanan perlu dipantau lebih awal, bukan pasti terlambat.

## 12. Kesimpulan

XGBoost dipilih karena AP validation-nya paling tinggi. Pada testing waktu, model masih memberi lift di atas tebakan acak dan dapat membantu mengurutkan pesanan untuk diperiksa. Precision 0,0796 dan banyaknya peringatan palsu membatasi penggunaan untuk keputusan otomatis. Skor mentahnya perlu dikalibrasi sebelum dapat ditafsirkan sebagai peluang.

Perubahan distribusi antarperiode dan cakupan data historis Brasil pada 2016–2018 membatasi hasil ini pada demonstrasi akademis. Training model aplikasi hanya memakai periode training split waktu. Validation berperan dalam pemilihan konfigurasi dan threshold, sedangkan testing dipakai untuk mengukur hasilnya.

## Menyimpan Model

Notebook menyimpan pipeline yang dipakai pada testing waktu, nama model, daftar fitur, dan threshold 0,6239 ke [models/model_final.pkl](models/model_final.pkl). Skrip [train.py](train.py) dapat membuat ulang artefak tersebut bersama [metrik.json](models/metrik.json), [referensi.json](models/referensi.json), dan [koordinat_kode_pos.csv](models/koordinat_kode_pos.csv).

Di aplikasi [Streamlit](app.py), artefak model menyediakan pipeline dan threshold untuk memberi skor pada input checkout dan menampilkan prediksi berpotensi terlambat jika skornya mencapai threshold. `metrik.json` menyediakan hasil evaluasi untuk ditampilkan. `referensi.json` menyediakan pilihan wilayah, nilai default, dan koordinat cadangan negara bagian, sedangkan berkas koordinat dipakai untuk pencarian berdasarkan prefix kode pos.
