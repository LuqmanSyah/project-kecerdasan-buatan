# Kartu Ringkas Eksperimen

Satu kartu untuk setiap eksperimen. Setiap kartu menjawab empat hal: pertanyaannya, cara mengujinya, hasilnya, dan keputusan yang diambil. Baris terakhir berisi contoh pertanyaan yang mungkin muncul saat presentasi beserta jawabannya. Detail lengkap ada di notebook masing-masing.

## Pegangan umum

**Model final:** XGBoost (`max_depth=3`, class weighting) dengan 10 fitur logistik dan threshold 0,6239. Pada testing split waktu, AP-nya 0,0771, sekitar 2,2 kali tebakan acak (0,0349). Model ini mendeteksi 351 dari 674 pesanan terlambat.

**Alur proyek:** Feature Engineering → eksperimen pendukung (menentukan konfigurasi) → notebook utama (melatih dan menguji model) → eksperimen lanjutan (menguji ketahanan dan alternatif).

**Istilah yang sering muncul**

| Istilah | Arti singkat |
|---|---|
| Split waktu | Data dibagi berurutan menurut tanggal pesanan: training (lama), validation (tengah), testing (terbaru). Model diuji pada pesanan yang datang setelah masa training, seperti pemakaian nyata. |
| Split acak | Data diacak sebelum dibagi. Dipakai hanya sebagai pembanding, karena pesanan dari periode yang sama bercampur di training dan testing. |
| Validation | Bagian data untuk memilih fitur, parameter, model, dan threshold. |
| Testing | Bagian data yang hanya dipakai sekali di akhir untuk menilai model. |
| AP (Average Precision) | Ukuran seberapa baik model menaruh pesanan terlambat di urutan atas. Nilai tebakan acak sama dengan proporsi pesanan terlambat. |
| Lift | AP dibagi proporsi terlambat. Lift 2 berarti dua kali lebih baik daripada tebakan acak. |
| Threshold | Batas skor untuk menandai pesanan "berpotensi terlambat". Dipilih dari F1 tertinggi di validation. |
| Aturan 0,005 | Konfigurasi baru hanya dipakai jika AP-nya naik minimal 0,005. Kenaikan yang lebih kecil dianggap kebetulan. |

## Eksperimen pendukung

Ketiga eksperimen ini menentukan konfigurasi yang dipakai di notebook utama.

### 1. Class Balancing

[Notebook](notebooks/eksperimen/pendukung/Eksperimen_Class_Balancing.ipynb)

| | |
|---|---|
| **Pertanyaan** | Pesanan terlambat hanya sekitar 7%. Perlukah kelas diseimbangkan saat training? |
| **Cara** | Bandingkan empat metode pada validation split waktu: tanpa balancing, class weighting (kelas terlambat diberi bobot lebih), undersampling (kelas tepat waktu dikurangi sampai 1:1), dan oversampling (kelas terlambat digandakan sampai 1:1). |
| **Hasil** | Random Forest terbaik dengan undersampling (AP 0,1762, dari 0,1502 tanpa balancing). XGBoost terbaik dengan class weighting (AP 0,1783, dari 0,1606). |
| **Keputusan** | Random Forest memakai undersampling, XGBoost memakai class weighting. |
| **Kalau ditanya** | *"Kenapa metodenya beda untuk tiap model?"* Setiap model dipasangkan dengan metode yang memberi AP validation tertinggi untuk model itu. |

### 2. Feature Selection

[Notebook](notebooks/eksperimen/pendukung/Eksperimen_Feature_Selection.ipynb)

| | |
|---|---|
| **Pertanyaan** | Dari 23 kandidat fitur, mana yang benar-benar membantu memprediksi pesanan di periode berikutnya? |
| **Cara** | Ukur permutation importance, lalu bandingkan beberapa subset fitur (A–I) pada split waktu dan split acak. |
| **Hasil** | Subset G (10 fitur logistik) memberi rata-rata AP waktu tertinggi, 0,1990, dibanding 0,1900 pada kandidat aturan. Fitur bulan dan volume pesanan 7 hari menaikkan AP split acak XGBoost sampai 0,3020, tetapi AP split waktunya hanya 0,1783. |
| **Keputusan** | Pakai 10 fitur logistik: jarak, beda negara bagian, negara bagian pembeli dan penjual, jumlah barang, jumlah penjual, berat, volume, ongkir, dan estimasi hari. |
| **Kalau ditanya** | *"Kenapa fitur bulan dibuang padahal skornya tinggi?"* Bulan hanya membantu model mengenali periode yang sudah pernah dilihatnya. Pada pesanan dari periode baru, fitur ini justru menurunkan AP. |

### 3. Feature Extraction

[Notebook](notebooks/eksperimen/pendukung/Eksperimen_Feature_Extraction.ipynb)

| | |
|---|---|
| **Pertanyaan** | Apakah membuat fitur baru dari fitur yang ada bisa menaikkan AP? |
| **Cara** | Uji PCA (sebagai pengganti atau tambahan fitur asli) dan fitur turunan: fitur rute (rata-rata durasi dan rasio terlambat per pasangan negara bagian) serta fitur fisik (kepadatan barang, ongkir per kg, ongkir per km). |
| **Hasil** | PCA menurunkan AP waktu Random Forest 0,0168 dan XGBoost 0,0062. Fitur rute menaikkan AP split acak, tetapi menurunkan AP split waktu XGBoost 0,0547, karena seperti fitur bulan, fitur ini ikut menandai periode. |
| **Keputusan** | Tidak ada yang lolos aturan 0,005. Tetap pakai 10 fitur logistik tanpa PCA. |
| **Kalau ditanya** | *"PCA kan menyimpan 95% informasi, kenapa hasilnya turun?"* Menyimpan varians fitur tidak sama dengan menyimpan informasi yang berguna untuk membedakan pesanan terlambat. Model berbasis pohon juga sudah bisa memakai fitur aslinya secara langsung. |

## Eksperimen lanjutan

Kelima eksperimen ini menguji ketahanan dan alternatif. Tidak ada yang mengubah model final.

### 4. Validasi Bergulir

[Notebook](notebooks/eksperimen/lanjutan/Eksperimen_Validasi_Bergulir.ipynb)

| | |
|---|---|
| **Pertanyaan** | Pilihan model diambil dari satu periode validation (Maret–Mei 2018). Apakah pilihan itu tetap benar di periode lain? |
| **Cara** | Ulangi perbandingan di empat periode berurutan (J1: Des 2017–Jan 2018 sampai J4: Apr–Mei 2018). Setiap kali, model dilatih dengan semua data sebelum periode itu, lalu diuji pada periode itu. Mirip mengerjakan empat kali try out, bukan satu kali ujian. |
| **Hasil** | XGBoost menang atas Random Forest di keempat periode, dengan rata-rata AP 0,2053 dibanding 0,1894. Pilihan `max_depth=3`, class weighting, dan 10 fitur logistik juga bertahan. |
| **Keputusan** | Pilihan model final dipertahankan. Eksperimen ini menjadi bukti tambahan dan dirujuk di notebook utama. |
| **Kalau ditanya** | *"Apakah model final dilatih dengan cara ini?"* Tidak. Model final tetap dilatih seperti biasa. Validasi bergulir hanya memeriksa apakah pilihannya bergantung pada satu periode. |

### 5. Bobot Pesanan Terbaru

[Notebook](notebooks/eksperimen/lanjutan/Eksperimen_Bobot_Terbaru.ipynb)

| | |
|---|---|
| **Pertanyaan** | Pola keterlambatan berubah dari waktu ke waktu. Apakah pesanan terbaru sebaiknya diberi bobot lebih besar saat training? |
| **Cara** | Bobot pesanan dibuat menurun menurut umurnya. Dengan half-life 3 bulan, pesanan berumur 3 bulan berbobot 0,5 dan yang berumur 6 bulan berbobot 0,25. Diuji juga half-life 6 dan 12 bulan, serta training yang hanya memakai 6 atau 12 bulan terakhir. |
| **Hasil** | Half-life 3 bulan menaikkan rata-rata AP di empat periode sebesar 0,0081 untuk kedua model. Namun pada validation standar XGBoost hanya naik 0,0035, dan di periode terbaru (J4) AP XGBoost justru turun. |
| **Keputusan** | Dicatat sebagai saran pengembangan, tidak diterapkan ke model final. |
| **Kalau ditanya** | *"Kalau naik, kenapa tidak dipakai?"* Kenaikannya kecil, tidak lolos aturan 0,005 di validation standar, dan tidak membantu XGBoost di periode yang paling dekat dengan testing. |

### 6. Kalibrasi Skor dan Threshold

[Notebook](notebooks/eksperimen/lanjutan/Eksperimen_Kalibrasi_Threshold.ipynb)

| | |
|---|---|
| **Pertanyaan** | Bisakah skor model dibaca sebagai peluang terlambat? Strategi threshold apa yang paling baik? |
| **Cara** | Kalibrasi skor dengan koreksi bobot kelas, Platt scaling, dan isotonic regression. Bandingkan juga beberapa strategi threshold: F1 maksimum, menandai 5/10/20% skor tertinggi, dan penyesuaian prior. |
| **Hasil** | Skor mentah bukan peluang: rata-ratanya 0,4381 padahal proporsi terlambat 0,1104. Platt scaling memperbaiki Brier score dari 0,2117 menjadi 0,0971, tetapi tetap meleset saat proporsi terlambat berubah antarperiode. Threshold F1 maksimum memberi F1 terbaik (0,2800). Top 20% hampir sama (0,2784) dengan lebih sedikit pesanan ditandai. |
| **Keputusan** | Threshold F1 maksimum dipertahankan. Kalibrasi bisa dipakai untuk menampilkan perkiraan peluang di aplikasi, dengan catatan. |
| **Kalau ditanya** | *"Kenapa skor 84% di aplikasi bukan berarti peluang 84%?"* Class weighting membuat skor naik. Skor hanya berguna untuk mengurutkan risiko, sampai dikalibrasi. |

### 7. Target Alternatif

[Notebook](notebooks/eksperimen/lanjutan/Eksperimen_Target_Alternatif.ipynb)

| | |
|---|---|
| **Pertanyaan** | Pesanan yang terlambat 1 hari dan 2 minggu diberi label yang sama. Apakah definisi target lain lebih mudah diprediksi? |
| **Cara** | Coba label "terlambat lebih dari 3 hari" dan "lebih dari 7 hari", serta model regresi yang menebak selisih hari dari tanggal estimasi. |
| **Hasil** | Keterlambatan parah sedikit lebih mudah dibedakan relatif terhadap baseline-nya, tetapi melatih model dengan label lebih dari 3 hari hanya menaikkan AP label biasa 0,0040. Regresi memberi AP rendah (0,1507). |
| **Keputusan** | Target "terlambat" dan klasifikasi XGBoost dipertahankan. |
| **Kalau ditanya** | *"Kenapa regresi kurang bagus?"* Sebagian besar pesanan tiba lebih awal dari estimasi, sehingga regresi lebih banyak belajar seberapa cepat pesanan biasanya tiba, bukan kapan pesanan terlambat. |

### 8. Model Lain dan Tuning Lebih Luas

[Notebook](notebooks/eksperimen/lanjutan/Eksperimen_Model_Lain.ipynb)

| | |
|---|---|
| **Pertanyaan** | Apakah ada model lain yang lebih baik daripada XGBoost? |
| **Cara** | Uji Logistic Regression, LightGBM, dan CatBoost, serta perluas grid tuning Random Forest dan XGBoost (81 kombinasi untuk XGBoost). |
| **Hasil** | Logistic Regression memberi AP validation tertinggi, 0,2243 (XGBoost 0,2167), tetapi di empat periode bergulir hampir seri (0,2065 vs 0,2053). LightGBM dan CatBoost tidak lebih baik. Konfigurasi XGBoost terbaik di validation tidak unggul di periode bergulir. |
| **Keputusan** | XGBoost tetap model final. Logistic Regression dicatat sebagai alternatif yang lebih sederhana. |
| **Kalau ditanya** | *"Kenapa semua model hasilnya mirip?"* Batas utama ada pada informasi saat checkout. Penyebab keterlambatan seperti pengemasan, kurir, dan cuaca baru muncul setelah pesanan dibuat, sehingga model apa pun sulit menebaknya. |
