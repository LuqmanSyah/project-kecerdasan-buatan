# Ide Eksperimen Lanjutan

Catatan ide eksperimen setelah tiga eksperimen pendukung (class balancing, feature selection, feature extraction) dan notebook utama selesai.

## Konteks

Model final (XGBoost, 10 fitur logistik) mencapai AP 0,0771 pada testing split waktu, 2,2 kali baseline 0,0349. Model mendeteksi 351 dari 674 pesanan terlambat, tetapi precision hanya 0,0796 (4.056 peringatan palsu).

Keterbatasan ini lebih banyak berasal dari sifat masalahnya daripada dari kualitas dataset:

- **Penyebab keterlambatan muncul setelah checkout.** Waktu pengemasan penjual, kinerja kurir, cuaca, dan gangguan lain tidak tersedia saat pesanan dibuat.
- **Estimasi Olist sudah memperhitungkan risiko.** Rute jauh mendapat estimasi lebih panjang, sehingga model harus menebak kapan estimasi tersebut tidak cukup.
- **Distribusi berubah antarperiode.** Proporsi terlambat 5,0614% pada training, 9,9305% pada validation, dan 3,4933% pada testing split waktu.

## Daftar ide

| No | Eksperimen | Masalah yang dijawab | Usaha | Prioritas |
|---:|---|---|---|---|
| 1 | Validasi bergulir (rolling-origin) | Keputusan hanya bertumpu pada satu periode validation | Sedang | Tinggi |
| 2 | Bobot pesanan terbaru | Perubahan distribusi antarperiode | Rendah | Sedang |
| 3 | Kalibrasi skor dan strategi threshold | Precision rendah, skor belum dikalibrasi | Rendah | Tinggi |
| 4 | Definisi target alternatif | Label terlambat 1 hari banyak noise | Sedang | Sedang |
| 5 | Model lain dan tuning lebih luas | Hanya dua model, grid RF berhenti di ujung | Sedang | Rendah |

### 1. Validasi bergulir (rolling-origin / time-series CV)

**Masalah.** Hyperparameter, metode balancing, subset fitur, dan threshold dipilih dari satu periode validation (3 Maret–26 Mei 2018). Periode ini memiliki proporsi terlambat tertinggi, sehingga pilihan bisa jadi kebetulan.

**Rancangan.**
- Bagi data training dan validation menjadi 3–4 jendela waktu berurutan. Latih pada semua data sebelum jendela, lalu evaluasi pada jendela tersebut.
- Terapkan aturan yang sama dengan split waktu saat ini: keluarkan pesanan yang belum sampai saat jendela evaluasi dimulai.
- Testing tetap disisihkan.
- Bandingkan RF dan XGBoost, skenario G dan kandidat aturan, serta metode balancing di setiap jendela.

**Metrik.** Rata-rata dan simpangan AP per jendela, serta berapa kali tiap konfigurasi menang.

**Hasil yang diharapkan.** Keputusan yang ada lebih kuat (atau perlu direvisi) tanpa menyentuh data testing.

### 2. Bobot pesanan terbaru (recency weighting)

**Masalah.** Pola pesanan 2016–2017 belum tentu berlaku pada 2018.

**Rancangan.**
- Beri `sample_weight` dengan peluruhan eksponensial menurut umur pesanan. Coba beberapa half-life, misalnya 3, 6, dan 12 bulan.
- Bandingkan dengan jendela geser yang hanya memakai N bulan terakhir.
- Untuk RF dengan undersampling, terapkan bobot setelah sampling atau gunakan sampling berbobot.

**Metrik.** AP validation split waktu, dan jika ide 1 sudah dikerjakan, AP per jendela.

### 3. Kalibrasi skor dan strategi threshold

**Masalah.** Threshold 0,6239 dipilih pada validation dengan 9,93% pesanan terlambat, lalu dipakai pada testing dengan 3,49%. Skor risiko juga belum dikalibrasi.

**Rancangan.**
- Kalibrasi dengan Platt scaling dan isotonic regression (`CalibratedClassifierCV`). Gunakan bagian awal validation untuk kalibrasi dan bagian akhir untuk evaluasi, atau pakai validasi bergulir.
- Bandingkan strategi threshold:
  - F1 maksimum pada validation (kondisi sekarang)
  - top-k%, misalnya menandai 5%, 10%, atau 20% pesanan dengan skor tertinggi
  - penyesuaian prior jika proporsi terlambat periode baru dapat diperkirakan
- Tampilkan reliability diagram sebelum dan sesudah kalibrasi.

**Metrik.** Brier score, reliability diagram, serta precision dan recall pada setiap strategi threshold.

**Hasil yang diharapkan.** Skor dapat dibaca sebagai peluang. Keterbatasan "skor belum dikalibrasi" di README dapat dihapus atau diperjelas.

### 4. Definisi target alternatif

**Masalah.** Pesanan yang terlambat satu hari dan yang terlambat dua minggu diberi label yang sama.

**Rancangan.**
- Label terlambat parah: tiba lebih dari 3 hari (atau 7 hari) setelah estimasi.
- Regresi selisih hari (tanggal sampai dikurangi estimasi). Ubah hasilnya menjadi klasifikasi untuk dibandingkan dengan model saat ini.
- Pertahankan split waktu dan 10 fitur logistik agar hasilnya sebanding.

**Metrik.** AP relatif terhadap baseline masing-masing label (lift), karena proporsi kelas positif berbeda.

### 5. Model lain dan tuning lebih luas

**Masalah.** Hanya dua model yang dibandingkan, dan `min_samples_leaf=20` pada RF berada di ujung grid.

**Rancangan.**
- Logistic Regression sebagai pembanding sederhana.
- LightGBM dan CatBoost. CatBoost menangani fitur kategori seperti negara bagian secara langsung.
- Perluas grid RF (`min_samples_leaf` 30, 50, 100) dan XGBoost (`learning_rate`, `n_estimators`, `min_child_weight`).

**Metrik.** AP validation split waktu dengan aturan seleksi yang sama seperti notebook utama.

**Catatan.** Kenaikan AP kemungkinan kecil karena keterbatasan utama ada pada informasi saat checkout.

## Rekomendasi urutan

1. **Ide 1 dan 3** lebih dulu. Ide 1 menguji ketahanan keputusan yang sudah diambil, sedangkan ide 3 menangani kelemahan utama model final.
2. **Ide 2** setelah validasi bergulir tersedia, agar efek bobot terlihat di beberapa periode.
3. **Ide 4 dan 5** jika masih ada waktu.

Setiap eksperimen dibuat sebagai notebook terpisah dengan format yang sama seperti eksperimen sebelumnya, misalnya `Eksperimen_Validasi_Bergulir.ipynb`. Data testing tetap tidak dipakai untuk memilih konfigurasi.
