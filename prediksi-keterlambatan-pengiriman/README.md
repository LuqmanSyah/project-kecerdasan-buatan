# Prediksi Risiko Keterlambatan Pengiriman Pesanan E-Commerce

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LuqmanSyah/project-kecerdasan-buatan/blob/main/prediksi-keterlambatan-pengiriman/Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb)

Project mata kuliah **Kecerdasan Buatan**: perbandingan **Random Forest** dan **XGBoost** untuk memprediksi apakah sebuah pesanan e-commerce akan **tepat waktu** atau **berpotensi terlambat**. Prediksi dibuat dari karakteristik transaksi dan pengiriman, seperti jarak penjual ke pembeli, berat produk, ongkos kirim, jumlah barang, dan metode pembayaran.

Prediksi dilakukan **saat pesanan dibuat**, jadi model hanya memakai informasi yang sudah tersedia pada saat itu.

Seluruh eksperimen ada di notebook [Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb](Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb): EDA, pembuatan label, feature engineering, training, evaluasi, tuning, analisis fitur, dan analisis kesalahan.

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

Hasil di bawah diperoleh dari menjalankan notebook (scikit-learn 1.10, XGBoost 3.4). Angka bisa sedikit berbeda pada versi library lain.

Akurasi **bukan** ukuran utama: model yang selalu menebak "tepat waktu" sudah mendapat akurasi 93,2%. Evaluasi utama memakai F1-score kelas terlambat, ROC-AUC, dan PR-AUC. Nilai PR-AUC untuk tebakan acak adalah 0,068 (proporsi pesanan terlambat).

Data testing (19.294 pesanan), kelas terlambat sebagai kelas positif:

| Model | Parameter | Threshold | Accuracy | Precision | Recall | F1-score | ROC-AUC | PR-AUC |
|---|---|---|---|---|---|---|---|---|
| Random Forest | `min_samples_leaf=1` | 0,50 | 0,9333 | **0,6429** | 0,0344 | 0,0654 | 0,7861 | 0,2979 |
| Random Forest (tuning) | `min_samples_leaf=5` | 0,40 | 0,8926 | 0,2973 | 0,4292 | 0,3513 | 0,7945 | 0,3020 |
| XGBoost | `max_depth=6` | 0,50 | 0,8108 | 0,2068 | **0,6320** | 0,3116 | **0,8005** | **0,3063** |
| XGBoost (tuning) | `max_depth=6` | 0,65 | 0,8834 | 0,2824 | 0,4682 | **0,3523** | **0,8005** | **0,3063** |

5-fold cross-validation pada data training (rata-rata ± std, parameter awal):

| Model | ROC-AUC | PR-AUC | F1-score (threshold 0,5) |
|---|---|---|---|
| Random Forest | 0,7856 ± 0,0091 | 0,2833 ± 0,0175 | 0,0527 ± 0,0042 |
| XGBoost | 0,8047 ± 0,0103 | 0,2965 ± 0,0211 | 0,3110 ± 0,0076 |

Temuan:

- **Kedua model hampir setara setelah tuning.** F1-score keduanya sekitar 0,35. XGBoost sedikit unggul pada ROC-AUC dan PR-AUC, tetapi selisihnya masih di dalam rentang standar deviasi cross-validation.
- **Pemilihan threshold sangat menentukan.** Pada threshold 0,5, Random Forest hampir tidak pernah menebak "terlambat" (recall 3%). Setelah threshold diturunkan ke 0,40, F1-score naik dari 0,07 menjadi 0,35. Sebaliknya, threshold XGBoost dinaikkan ke 0,65 sehingga peringatan palsunya berkurang.
- **Kinerja moderat**: model setelah tuning menangkap sekitar 43–47% pesanan terlambat dengan precision sekitar 28–30%. Nilai PR-AUC sekitar 0,30 sudah sekitar 4,5 kali lebih baik dari tebakan acak, tetapi masih jauh dari sempurna.
- **Fitur paling berpengaruh** (permutation importance) pada kedua model sama: `bulan`, `volume_pesanan_7_hari`, `negara_bagian_pembeli`, `estimasi_hari`, dan `jarak_km`. Metode bayar, cicilan, dan jam pembelian hampir tidak berpengaruh.

### Split berdasarkan waktu

Jika model dilatih dengan 80% pesanan terlama (s/d Mei 2018) dan diuji pada 20% pesanan terbaru (Mei–Agustus 2018), kinerjanya turun tajam:

| Model | Split acak (ROC-AUC / PR-AUC) | Split waktu (ROC-AUC / PR-AUC) |
|---|---|---|
| Random Forest | 0,7945 / 0,3020 | 0,6170 / 0,0479 |
| XGBoost | 0,8005 / 0,3063 | 0,6305 / 0,0528 |

Tingkat keterlambatan sangat berubah-ubah setiap bulan, dari 1% (Juni 2018) sampai 19% (Maret 2018). Fitur `bulan` dan `volume_pesanan_7_hari` membantu model mengenali periode yang sedang banyak keterlambatan, tetapi pola periode tersebut tidak berulang di masa depan. Membuang fitur `bulan` tidak memperbaiki hasil split waktu. Ini menjadi **keterbatasan utama**: untuk dipakai sungguhan, model perlu dilatih ulang secara berkala dengan data terbaru.

## Cara Menjalankan

**Google Colab (disarankan):** klik badge *Open in Colab* di atas, lalu jalankan semua sel (*Runtime → Run all*). Dataset diunduh otomatis lewat `kagglehub` tanpa perlu akun Kaggle, dan tidak membutuhkan GPU. Seluruh notebook selesai dalam beberapa menit.

**Lokal:**

```bash
pip install kagglehub xgboost scikit-learn pandas numpy matplotlib joblib jupyter
jupyter notebook Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb
```

Langkah terakhir notebook menyimpan dua file model: `model_rf_keterlambatan.pkl` dan `model_xgb_keterlambatan.pkl`. Setiap file berisi pipeline (one-hot encoding + model), threshold, dan daftar fitur:

```python
import joblib

simpan = joblib.load("model_xgb_keterlambatan.pkl")

prob = simpan["pipeline"].predict_proba(pesanan_baru[simpan["fitur"]])[:, 1]
terlambat = prob >= simpan["threshold"]
```

## Struktur Folder

```
prediksi-keterlambatan-pengiriman/
├── Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb   # notebook eksperimen utama
└── README.md
```

## Teknologi

Python, scikit-learn, XGBoost, pandas, NumPy, Matplotlib, kagglehub.
