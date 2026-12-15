# Prediksi Risiko Keterlambatan Pengiriman Pesanan E-Commerce

Proyek akhir mata kuliah Kecerdasan Buatan ini membandingkan Random Forest dan XGBoost untuk menilai risiko keterlambatan saat checkout. Model memakai data [Brazilian E-Commerce Public Dataset by Olist, versi 2](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce/versions/2) dari Brasil pada 2016–2018. Dataset analisis berisi 96.470 pesanan terkirim dengan tanggal yang lengkap. Kelas positif adalah pesanan yang tiba setelah tanggal estimasi. Ada 6.534 pesanan terlambat (6,7731%). Jam pengiriman diabaikan saat membuat label.

## Struktur proyek

Semua notebook ada di folder [notebooks/](notebooks/). Notebook eksperimen dikelompokkan dalam dua subfolder. [eksperimen/pendukung/](notebooks/eksperimen/pendukung/) berisi eksperimen yang menentukan konfigurasi notebook utama. [eksperimen/lanjutan/](notebooks/eksperimen/lanjutan/) berisi uji ketahanan dan alternatif yang tidak mengubah model final. Data, model, dan aplikasi tetap di folder proyek.

| File | Isi |
|---|---|
| [Feature Engineering](notebooks/Feature_Engineering.ipynb) | Membuat label dan fitur dari data mentah Olist serta memeriksa ketersediaan fitur saat checkout |
| [data/dataset_fitur.csv.gz](data/dataset_fitur.csv.gz) | Dataset yang dipakai bersama oleh notebook pemodelan |
| [Notebook utama](notebooks/Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb) | Training, tuning, evaluasi, dan penyimpanan pipeline |
| [Kartu ringkas eksperimen](KARTU_EKSPERIMEN.md) | Ringkasan satu kartu per eksperimen untuk belajar dan persiapan presentasi |
| [Eksperimen Class Balancing](notebooks/eksperimen/pendukung/Eksperimen_Class_Balancing.ipynb) | Perbandingan metode balancing pada validation split waktu |
| [Eksperimen Feature Selection](notebooks/eksperimen/pendukung/Eksperimen_Feature_Selection.ipynb) | Permutation importance dan ablation study pada validation |
| [Eksperimen Feature Extraction](notebooks/eksperimen/pendukung/Eksperimen_Feature_Extraction.ipynb) | PCA dan fitur turunan (rute dan fisik) dibandingkan dengan 10 fitur logistik |
| [Eksperimen Validasi Bergulir](notebooks/eksperimen/lanjutan/Eksperimen_Validasi_Bergulir.ipynb) | Evaluasi pilihan model dan konfigurasi pada beberapa jendela waktu |
| [Eksperimen Bobot Terbaru](notebooks/eksperimen/lanjutan/Eksperimen_Bobot_Terbaru.ipynb) | Perbandingan bobot berdasarkan umur pesanan dan jendela training |
| [Eksperimen Kalibrasi Threshold](notebooks/eksperimen/lanjutan/Eksperimen_Kalibrasi_Threshold.ipynb) | Kalibrasi skor XGBoost dan perbandingan strategi threshold |
| [Eksperimen Target Alternatif](notebooks/eksperimen/lanjutan/Eksperimen_Target_Alternatif.ipynb) | Evaluasi label keterlambatan parah dan regresi selisih hari |
| [Eksperimen Model Lain](notebooks/eksperimen/lanjutan/Eksperimen_Model_Lain.ipynb) | Perbandingan model tambahan dan perluasan grid tuning |
| [fitur.py](fitur.py) | Modul pendukung untuk `train.py` dan `app.py` (Streamlit) |
| [train.py](train.py) | Training ulang dengan konfigurasi hasil tuning |
| [app.py](app.py) | Demo prediksi Streamlit |
| [models/](models/) | Model final, metrik, referensi input, dan koordinat prefix kode pos |
| [requirements.txt](requirements.txt) | Dependensi yang dipakai aplikasi, skrip training, dan notebook |
| [images/](images/) | Grafik dari output notebook untuk README |
| [Presentasi](Presentasi_Prediksi_Keterlambatan_Pengiriman.pptx) | Slide presentasi alur, hasil, dan eksperimen proyek |

## Data dan preprocessing

- Cari median koordinat dari geolokasi dalam batas Brasil untuk setiap prefix kode pos. Pakai median negara bagian sebagai cadangan. Jarak dihitung dengan Haversine.
- Ringkas barang menjadi satu baris per pesanan. Delapan fitur numerik mencakup jarak penjual terjauh, indikator jika ada penjual di negara bagian lain, jumlah barang, jumlah penjual, berat total, volume total, ongkir total, dan estimasi hari. Dua fitur kategori adalah negara bagian pembeli dan negara bagian penjual barang termahal.
- Pertahankan berat atau volume sebagai nilai kosong jika seluruh nilai barangnya kosong. Pipeline memakai imputasi median dan one-hot encoding dengan `min_frequency=100`. Keduanya di-fit pada data training yang dipakai model.
- Pisahkan data berdasarkan waktu dengan rasio awal 60/20/20. Dari training, keluarkan 3.688 pesanan yang belum sampai saat validation dimulai. Split acak berstratifikasi 60/20/20 menjadi pembanding.

| Subset split waktu | Periode pembelian | Pesanan | Terlambat |
|---|---|---:|---:|
| Training | 2016-09-15 – 2018-03-01 | 54.194 | 5,0614% |
| Validation | 2018-03-03 – 2018-05-26 | 19.294 | 9,9305% |
| Testing | 2018-05-26 – 2018-08-29 | 19.294 | 3,4933% |

<p>
  <img src="images/distribusi_kelas.png" alt="Distribusi kelas" width="40%">
  <img src="images/keterlambatan_jarak.png" alt="Keterlambatan menurut kelompok jarak" width="40%">
</p>

![Keterlambatan per bulan](images/keterlambatan_per_bulan.png)

## Eksperimen pendukung

**Class balancing.** Balancing diterapkan pada data training. Pada split waktu, undersampling menghasilkan 2.743 pesanan per kelas, sementara oversampling menghasilkan 51.451 pesanan per kelas. Tabel menampilkan AP dan F1 maksimum pada validation split waktu.

| Metode | AP RF | F1 maks. RF | AP XGB | F1 maks. XGB |
|---|---:|---:|---:|---:|
| Tanpa balancing | 0,1502 | 0,2384 | 0,1606 | 0,2516 |
| Class Weighting | 0,1576 | 0,2397 | **0,1783** | 0,2565 |
| Random Undersampling 1:1 | **0,1762** | 0,2500 | 0,1609 | 0,2411 |
| Random Oversampling 1:1 | 0,1567 | 0,2361 | 0,1768 | 0,2599 |

Random Forest memakai Random Undersampling dan XGBoost memakai Class Weighting karena metode tersebut memberi AP validation tertinggi untuk masing-masing model.

![AP dan F1-score metode balancing pada validation](images/class_balancing.png)

**Feature selection.** Permutation importance pada validation menunjukkan kontribusi prediktif jarak, negara bagian pembeli, estimasi durasi, dan ongkir pada kedua model. Tabel merangkum Average Precision pada validation.

| Skenario | Fitur | AP waktu RF | AP waktu XGB | AP acak RF | AP acak XGB |
|---|---:|---:|---:|---:|---:|
| A. Seluruh fitur | 23 | 0,1762 | 0,1783 | 0,2713 | 0,3020 |
| D. Tanpa bulan | 22 | 0,1965 | 0,1917 | 0,2333 | 0,2587 |
| **G. Hanya fitur logistik** | **10** | 0,1944 | 0,2036 | 0,1514 | 0,1677 |
| H. Tanpa batas kirim | 22 | 0,1696 | 0,1569 | 0,2700 | 0,2931 |
| I. Kandidat aturan | 21 | 0,1967 | 0,1833 | 0,2278 | 0,2504 |

Skenario G dipilih karena rata-rata AP waktu 0,1990 dibanding 0,1900 pada kandidat aturan. Sepuluh fitur logistik tersedia saat checkout, tanpa riwayat penjual atau agregasi waktu. Harga barang hanya digunakan untuk menentukan penjual utama. Ketersediaan batas kirim pada saat checkout diragukan.

![Permutation importance pada validation](images/permutation_importance.png)

![AP skenario fitur pada split waktu](images/feature_selection.png)

**Feature extraction.** Dua pendekatan diuji terhadap skenario G. PCA dipasang setelah encoding dan standardisasi dengan 95% varians, sebagai pengganti atau tambahan fitur asli. Fitur turunan terdiri atas fitur rute (rata-rata durasi kirim, selisih estimasi terhadap durasi rute, dan rasio terlambat per pasangan negara bagian dari pesanan yang sudah sampai sebelum checkout) serta fitur fisik (kepadatan barang, ongkir per kg, dan ongkir per km).

| Skenario | Fitur | AP waktu RF | AP waktu XGB | AP acak RF | AP acak XGB |
|---|---:|---:|---:|---:|---:|
| **G. Fitur logistik** | **10** | 0,1944 | 0,2036 | 0,1514 | 0,1677 |
| P1. PCA pengganti | 10 | 0,1776 | 0,1975 | 0,1402 | 0,1614 |
| P2. G + komponen PCA | 10 | 0,1796 | 0,1962 | 0,1461 | 0,1690 |
| T1. G + fitur rute | 13 | 0,1715 | 0,1490 | 0,2548 | 0,2696 |
| T2. G + fitur fisik | 13 | 0,1947 | 0,2004 | 0,1425 | 0,1669 |
| T3. G + fitur rute dan fisik | 16 | 0,1764 | 0,1489 | 0,2335 | 0,2623 |
| C. T3 + komponen PCA | 16 | 0,1826 | 0,1485 | 0,2216 | 0,2642 |

Skenario G dipertahankan karena tidak ada alternatif yang menaikkan AP waktu kedua model dengan rata-rata kenaikan minimal 0,005. PCA membutuhkan 36 dari 44 kolom hasil preprocessing untuk 95% varians dan menurunkan AP waktu. Fitur rute menaikkan AP acak tetapi menurunkan AP waktu, karena rata-rata kumulatif rute ikut menandai periode pesanan, seperti fitur bulan.

![AP skenario feature extraction pada split waktu](images/feature_extraction.png)

### Eksperimen lanjutan

Validasi bergulir memakai empat jendela evaluasi (J1–J4) pada rentang 40–80% data yang diurutkan menurut waktu checkout. Periode training diperluas pada setiap jendela (*expanding window*) dan hanya mencakup pesanan yang sudah tiba sebelum jendela dimulai. Data testing disisihkan untuk evaluasi akhir.

- **Validasi bergulir.** Pilihan model, hyperparameter, balancing, subset fitur, dan threshold diuji ulang. XGBoost mengungguli Random Forest di keempat jendela (rata-rata AP 0,2053 vs 0,1894), sehingga XGBoost dengan `max_depth=3`, class weighting, dan fitur logistik G dipertahankan.
- **Bobot pesanan terbaru.** Peluruhan bobot dan pembatasan periode training dibandingkan. Half-life 3 bulan menaikkan rata-rata AP J1–J4 sebesar 0,0081 pada masing-masing model dan menjadi kandidat untuk training ulang.
- **Kalibrasi skor dan strategi threshold.** Platt scaling, isotonic regression, dan beberapa strategi threshold diuji. Threshold F1 maksimum pada skor mentah dipertahankan karena memberi rata-rata F1 tertinggi (0,2800).
- **Target alternatif.** Uji label keterlambatan parah dan regresi selisih hari mendukung target Terlambat dan XGBoost klasifikasi. Pelatihan dengan label lebih dari 3 hari menaikkan AP XGBoost untuk target awal sebesar 0,0040 pada validation standar dan 0,0004 pada rata-rata J1–J4, di bawah ambang pemilihan.
- **Model lain dan tuning lebih luas.** Logistic Regression, LightGBM, CatBoost, serta grid Random Forest dan XGBoost yang lebih luas diuji. Logistic Regression dengan `alpha=1` mencapai AP validation standar 0,2243 dan menjadi kandidat pengganti.

![AP Random Forest dan XGBoost per jendela bergulir](images/validasi_bergulir.png)

![Diagram reliabilitas kalibrasi skor XGBoost pada J3 ke J4](images/kalibrasi_reliabilitas.png)

#### Kandidat perubahan yang belum diterapkan

| Kandidat | Hasil utama |
|---|---|
| Logistic Regression dengan `alpha=1` | AP validation standar 0,2243 vs 0,2167 untuk XGBoost final. Rata-rata AP J1–J4 0,2065 vs 0,2053. |
| Bobot dengan half-life 3 bulan | Rata-rata AP J1–J4 naik 0,0081 pada masing-masing model. |
| Random Forest tanpa balancing | AP lebih tinggi daripada undersampling di keempat jendela (rata-rata 0,1991 vs 0,1894). Model final tetap XGBoost. |
| Kandidat aturan | Unggul atas fitur logistik G di J2–J4, dengan lift AP mendekati 1 di J1 (1,0919 pada Random Forest dan 0,9900 pada XGBoost). |

Model final tetap XGBoost dan aplikasi masih memakai model serta threshold yang sama.

## Model akhir dan evaluasi

Random Forest menggabungkan 200 pohon dan memilih `min_samples_leaf=20`. XGBoost membangun 300 pohon bertahap dengan `max_depth=3`, `learning_rate=0.05`, `subsample=0.8`, dan `colsample_bytree=0.8`. Kedua model memakai `random_state=42`. Pada split waktu, `scale_pos_weight` XGBoost adalah 18,7572, sesuai rasio kelas di training.

Hyperparameter dipilih berdasarkan AP validation split waktu. Threshold masing-masing dipilih pada F1 maksimum di validation. Model dengan AP tertinggi dipakai untuk aplikasi, dengan F1 sebagai penentu bila selisih AP kurang dari 0,005. **XGBoost** dipilih karena AP validation unggul 0,0091. Pipeline di aplikasi dilatih pada training split waktu dan memakai threshold **0,6239**.

<p>
  <img src="images/tuning_min_samples_leaf_rf.png" alt="Tuning min_samples_leaf Random Forest" width="49%">
  <img src="images/tuning_max_depth_xgb.png" alt="Tuning max_depth XGBoost" width="49%">
</p>

| Validation split waktu | Threshold | AP | ROC-AUC | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest | 0,5986 | 0,2076 | 0,6807 | 0,2455 | 0,3862 | 0,3002 |
| XGBoost | 0,6239 | 0,2167 | 0,7024 | 0,2372 | 0,3977 | 0,2972 |
| Dummy most_frequent | 0,5000 | 0,0993 | 0,5000 | 0,0000 | 0,0000 | 0,0000 |
| Dummy stratified | 0,5000 | 0,0990 | 0,4980 | 0,0921 | 0,0465 | 0,0618 |

Untuk split acak, kedua model dilatih ulang dengan hyperparameter yang sama dan threshold dari validation acak. Proporsi terlambat di testing acak adalah 6,7741%.

| Testing | Model | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---|---:|---:|---:|---:|---:|---:|
| Waktu | Random Forest | 0,8290 | 0,0451 | 0,1929 | 0,0731 | 0,6227 | 0,0467 |
| Waktu | XGBoost | 0,7730 | 0,0796 | 0,5208 | 0,1382 | 0,7287 | 0,0771 |
| Waktu | Dummy most_frequent | 0,9651 | 0,0000 | 0,0000 | 0,0000 | 0,5000 | 0,0349 |
| Waktu | Dummy stratified | 0,9195 | 0,0445 | 0,0638 | 0,0524 | 0,5071 | 0,0355 |
| Acak | Random Forest | 0,8329 | 0,1605 | 0,3466 | 0,2194 | 0,7019 | 0,1453 |
| Acak | XGBoost | 0,8459 | 0,1776 | 0,3512 | 0,2359 | 0,7098 | 0,1588 |
| Acak | Dummy most_frequent | 0,9323 | 0,0000 | 0,0000 | 0,0000 | 0,5000 | 0,0677 |
| Acak | Dummy stratified | 0,8734 | 0,0716 | 0,0727 | 0,0722 | 0,5021 | 0,0680 |

Metrik lengkap, periode, dan confusion matrix tersedia di [models/metrik.json](models/metrik.json).

![Confusion matrix testing split waktu](images/confusion_matrix_testing.png)

## Perbandingan dengan versi sebelumnya

Versi sebelumnya memakai 23 fitur, split acak 80:20, dan threshold dari split acak yang juga dipakai untuk split waktu. Angka lama diambil dari `models/metrik.json` versi sebelumnya (lihat git history).

| XGBoost pada testing | Versi lama | Versi revisi |
|---|---:|---:|
| Split waktu: AP | 0,0513 | 0,0771 |
| Split waktu: ROC-AUC | 0,6267 | 0,7287 |
| Split waktu: F1-score | 0,0920 | 0,1382 |
| Split acak: AP | 0,3082 | 0,1588 |
| Split acak: F1-score | 0,3499 | 0,2359 |

Skor split acak turun karena fitur penanda periode (`bulan`, `volume_pesanan_7_hari`) dan `batas_kirim_hari` dibuang. Fitur-fitur itu membantu ketika training dan testing berasal dari periode yang sama, tetapi tidak membantu memprediksi periode berikutnya. Skor split waktu, yang lebih mewakili penggunaan nyata, naik. Perbandingan ini tidak sepenuhnya setara karena protokol split dan testing set acaknya berbeda.

## Keterbatasan

- Periode testing waktu 26 Mei–29 Agustus 2018 pernah digunakan pada versi proyek sebelumnya. Evaluasi ini bersifat retrospektif dan independensinya sebagai holdout baru terbatas.
- Model final mendeteksi 351 dari 674 pesanan terlambat pada testing waktu dan menghasilkan 4.056 peringatan palsu. AP 0,0771 setara dengan 2,21 kali baseline 0,0349, dengan precision 0,0796. Split acak memiliki proporsi terlambat lebih tinggi dan mencampurkan pembelian dari periode yang sama. Model mengalami perubahan distribusi saat diuji pada periode berikutnya.
- Model aplikasi dilatih hanya pada periode training. Validation dipakai untuk memilih konfigurasi dan threshold, sedangkan testing dipakai untuk evaluasi.
- Label hanya tersedia untuk pesanan delivered dengan tanggal lengkap. Penafsiran skor mentah XGBoost sebagai peluang memerlukan kalibrasi. Pada pasangan jendela, rata-rata skor mentah 0,4381, sedangkan proporsi pesanan terlambat 0,1104. Platt scaling menurunkan rata-rata Brier score dari 0,2117 menjadi 0,0971, tetapi skor terkalibrasi mengikuti proporsi keterlambatan pada periode kalibrasi sehingga taksiran meleset saat proporsi itu berubah. Label pesanan terbaru yang belum lengkap membuat pesanan tepat waktu terwakili secara berlebihan dalam data kalibrasi. Cakupan data historis Brasil 2016–2018 membatasi model pada demonstrasi akademis, di luar operasional marketplace Indonesia saat ini.

## Cara menjalankan

Dari direktori `prediksi-keterlambatan-pengiriman/`, siapkan Python 3.12 dan virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Notebook.** Jalankan notebook dalam urutan berikut untuk mengulang alur dari data mentah sampai evaluasi.

1. [Feature Engineering](notebooks/Feature_Engineering.ipynb) membuat `data/dataset_fitur.csv.gz` dari Olist versi 2.
2. [Eksperimen Class Balancing](notebooks/eksperimen/pendukung/Eksperimen_Class_Balancing.ipynb) membandingkan metode balancing.
3. [Eksperimen Feature Selection](notebooks/eksperimen/pendukung/Eksperimen_Feature_Selection.ipynb) membandingkan subset fitur.
4. [Eksperimen Feature Extraction](notebooks/eksperimen/pendukung/Eksperimen_Feature_Extraction.ipynb) membandingkan PCA dan fitur turunan dengan subset terpilih.
5. [Notebook utama](notebooks/Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb) melatih dan mengevaluasi model dengan konfigurasi terpilih.
6. [Eksperimen Validasi Bergulir](notebooks/eksperimen/lanjutan/Eksperimen_Validasi_Bergulir.ipynb) menguji pilihan konfigurasi pada jendela bergulir.
7. [Eksperimen Bobot Terbaru](notebooks/eksperimen/lanjutan/Eksperimen_Bobot_Terbaru.ipynb) menguji pembobotan pesanan terbaru.
8. [Eksperimen Kalibrasi Threshold](notebooks/eksperimen/lanjutan/Eksperimen_Kalibrasi_Threshold.ipynb) menguji kalibrasi skor dan strategi threshold.
9. [Eksperimen Target Alternatif](notebooks/eksperimen/lanjutan/Eksperimen_Target_Alternatif.ipynb) membandingkan definisi target.
10. [Eksperimen Model Lain](notebooks/eksperimen/lanjutan/Eksperimen_Model_Lain.ipynb) membandingkan model dan konfigurasi tambahan. Notebook ini memerlukan LightGBM dan CatBoost dari `requirements.txt`.

Notebook pemodelan terlebih dahulu mencari `data/dataset_fitur.csv.gz` di direktori kerja dan folder di atasnya, sehingga notebook di `notebooks/` memakai folder `data/` proyek. Sebagai cadangan, notebook mengambil salinan dari branch `main` di GitHub. Di Colab, klik badge *Open In Colab*. Untuk memakai hasil yang baru dibuat di sesi Colab lain, salin berkas tersebut ke folder `data/` pada sesi yang menjalankan notebook pemodelan. Untuk Jupyter lokal, jalankan dari direktori proyek ini. Feature Engineering menyimpan dataset ke `data/` dan notebook utama menyimpan model ke `models/` di folder proyek.

```bash
python -m pip install notebook
jupyter notebook notebooks/Feature_Engineering.ipynb
```

**Training ulang.** Skrip mengunduh dataset Olist versi 2 lewat KaggleHub dan membuat ulang empat artefak dalam folder `models/`.

```bash
python train.py
```

**Aplikasi.** Artefak training sudah tersedia. Setelah menjalankan perintah berikut, buka `http://localhost:8501`.

```bash
streamlit run app.py
```

Masukkan prefix kode pos Brasil atau isi jarak garis lurus secara manual. Jika pesanan memiliki beberapa penjual, masukkan lokasi penjual barang termahal sebagai penjual utama dan isi lokasi penjual lain di pengaturan lanjutan agar aplikasi memakai jarak terjauh.

| Contoh aplikasi | Prefix penjual → pembeli | Jarak | Skor risiko | Prediksi |
|---|---|---:|---:|---|
| SP → SP | `01310` → `04029` | 4,60 km | 40,8% | Tepat waktu |
| SP → MA | `01310` → `65010` | 2.352,51 km | 84,0% | Berpotensi terlambat |
