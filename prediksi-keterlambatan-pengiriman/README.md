# Prediksi Risiko Keterlambatan Pengiriman Pesanan E-Commerce

Proyek akhir mata kuliah Kecerdasan Buatan ini menguji apakah risiko keterlambatan bisa dinilai saat checkout dan membandingkan Random Forest dengan XGBoost. Analisis memakai 96.470 pesanan terkirim dengan tanggal lengkap dari [Brazilian E-Commerce Public Dataset by Olist, versi 2](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce/versions/2), yang mencatat transaksi di Brasil pada 2016–2018. XGBoost terpilih dan dapat membantu mengurutkan pesanan untuk diperiksa, dengan jumlah peringatan palsu yang masih tinggi.

Jika istilah di proyek ini masih asing, lihat [Glosarium](GLOSARIUM.md).

## Kesimpulan akhir

1. XGBoost dengan `max_depth=3`, class weighting, dan 10 fitur logistik terpilih untuk aplikasi. AP validation split waktu mencapai 0,2167, dibanding 0,2076 untuk Random Forest. Threshold 0,6239 dipilih dari F1 tertinggi XGBoost pada validation.
2. Pada testing split waktu, AP XGBoost mencapai 0,0771 atau 2,21 kali baseline 0,0349. Model mendeteksi 351 dari 674 pesanan terlambat, dengan precision 0,0796 dan 4.056 peringatan palsu. Hasil ini mendukung pemakaian untuk menentukan prioritas pemeriksaan. Ketepatannya masih terbatas untuk keputusan otomatis.
3. AP testing XGBoost pada split acak mencapai 0,1588. Split acak mencampur pembelian dari periode yang sama dan memiliki proporsi terlambat lebih tinggi. Eksperimen fitur juga menunjukkan bahwa penanda periode seperti bulan dan volume pesanan 7 hari membantu pada split acak, sementara manfaatnya hilang saat model diuji pada periode berikutnya. Evaluasi utama memakai split waktu agar mencerminkan kondisi tersebut.
4. Skenario G dengan 10 fitur logistik yang tersedia saat checkout memberi rata-rata AP validation waktu 0,1990. PCA dan fitur turunan diuji, tetapi tidak ada alternatif yang memenuhi syarat kenaikan AP waktu pada kedua model dengan rata-rata minimal 0,005.
5. Proporsi terlambat berubah dari 5,0614% pada training menjadi 9,9305% pada validation, lalu turun ke 3,4933% pada testing. Pergeseran ini ikut menurunkan baseline AP serta membantu menjelaskan turunnya AP dan precision pada testing.
6. XGBoost mengungguli Random Forest pada empat jendela validasi bergulir, dengan rata-rata AP 0,2053 dibanding 0,1894. Logistic Regression dengan `alpha=1` dan pembobotan pesanan dengan half-life 3 bulan menjadi kandidat untuk pengembangan berikutnya.
7. Skor mentah XGBoost perlu dikalibrasi untuk bisa ditafsirkan sebagai peluang. Pada pasangan jendela evaluasi, rata-rata skor mentah mencapai 0,4381, sedangkan proporsi terlambatnya 0,1104.

### Apa yang bisa dan tidak bisa dilihat model

Banyak penyebab keterlambatan baru terjadi setelah pesanan dibuat, misalnya cuaca buruk, kendaraan rusak, kurir terlambat, atau penjual yang lambat mengemas. Data saat checkout tidak memuat kejadian itu, sehingga model tidak memprediksinya. Model membaca kondisi yang sudah terlihat saat checkout. Pada [permutation importance](notebooks/eksperimen/pendukung/Eksperimen_Feature_Selection.ipynb), AP XGBoost di validation paling banyak turun saat jarak penjual terjauh diacak (0,0368), lalu estimasi hari (0,0286), negara bagian pembeli (0,0252), dan ongkir total (0,0174). Angka ini menunjukkan hubungan statistik dan tidak membuktikan sebab-akibat. Lonjakan musiman juga tidak terbaca, misalnya keterlambatan 12,40% pada November 2017 dan 18,96% pada Maret 2018. Karena itu skor model sebaiknya dibaca sebagai tingkat risiko untuk memprioritaskan pemantauan. Skor tinggi tidak berarti pesanan pasti terlambat, dan precision 0,0796 pada testing menunjukkan sebagian besar peringatan tetap tiba tepat waktu.

## Ringkasan hasil

Model dan threshold dipilih pada validation split waktu. Untuk pembanding split acak, kedua model dilatih ulang dengan hyperparameter yang sama dan threshold dari validation acak. Proporsi terlambat di testing acak adalah 6,7741%.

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

## Bagaimana kesimpulan ini diperoleh

1. [Feature Engineering](notebooks/Feature_Engineering.ipynb) menggabungkan tabel Olist menjadi dataset per pesanan. Label diberikan jika tanggal sampai melewati tanggal estimasi, dengan jam diabaikan. Dari pesanan yang dianalisis, 6.534 terlambat (6,7731%). Alur lengkapnya ada di [cerita dataset](CERITA_DATASET.md).
2. [Eksperimen pendukung](notebooks/eksperimen/pendukung/) memilih Random Undersampling untuk Random Forest dan class weighting untuk XGBoost berdasarkan AP validation split waktu. Feature selection memilih skenario G, lalu feature extraction membandingkannya dengan PCA dan fitur turunan. Ringkasannya ada di [kartu eksperimen](KARTU_EKSPERIMEN.md) dan tabel lengkapnya di [lampiran](#lampiran-hasil-eksperimen).
3. [Notebook utama](notebooks/Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb) membagi data menurut waktu dan menjalankan imputasi median serta one-hot encoding dengan `min_frequency=100` di dalam pipeline yang di-fit pada training. Validation menentukan hyperparameter, model, dan threshold sebelum evaluasi testing. Urutan dan hasil tiap tahap ada di [cerita notebook utama](CERITA_NOTEBOOK_UTAMA.md).
4. [Eksperimen lanjutan](notebooks/eksperimen/lanjutan/) menguji ketahanan pilihan pada jendela waktu lain, serta membandingkan pembobotan pesanan terbaru, kalibrasi dan threshold, target alternatif, serta model dan grid tuning lain. Hasil dan kandidat pengembangan ada di [lampiran](#lampiran-hasil-eksperimen).

![Keterlambatan per bulan pembelian](images/keterlambatan_per_bulan.png)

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

## Keterbatasan dan saran lanjutan

- Periode testing waktu 26 Mei–29 Agustus 2018 pernah dipakai pada versi proyek sebelumnya, sehingga evaluasi bersifat retrospektif dan independensinya sebagai holdout baru terbatas. Model aplikasi dilatih pada periode training. Validation dipakai untuk memilih konfigurasi dan threshold, sedangkan testing dipakai untuk evaluasi.
- Label hanya tersedia untuk pesanan `delivered` dengan tanggal lengkap. Cakupan data historis Brasil pada 2016–2018 dan perubahan distribusi antarperiode membatasi model pada demonstrasi akademis, di luar operasional marketplace Indonesia saat ini.
- Platt scaling menurunkan rata-rata Brier score dari 0,2117 menjadi 0,0971. Taksiran peluang masih meleset saat proporsi terlambat berubah dari periode kalibrasi. Ketika label pesanan terbaru belum lengkap, data kalibrasi juga bisa memuat terlalu banyak pesanan tepat waktu.
- Kandidat lanjutan ialah menguji Logistic Regression dengan `alpha=1` dan pembobotan pesanan dengan half-life 3 bulan pada periode yang lebih baru. Hasil kedua kandidat dan alternatif lainnya ada di [lampiran](#lampiran-hasil-eksperimen).

## Struktur proyek

Semua notebook ada di folder [notebooks/](notebooks/). Notebook eksperimen dikelompokkan dalam dua subfolder. [eksperimen/pendukung/](notebooks/eksperimen/pendukung/) berisi eksperimen yang menentukan konfigurasi notebook utama. [eksperimen/lanjutan/](notebooks/eksperimen/lanjutan/) berisi uji ketahanan dan alternatif yang tidak mengubah model final. Data, model, dan aplikasi tetap di folder proyek.

| File | Isi |
|---|---|
| [Feature Engineering](notebooks/Feature_Engineering.ipynb) | Membuat label dan fitur dari data mentah Olist serta memeriksa ketersediaan fitur saat checkout |
| [data/dataset_fitur.csv.gz](data/dataset_fitur.csv.gz) | Dataset yang dipakai bersama oleh notebook pemodelan |
| [Notebook utama](notebooks/Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb) | Training, tuning, evaluasi, dan penyimpanan pipeline |
| [CERITA_DATASET.md](CERITA_DATASET.md) | Alur dari tabel Olist hingga dataset dan pembagian data |
| [CERITA_NOTEBOOK_UTAMA.md](CERITA_NOTEBOOK_UTAMA.md) | Alur training, tuning, evaluasi, dan penyimpanan model |
| [NASKAH_PRESENTASI.md](NASKAH_PRESENTASI.md) | Naskah lisan untuk setiap slide presentasi, sekitar 20 menit |
| [Kartu ringkas eksperimen](KARTU_EKSPERIMEN.md) | Ringkasan satu kartu per eksperimen untuk belajar dan persiapan presentasi |
| [GLOSARIUM.md](GLOSARIUM.md) | Penjelasan istilah yang dipakai di dokumentasi, presentasi, dan aplikasi |
| [Eksperimen Class Balancing](notebooks/eksperimen/pendukung/Eksperimen_Class_Balancing.ipynb) | Perbandingan metode balancing pada validation split waktu |
| [Eksperimen Feature Selection](notebooks/eksperimen/pendukung/Eksperimen_Feature_Selection.ipynb) | Permutation importance dan ablation study pada validation |
| [Eksperimen Feature Extraction](notebooks/eksperimen/pendukung/Eksperimen_Feature_Extraction.ipynb) | PCA dan fitur turunan (rute dan fisik) dibandingkan dengan 10 fitur logistik |
| [Eksperimen Validasi Bergulir](notebooks/eksperimen/lanjutan/Eksperimen_Validasi_Bergulir.ipynb) | Evaluasi pilihan model dan konfigurasi pada beberapa jendela waktu |
| [Eksperimen Bobot Terbaru](notebooks/eksperimen/lanjutan/Eksperimen_Bobot_Terbaru.ipynb) | Perbandingan bobot berdasarkan umur pesanan dan jendela training |
| [Eksperimen Kalibrasi Threshold](notebooks/eksperimen/lanjutan/Eksperimen_Kalibrasi_Threshold.ipynb) | Kalibrasi skor XGBoost dan perbandingan strategi threshold |
| [Eksperimen Target Alternatif](notebooks/eksperimen/lanjutan/Eksperimen_Target_Alternatif.ipynb) | Evaluasi label keterlambatan parah dan regresi selisih hari |
| [Eksperimen Model Lain](notebooks/eksperimen/lanjutan/Eksperimen_Model_Lain.ipynb) | Perbandingan model tambahan dan perluasan grid tuning |
| [fitur.py](fitur.py) | Modul pendukung untuk `train.py` dan `app.py` (Streamlit) |
| [buat_peta.py](buat_peta.py) | Membuat peta sebaran lokasi, keterlambatan per negara bagian, dan contoh rute ke `images/` |
| [train.py](train.py) | Training ulang dengan konfigurasi hasil tuning |
| [app.py](app.py) | Demo prediksi Streamlit |
| [models/](models/) | Model final, metrik, referensi input, dan koordinat prefix kode pos |
| [requirements.txt](requirements.txt) | Dependensi yang dipakai aplikasi, skrip training, dan notebook |
| [images/](images/) | Grafik dari output notebook dan `buat_peta.py`, screenshot Google Maps, serta screenshot aplikasi, untuk dokumentasi |
| [Presentasi](Presentasi_Prediksi_Keterlambatan_Pengiriman.pptx) | Slide presentasi alur, hasil, dan eksperimen proyek |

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

**Peta.** Skrip membaca koordinat di `models/`, dataset fitur, dan data pelanggan serta penjual Olist versi 2 dari KaggleHub, lalu menyimpan tiga peta ke `images/`.

```bash
python buat_peta.py
```

**Aplikasi.** Artefak training sudah tersedia. Setelah menjalankan perintah berikut, buka `http://localhost:8501`.

```bash
streamlit run app.py
```

Masukkan prefix kode pos Brasil atau isi jarak garis lurus secara manual. Jika pesanan memiliki beberapa penjual, masukkan lokasi penjual barang termahal sebagai penjual utama dan isi lokasi penjual lain di pengaturan lanjutan agar aplikasi memakai jarak terjauh.

Saat jarak dihitung dari prefix, aplikasi menampilkan peta lokasi penjual dan pembeli dengan garis tebal ke penjual terjauh. Garis itu adalah jarak garis lurus (Haversine) yang dipakai model, sehingga jarak jalan biasanya lebih panjang.

| Contoh aplikasi | Prefix penjual → pembeli | Jarak | Skor risiko | Prediksi |
|---|---|---:|---:|---|
| SP → SP | `01310` → `04029` | 4,60 km | 40,8% | Tepat waktu |
| SP → MA | `01310` → `65010` | 2.352,51 km | 84,0% | Berpotensi terlambat |

| Contoh SP → MA | Pesanan dua penjual (SP dan RS) ke MA |
|---|---|
| ![Peta rute dan hasil prediksi contoh SP → MA](images/app_peta_sp_ma.png) | ![Peta rute pesanan dua penjual, garis tebal ke penjual RS yang terjauh](images/app_peta_multi_penjual.png) |

## Lampiran: hasil eksperimen

### Eksperimen pendukung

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
