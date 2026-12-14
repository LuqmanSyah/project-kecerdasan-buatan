# Prediksi Risiko Keterlambatan Pengiriman Pesanan E-Commerce

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LuqmanSyah/project-kecerdasan-buatan/blob/main/prediksi-keterlambatan-pengiriman/Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb)

Project mata kuliah **Kecerdasan Buatan**: perbandingan **Random Forest** dan **XGBoost** untuk memprediksi apakah sebuah pesanan e-commerce akan **tepat waktu** atau **berpotensi terlambat**. Prediksi dibuat dari karakteristik transaksi dan pengiriman, seperti jarak penjual ke pembeli, berat produk, ongkos kirim, jumlah barang, dan metode pembayaran.

Prediksi dilakukan **saat pesanan dibuat**, jadi model hanya memakai informasi yang sudah tersedia pada saat itu.

Project ini terdiri dari dua bagian:

- **Notebook** ([Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb](Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb)): seluruh eksperimen, mulai dari EDA, pembuatan label, feature engineering, training, evaluasi, tuning, analisis fitur, hingga analisis kesalahan.
- **Aplikasi demo** ([app.py](app.py)): aplikasi web Streamlit untuk mencoba model XGBoost pada pesanan baru.

## Demo Aplikasi

Isi data pesanan saat checkout (negara bagian penjual dan pembeli, kategori produk, jumlah barang, harga, ongkir, berat, volume atau dimensi, metode bayar, cicilan, tanggal dan jam beli, serta estimasi hari yang dijanjikan), lalu aplikasi menampilkan:

- **skor risiko** (probabilitas keluaran model) dan **threshold** 0,641, beserta label **berpotensi terlambat** atau **tepat waktu**,
- **23 fitur** yang dikirim ke model, sehingga perhitungan fitur turunan bisa diperiksa,
- **kinerja model** pada data testing (split acak dan split waktu) dan **keterbatasannya** di sidebar.

Beberapa fitur dihitung otomatis: jarak penjual ke pembeli (dari titik tengah negara bagian), beda negara bagian, rasio ongkir, bulan, hari, dan jam. Fitur yang sulit diketahui pengguna ada di bagian *Pengaturan lanjutan* dengan nilai awal median data training atau nilai untuk penjual baru: jumlah pesanan Olist 7 hari terakhir, riwayat pesanan dan rasio terlambat penjual, batas kirim penjual, jumlah penjual, dan jumlah metode bayar.

Dua tombol contoh mengisi form dengan dua pesanan dari langkah 24 notebook:

| Contoh | Skor risiko | Prediksi |
|---|---|---|
| SP → SP, jarak dekat (25 km, Juni) | 18,4% | tepat waktu |
| SP → MA, bulan November (2.300 km, Black Friday) | 90,5% | berpotensi terlambat |

Aplikasi hanya memakai **XGBoost**. Kinerjanya setara Random Forest (F1-score 0,350 vs 0,352), tetapi file modelnya sekitar 1,1 MB, sedangkan Random Forest sekitar 119 MB.

> Skor risiko bukan peluang terlambat yang sebenarnya. Kelas terlambat diberi bobot lebih besar saat training (`scale_pos_weight`), sehingga skornya lebih tinggi dari peluang aslinya. Gunakan skor ini untuk membandingkan pesanan. Karena fitur `bulan` dan `volume_pesanan_7_hari` sangat berpengaruh (lihat [Split berdasarkan waktu](#split-berdasarkan-waktu)), skor untuk tanggal di luar 2016–2018 hanya ilustrasi.

Langkah menjalankannya ada di bagian [Cara Menjalankan → Aplikasi demo](#aplikasi-demo).

## Dataset

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle) berisi sekitar 100.000 pesanan dari marketplace Olist di Brasil periode 2016–2018. Data tersebar di beberapa tabel yang saling terhubung:

| Tabel | Isi | Dipakai untuk |
|---|---|---|
| `orders` | waktu beli, estimasi sampai, tanggal sampai | label dan fitur waktu |
| `order_items` | barang di setiap pesanan, harga, ongkir, batas kirim | fitur barang |
| `products` | kategori, berat, dan dimensi produk | fitur produk |
| `customers`, `sellers` | kode pos dan negara bagian pembeli/penjual | fitur lokasi |
| `geolocation` | koordinat setiap prefix kode pos | jarak penjual ke pembeli |
| `order_payments` | metode bayar dan cicilan | fitur pembayaran |
| `product_category_name_translation` | nama kategori dalam bahasa Inggris | fitur kategori |

| | Jumlah |
|---|---|
| Pesanan awal | 99.441 |
| Pesanan berstatus *delivered* (bisa diberi label) | 96.470 |
| Tepat waktu (label 0) | 89.936 (93,2%) |
| Terlambat (label 1) | 6.534 (6,8%) |

<img src="images/distribusi_kelas.png" alt="Distribusi kelas" width="420">

Data dibagi menjadi 80% training (77.176) dan 20% testing (19.294) dengan stratifikasi.

### Definisi label

Pesanan dikatakan **terlambat** jika tanggal sampai ke pembeli melewati tanggal estimasi yang dijanjikan saat pembelian. Tanggal estimasi selalu tercatat pukul 00:00, sehingga yang dibandingkan adalah **tanggalnya saja**. Jika dibandingkan dengan jam, pesanan yang tiba *pada* hari estimasi ikut terhitung terlambat, dan persentase keterlambatan menjadi 8,1% (seharusnya 6,8%).

## Fitur

Data digabung menjadi satu baris per pesanan dengan 23 fitur:

| Kelompok | Fitur |
|---|---|
| Lokasi | jarak penjual–pembeli (km, rumus haversine), beda negara bagian, negara bagian pembeli dan penjual |
| Barang | jumlah barang, jumlah penjual, harga total, ongkir total, rasio ongkir, berat total, volume total, kategori produk |
| Pembayaran | metode bayar, jumlah cicilan, jumlah metode bayar |
| Waktu | estimasi hari pengiriman yang dijanjikan, batas kirim penjual, bulan, hari, jam, jumlah pesanan di Olist dalam 7 hari terakhir |
| Riwayat penjual | jumlah pesanan penjual yang sudah sampai sebelumnya dan rasio keterlambatannya |

Kolom yang baru diketahui setelah pesanan dibuat **tidak dipakai** supaya tidak terjadi kebocoran data (*data leakage*): waktu persetujuan pembayaran, tanggal diserahkan ke kurir, tanggal sampai, dan ulasan pembeli. Riwayat penjual juga hanya menghitung pesanan yang sudah sampai **sebelum** waktu pembelian.

### Hubungan fitur dengan keterlambatan

Semakin jauh jarak penjual ke pembeli, semakin tinggi persentase keterlambatan: dari sekitar 4,5% (di bawah 100 km) sampai 12% (di atas 2.000 km). Pembeli di negara bagian timur laut seperti Alagoas (AL, 21%) dan Maranhão (MA, 17%) paling sering mengalami keterlambatan.

<p>
  <img src="images/keterlambatan_jarak.png" alt="Keterlambatan berdasarkan jarak" width="40%">
  <img src="images/keterlambatan_negara_bagian.png" alt="Keterlambatan berdasarkan negara bagian pembeli" width="58%">
</p>

Korelasi setiap fitur numerik dengan label sendiri-sendiri rendah (paling tinggi sekitar 0,1), sehingga model perlu menggabungkan banyak fitur sekaligus.

<img src="images/korelasi_fitur.png" alt="Korelasi fitur numerik dengan label terlambat" width="520">

## Tahapan

1. **EDA**: struktur tabel, status pesanan, nilai kosong, distribusi kelas, dan tren keterlambatan per bulan.
2. **Pembuatan label**: membandingkan tanggal sampai dengan tanggal estimasi (per tanggal, bukan per jam).
3. **Pembersihan geolokasi**: membuang koordinat di luar Brasil, lalu mengambil median koordinat per kode pos.
4. **Feature engineering**: menggabungkan tabel menjadi 23 fitur per pesanan.
5. **Prapemrosesan**: one-hot encoding untuk fitur kategori di dalam `Pipeline`, di-fit hanya pada data training. Fitur numerik tidak di-scaling karena model berbasis pohon tidak membutuhkannya.
6. **Penanganan data tidak seimbang**: `class_weight="balanced_subsample"` (Random Forest) dan `scale_pos_weight` (XGBoost).
7. **Training dan evaluasi**: accuracy, precision, recall, F1-score, ROC-AUC, PR-AUC, dan confusion matrix.
8. **5-fold stratified cross-validation** pada data training.
9. **Hyperparameter tuning**: `min_samples_leaf` untuk Random Forest dan `max_depth` untuk XGBoost, dipilih berdasarkan PR-AUC cross-validation.
10. **Pemilihan threshold**: threshold dengan F1-score tertinggi pada prediksi *out-of-fold* data training, bukan 0,5.
11. **Permutation importance**: fitur yang paling berpengaruh pada kedua model.
12. **Eksperimen split berdasarkan waktu**: model dilatih dengan pesanan lama dan diuji pada pesanan terbaru.
13. **Analisis kesalahan prediksi**, prediksi pesanan baru, dan penyimpanan model (`.pkl`).

## Hasil Utama

Hasil di bawah diperoleh dari menjalankan notebook di Google Colab (Python 3.13). Angka bisa sedikit berbeda pada versi library lain.

Akurasi **bukan** ukuran utama: model yang selalu menebak "tepat waktu" sudah mendapat akurasi 93,2%. Evaluasi utama memakai F1-score kelas terlambat, ROC-AUC, dan PR-AUC. Nilai PR-AUC untuk tebakan acak adalah 0,068 (proporsi pesanan terlambat).

Data testing (19.294 pesanan), kelas terlambat sebagai kelas positif:

| Model | Parameter | Threshold | Accuracy | Precision | Recall | F1-score | ROC-AUC | PR-AUC |
|---|---|---|---|---|---|---|---|---|
| Random Forest | `min_samples_leaf=1` | 0,50 | 0,9333 | **0,6479** | 0,0352 | 0,0668 | 0,7856 | 0,2949 |
| Random Forest (tuning) | `min_samples_leaf=3` | 0,32 | 0,8901 | 0,2930 | 0,4407 | **0,3520** | 0,7932 | 0,3052 |
| XGBoost | `max_depth=6` | 0,50 | 0,8106 | 0,2074 | **0,6366** | 0,3128 | **0,7995** | **0,3082** |
| XGBoost (tuning) | `max_depth=6` | 0,64 | 0,8800 | 0,2764 | 0,4767 | 0,3499 | **0,7995** | **0,3082** |

Perbandingan kedua model dengan parameter awal dan threshold 0,5. Random Forest terlihat unggul pada accuracy dan precision, tetapi hanya karena hampir tidak pernah menebak "terlambat":

![Perbandingan kinerja model (threshold 0,5)](images/perbandingan_model.png)

![Confusion matrix (threshold 0,5)](images/confusion_matrix_awal.png)

Kurva ROC dan Precision-Recall tidak bergantung pada threshold. Di sini kedua model terlihat hampir berimpit:

![Kurva ROC dan Precision-Recall](images/kurva_roc_pr.png)

5-fold cross-validation pada data training (rata-rata ± std, parameter awal):

| Model | ROC-AUC | PR-AUC | F1-score (threshold 0,5) |
|---|---|---|---|
| Random Forest | 0,7833 ± 0,0116 | 0,2823 ± 0,0179 | 0,0538 ± 0,0035 |
| XGBoost | 0,8050 ± 0,0113 | 0,2969 ± 0,0209 | 0,3144 ± 0,0096 |

Hyperparameter tuning (3-fold, PR-AUC pada data training) dan pemilihan threshold (F1-score tertinggi pada prediksi *out-of-fold*):

| Model | Nilai yang dicoba | Terbaik | PR-AUC CV | Threshold | F1 out-of-fold |
|---|---|---|---|---|---|
| Random Forest | `min_samples_leaf` = 1, 3, 5, 10, 20, 50 | 3 | 0,2842 | 0,317 | 0,3502 |
| XGBoost | `max_depth` = 3, 4, 6, 8, 10 | 6 | 0,2911 | 0,641 | 0,3501 |

<p>
  <img src="images/tuning_min_samples_leaf_rf.png" alt="Tuning min_samples_leaf Random Forest" width="49%">
  <img src="images/tuning_max_depth_xgb.png" alt="Tuning max_depth XGBoost" width="49%">
</p>

Perhatikan skala sumbu y pada grafik tuning: seluruh rentang PR-AUC hanya sekitar 0,02 (Random Forest) dan 0,01 (XGBoost).

<img src="images/f1_threshold.png" alt="F1-score untuk setiap threshold" width="480">

Confusion matrix setelah tuning dan pemilihan threshold:

![Confusion matrix setelah tuning](images/confusion_matrix_tuning.png)

Temuan:

- **Kedua model setara setelah tuning.** F1-score keduanya 0,35, dan selisih ROC-AUC (0,006) serta PR-AUC (0,003) pada data testing jauh lebih kecil dari standar deviasi cross-validation. Pada cross-validation dengan parameter awal, XGBoost konsisten unggul sekitar 0,02 ROC-AUC. XGBoost juga sekitar 6 kali lebih cepat dilatih dan file modelnya jauh lebih kecil (sekitar 1 MB, dibanding sekitar 119 MB untuk Random Forest).
- **Pemilihan threshold paling menentukan, bukan tuning parameter.** Pada threshold 0,5, Random Forest hampir tidak pernah menebak "terlambat" (recall 3,5%). Setelah threshold diturunkan ke 0,32, F1-score naik dari 0,07 menjadi 0,35. Sebaliknya, threshold XGBoost dinaikkan ke 0,64 sehingga peringatan palsunya berkurang. Nilai `max_depth` terbaik XGBoost sama dengan nilai awal (6), sehingga kenaikan F1 XGBoost dari 0,31 ke 0,35 sepenuhnya berasal dari threshold. Perbedaan PR-AUC antar nilai parameter yang dicoba juga kecil (sekitar 0,01–0,02), masih di dalam rentang standar deviasi cross-validation.
- **Kinerja moderat**: model setelah tuning menangkap sekitar 44–48% pesanan terlambat dengan precision sekitar 28–29%. Nilai PR-AUC sekitar 0,31 sudah sekitar 4,5 kali lebih baik dari tebakan acak, tetapi masih jauh dari sempurna.
- **Fitur paling berpengaruh** (permutation importance) pada kedua model sama: `bulan`, `volume_pesanan_7_hari`, `negara_bagian_pembeli`, `estimasi_hari`, dan `jarak_km`. Metode bayar, cicilan, hari, dan jam pembelian hampir tidak berpengaruh.
- **Analisis kesalahan** (XGBoost setelah tuning): dari 1.307 pesanan terlambat di data testing, 623 terdeteksi dan 684 lolos, dengan 1.631 peringatan palsu. Pesanan yang lolos tidak lebih ringan keterlambatannya (median 6 hari, dibanding 7 hari untuk yang terdeteksi), tetapi karakteristiknya (jarak, volume pesanan, riwayat penjual) lebih mirip pesanan tepat waktu.

Permutation importance (penurunan PR-AUC saat nilai satu fitur diacak, 10 fitur teratas):

![Permutation importance](images/permutation_importance.png)

### Split berdasarkan waktu

Jika model dilatih dengan 80% pesanan terlama (15 September 2016 s/d 26 Mei 2018) dan diuji pada 20% pesanan terbaru (26 Mei s/d 29 Agustus 2018), kinerjanya turun tajam:

| Model | Split acak (ROC-AUC / PR-AUC) | Split waktu (ROC-AUC / PR-AUC) |
|---|---|---|
| Random Forest | 0,7932 / 0,3052 | 0,6187 / 0,0469 |
| XGBoost | 0,7995 / 0,3082 | 0,6267 / 0,0513 |

Proporsi pesanan terlambat juga berbeda: 7,59% pada data training dan hanya 3,49% pada data testing split waktu. Artinya, PR-AUC tebakan acak pada split waktu adalah sekitar 0,035, sehingga model hampir tidak lebih baik dari tebakan acak.

![Persentase keterlambatan per bulan](images/keterlambatan_per_bulan.png)

Tingkat keterlambatan sangat berubah-ubah setiap bulan, dari 1% (Juni 2018) sampai 19% (Maret 2018). Fitur `bulan` dan `volume_pesanan_7_hari` membantu model mengenali periode yang sedang banyak keterlambatan (misalnya November 2017 dan Februari–Maret 2018), tetapi pola periode tersebut tidak berulang di masa depan. Karena itu, hasil pada split acak perlu dibaca sebagai **perkiraan yang terlalu optimistis**. Ini menjadi **keterbatasan utama**: untuk dipakai sungguhan, model perlu dilatih ulang secara berkala dengan data terbaru.

Keterbatasan lain: hanya pesanan berstatus *delivered* yang bisa diberi label, sehingga 1.107 pesanan berstatus *shipped* (belum atau tidak pernah sampai) tidak ikut dipelajari, padahal kemungkinan besar sebagian di antaranya terlambat.

## Cara Menjalankan

### Notebook

**Google Colab (disarankan):** klik badge *Open in Colab* di atas, lalu jalankan semua sel (*Runtime → Run all*). Dataset diunduh otomatis lewat `kagglehub` tanpa perlu akun Kaggle, dan tidak membutuhkan GPU. Seluruh notebook selesai dalam beberapa menit.

**Lokal:**

```bash
pip install kagglehub xgboost scikit-learn pandas numpy matplotlib joblib jupyter
jupyter notebook Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb
```

Langkah terakhir notebook menyimpan dua file model: `model_rf_keterlambatan.pkl` dan `model_xgb_keterlambatan.pkl`. Kedua file ini **tidak disimpan di repository** (ukuran model Random Forest sekitar 119 MB, melebihi batas GitHub), jadi jalankan notebook untuk membuatnya. Aplikasi demo tidak memakai file ini, melainkan model di folder [models/](models/) hasil `train.py`.

### Aplikasi demo

Disarankan memakai **virtual environment (venv)** supaya library project ini tidak tercampur dengan library Python lain di komputer. Sudah diuji dengan Python 3.12.

**1. Clone repository**

```bash
git clone https://github.com/LuqmanSyah/project-kecerdasan-buatan.git
cd project-kecerdasan-buatan/prediksi-keterlambatan-pengiriman
```

**2. Buat virtual environment** (cukup sekali)

```bash
python -m venv .venv
```

Di Linux/macOS, jika perintah `python` tidak ditemukan, gunakan `python3`.

**3. Aktifkan virtual environment** (setiap kali membuka terminal baru)

| Sistem operasi | Perintah |
|---|---|
| Linux / macOS | `source .venv/bin/activate` |
| Windows (Command Prompt) | `.venv\Scripts\activate.bat` |
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |

Jika berhasil, muncul tulisan `(.venv)` di awal baris terminal.

> Di PowerShell, jika muncul error *running scripts is disabled*, jalankan dulu `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, lalu ulangi perintah aktivasi.

**4. Install library** (cukup sekali)

```bash
pip install -r requirements.txt
```

**5. Jalankan aplikasi**

```bash
streamlit run app.py
```

Aplikasi terbuka otomatis di browser, atau buka http://localhost:8501. Tekan `Ctrl+C` di terminal untuk menghentikannya, dan ketik `deactivate` untuk keluar dari virtual environment.

Model yang sudah dilatih tersedia di folder [models/](models/), jadi aplikasi bisa langsung dijalankan. Untuk melatih ulang model (dataset diunduh otomatis dari Kaggle), jalankan perintah berikut dengan venv dalam keadaan aktif:

```bash
python train.py
```

`train.py` memakai langkah dan parameter yang sama dengan model XGBoost final di notebook: label dan 23 fitur (langkah 5–7), split 80:20 berstratifikasi dengan `random_state=42`, `max_depth=6`, dan threshold dengan F1-score tertinggi pada prediksi *out-of-fold* 3-fold data training. Prosesnya sekitar 1 menit. Hasilnya identik dengan run Colab sampai 4 desimal:

| | Threshold | Accuracy | Precision | Recall | F1-score | ROC-AUC | PR-AUC |
|---|---|---|---|---|---|---|---|
| Notebook (Colab, Python 3.13) | 0,641 | 0,8800 | 0,2764 | 0,4767 | 0,3499 | 0,7995 | 0,3082 |
| `train.py` (lokal, Python 3.12) | 0,641 | 0,8800 | 0,2764 | 0,4767 | 0,3499 | 0,7995 | 0,3082 |

`train.py` juga mengulang eksperimen split berdasarkan waktu (langkah 22) supaya angka keterbatasan di aplikasi berasal dari model yang sama. Hasilnya juga identik dengan notebook: ROC-AUC 0,6267 dan PR-AUC 0,0513.

## Memakai Model di Kode Lain

[models/model_xgb.pkl](models/model_xgb.pkl) berisi pipeline (one-hot encoding + XGBoost), threshold, dan daftar fitur, dengan format yang sama seperti file `.pkl` dari notebook. Fitur pesanan baru bisa disusun dengan `susun_pesanan()` dari [fitur.py](fitur.py), yang menghitung fitur turunan dengan rumus yang sama seperti data training:

```python
import joblib
from fitur import susun_pesanan

simpan = joblib.load("models/model_xgb.pkl")

pesanan = susun_pesanan(
    negara_bagian_penjual="SP", negara_bagian_pembeli="MA", kategori_produk="furniture_decor",
    jarak_km=2300, jumlah_barang=2, jumlah_penjual=1, harga_total=350.0, ongkir_total=85.0,
    berat_total_kg=12.0, volume_total_liter=60.0, metode_bayar="boleto", jumlah_metode_bayar=1,
    cicilan=1, waktu_beli="2017-11-24 21:00", estimasi_hari=20, batas_kirim_hari=6,
    volume_pesanan_7_hari=2800, riwayat_pesanan_penjual=15, riwayat_terlambat_penjual=0.15,
)

prob = simpan["pipeline"].predict_proba(pesanan)[:, 1]  # 0,905
terlambat = prob >= simpan["threshold"]                 # True
```

File `.pkl` sebaiknya dimuat dengan versi scikit-learn dan XGBoost yang sama dengan saat model dilatih (lihat [requirements.txt](requirements.txt)).

## Struktur Folder

```
prediksi-keterlambatan-pengiriman/
├── Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb   # notebook eksperimen utama
├── app.py                          # aplikasi demo Streamlit
├── train.py                        # melatih ulang dan menyimpan model XGBoost final
├── fitur.py                        # label, fitur, dan model (dipakai app.py dan train.py)
├── models/
│   ├── model_xgb.pkl               # pipeline, threshold, dan daftar fitur
│   ├── metrik.json                 # hasil evaluasi pada data testing (split acak dan waktu)
│   └── referensi.json              # pilihan input, koordinat negara bagian, dan nilai default untuk app.py
├── images/                         # grafik dari notebook untuk README
├── Presentasi_Prediksi_Keterlambatan_Pengiriman.pptx
├── requirements.txt
├── README.md
├── model_rf_keterlambatan.pkl      # dibuat oleh notebook, tidak di-commit
└── model_xgb_keterlambatan.pkl     # dibuat oleh notebook, tidak di-commit
```

## Teknologi

Python, scikit-learn, XGBoost, pandas, NumPy, Matplotlib, Streamlit, Altair, kagglehub.
