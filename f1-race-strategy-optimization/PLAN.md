# Project AI — Formula 1 Race Strategy Optimization

## 1. Project Overview

Bangun proyek Kecerdasan Buatan dengan judul sementara:

**Formula 1 Race Strategy Optimization Using Machine Learning and Genetic Algorithm Based on Free Practice Data**

Proyek ini bertujuan membangun sistem cerdas yang mampu memprediksi performa pembalap berdasarkan data Free Practice 1, 2, dan 3, kemudian menggunakan hasil prediksi serta simulasi balapan untuk mencari rekomendasi strategi pit stop dan penggunaan ban.

Proyek ini merupakan tugas akhir mata kuliah Kecerdasan Buatan, bukan penelitian untuk publikasi jurnal. Prioritaskan ketepatan metodologi, keterbacaan kode, pemahaman algoritma, dan implementasi sistem AI yang dapat didemonstrasikan.

## 2. Objectives

- Memprediksi qualifying pace berdasarkan data Free Practice.
- Memprediksi race pace berdasarkan data Free Practice.
- Mengestimasi degradasi ban per compound dari data stint.
- Membangun simulasi waktu tempuh balapan dan memvalidasinya terhadap balapan nyata.
- Mengoptimalkan strategi pit stop menggunakan Genetic Algorithm.
- Membandingkan hasil optimasi AI dengan strategi baseline dan solusi optimal exhaustive search.
- Mengimplementasikan sistem dalam aplikasi Streamlit.

## 3. Project Principles

- Jangan menjadikan proyek ini sekadar eksplorasi data dan perbandingan algoritma machine learning.
- Fokus utama adalah penerapan AI untuk prediksi, pencarian solusi, optimasi, dan pendukung keputusan.
- Hindari kompleksitas yang tidak memberikan manfaat nyata.
- Jangan menambahkan deep learning, XAI, atau reinforcement learning tanpa kebutuhan yang jelas.
- Jangan mengejar metrik tinggi dengan mengorbankan validitas metodologi.
- Dokumentasikan seluruh asumsi dan keterbatasan.
- Jangan mengarang data atau hasil eksperimen.

## 4. Data Collection

### Data Sources

**Sumber utama: library FastF1.**

FastF1 menyediakan data per lap yang dibutuhkan proyek ini dan tidak tersedia di dokumen timing FIA, terutama informasi ban:

- Lap time dan sector time.
- `Compound`, `TyreLife`, `FreshTyre`, dan `Stint`.
- `PitInTime` dan `PitOutTime` untuk identifikasi in-lap dan out-lap.
- `TrackStatus` untuk identifikasi safety car, virtual safety car, dan red flag.
- `Deleted` dan `IsAccurate` untuk identifikasi lap yang dihapus atau tidak akurat.
- Data cuaca sesi (track temperature, air temperature, rainfall).
- Race control messages dan hasil sesi.

**Sumber pendukung:**

- Dokumen PDF Event & Timing FIA (fia.com) untuk validasi silang pada sampel event, misalnya Classification, Lap Times, dan Pit Stop Summary.
- Informasi nominasi compound Pirelli (C1–C5) per event apabila diperlukan untuk memetakan label SOFT/MEDIUM/HARD ke compound sebenarnya.
- OpenF1 hanya sebagai alternatif, karena datanya baru tersedia mulai musim 2023.

Jangan memanggil Ergast API secara langsung karena layanan aslinya sudah dihentikan. Gunakan hasil sesi melalui FastF1.

Tidak perlu memakai dataset siap pakai dari Kaggle. Dataset dibangun sendiri dari data mentah FastF1 agar setiap langkah pemrosesan dapat dijelaskan.

### Data Scope

- Formula 1 musim 2022–2025. Rentang ini berada dalam satu era regulasi (ground effect), sehingga karakteristik mobil sebanding. Musim 2026 tidak digunakan karena regulasi mobil dan power unit berubah besar.
- Regular race weekend saja (bukan sprint weekend), karena sprint weekend hanya memiliki FP1.
- Free Practice 1, Free Practice 2, Free Practice 3, Qualifying, dan Race.
- Prioritaskan sesi kering. Sesi basah atau yang memakai ban intermediate/wet dikeluarkan dari eksperimen utama.

Perkiraan cakupan: sekitar 17–20 regular weekend per musim, sehingga sekitar 70 event dan sekitar 1.400 baris pembalap-event sebelum filtering. Laporkan jumlah aktual setelah filtering.

### Data Acquisition

- Aktifkan cache FastF1 (`fastf1.Cache.enable_cache`) di `data/raw/` agar data tidak diunduh berulang.
- Hormati rate limit FastF1 dan backend yang digunakannya. Jangan memparalelkan unduhan secara agresif.
- Simpan metadata: musim, round, Grand Prix, sesi, versi FastF1, dan tanggal pengambilan data.
- Simpan data per lap yang sudah dipilih kolomnya ke `data/interim/` dalam format Parquet atau CSV.
- Jangan commit cache dan data mentah ke repository. Tambahkan `data/raw/` ke `.gitignore`.
- Jika mengambil PDF FIA untuk validasi, gunakan jeda minimal 10 detik antar-request sesuai `Crawl-delay` pada `robots.txt` FIA.

### Data Validation

- Bandingkan lap time dan klasifikasi FastF1 dengan dokumen PDF FIA pada sampel event (minimal 3 event).
- Periksa konsistensi identitas pembalap, nomor mobil, dan tim antarmusim.
- Periksa jumlah lap dan format waktu.
- Hitung proporsi lap dengan `Compound` bernilai kosong atau `UNKNOWN` per sesi dan per musim.
- Identifikasi sesi yang dibatalkan, basah, atau dihentikan red flag dalam waktu lama.
- Identifikasi event ketika pembalap race tidak mengikuti FP1 karena digantikan rookie (wajib dua kali per musim per tim sejak 2022).
- Laporkan atribut yang tidak tersedia. Jangan mengarang informasi tyre compound, tyre age, fuel load, atau atribut lain.

### Initial Execution

Mulai dengan proof of concept pada tiga Grand Prix 2025, misalnya Italian Grand Prix dan dua event lain dengan karakteristik sirkuit berbeda.

Buat laporan kelengkapan data untuk ketiga event tersebut sebelum memperluas pengumpulan ke seluruh musim. Laporan minimal berisi:

- Jumlah lap per sesi dan per pembalap.
- Persentase lap dengan compound dan tyre life yang valid.
- Jumlah long run yang teridentifikasi di FP2.
- Ketersediaan data cuaca dan track status.
- Hasil validasi silang terhadap PDF FIA.

Tentukan kelayakan model prediksi dan simulator berdasarkan atribut yang benar-benar berhasil diperoleh.

Jangan langsung mengembangkan machine learning atau Genetic Algorithm sebelum tahap pengumpulan dan validasi data selesai.

## 5. Data Cleaning

Lakukan preprocessing sesuai karakteristik data Formula 1.

- Menangani missing values dan duplikasi.
- Mengonversi lap time menjadi detik.
- Mengidentifikasi in-lap dan out-lap menggunakan `PitInTime` dan `PitOutTime`.
- Mengidentifikasi lap yang dihapus (`Deleted`) atau tidak akurat (`IsAccurate`).
- Menandai lap di bawah safety car, virtual safety car, dan red flag menggunakan `TrackStatus`.
- Memisahkan short run dan long run. Definisikan long run secara eksplisit, misalnya minimal 5 lap representatif berturut-turut dengan compound yang sama dalam satu stint.
- Mengidentifikasi lap yang tidak representatif, misalnya cool-down lap di tengah run.
- Menangani perbedaan karakteristik sirkuit melalui normalisasi relatif (lihat Bagian 6).

Jangan menghapus outlier secara sembarangan karena variasi lap time dapat memiliki makna dalam konteks balapan.

Dokumentasikan alasan setiap keputusan cleaning.

## 6. Feature Engineering

Bangun fitur berdasarkan informasi yang tersedia sebelum qualifying dan race dimulai.

### Normalisasi

Lap time absolut sangat bergantung pada sirkuit (misalnya sekitar 80 detik di Monza dan sekitar 105 detik di Spa). Gunakan pace relatif sebagai fitur dan target, misalnya persentase gap terhadap lap tercepat di sesi yang sama:

```text
gap_pct = (lap_time_pembalap / lap_time_tercepat_sesi - 1) * 100
```

### Kandidat Fitur

- Gap FP1, FP2, dan FP3 fastest lap terhadap pembalap tercepat.
- Median clean lap relatif.
- Long run pace relatif (dikoreksi efek bahan bakar).
- Lap time consistency (misalnya standar deviasi lap pada long run).
- Sector performance relatif.
- Practice improvement antarsesi.
- Compound yang digunakan pada fastest lap dan long run.
- Tyre age pada long run.
- Estimasi degradasi dari long run FP2.
- Track temperature.
- Circuit characteristics (misalnya panjang lintasan dan jumlah lap race).

### Missing Data

Tentukan aturan eksplisit untuk:

- Pembalap yang tidak mengikuti FP1 karena digantikan rookie.
- Sesi yang dibatalkan atau basah.
- Pembalap yang tidak memiliki long run.

Pilih strategi imputasi atau indikator missing yang sederhana dan konsisten, lalu dokumentasikan alasannya.

### Leakage

- Pastikan tidak terjadi data leakage dari qualifying atau race yang sedang diprediksi.
- Data qualifying dan race historis dapat digunakan sebagai target pelatihan, tetapi hasil aktual dari Grand Prix yang sedang diprediksi tidak boleh digunakan sebagai input.
- Scaler, imputer, dan encoder hanya di-fit pada data training.

## 7. Machine Learning

Bangun dua model prediksi terpisah.

### Model A — Qualifying Pace Prediction

Target: gap persentase lap tercepat pembalap di sesi **Q1** terhadap lap tercepat Q1.

Alasan memakai Q1: semua pembalap mengikuti Q1, sehingga target tidak bias oleh sistem eliminasi. Fastest lap keseluruhan qualifying menguntungkan pembalap yang lolos ke Q3 karena kondisi lintasan terus membaik. Dokumentasikan keterbatasan pilihan ini.

### Model B — Race Pace Prediction

Target: gap persentase median clean lap pembalap di sesi race terhadap median clean lap seluruh pembalap di race yang sama.

Clean lap pada race mengecualikan in-lap, out-lap, lap pertama, dan lap di bawah SC/VSC/red flag. Pembalap yang menyelesaikan kurang dari batas minimum lap bersih dikeluarkan dari target.

### Algoritma

- Baseline tanpa machine learning: prediksi langsung dari pace practice (misalnya gap FP3 untuk qualifying dan long run FP2 untuk race pace).
- Linear Regression.
- Random Forest Regressor.
- XGBoost Regressor.

### Evaluasi

- MAE dan RMSE pada target relatif (dalam persen).
- R² pada target relatif. Jangan melaporkan R² pada lap time absolut karena nilainya akan tinggi semu akibat perbedaan antarsirkuit.
- Spearman Rank Correlation yang dihitung **per event**, kemudian dirata-ratakan. Ini mengukur kemampuan memprediksi urutan pembalap dalam satu akhir pekan.

### Split

Gunakan chronological split:

- Training: 2022–2023.
- Validation: 2024.
- Testing: 2025.

Sesuaikan pembagian apabila cakupan data tidak memenuhi rencana tersebut. Jangan menggunakan random split sebagai evaluasi utama.

Laporkan jika model machine learning tidak lebih baik daripada baseline practice pace.

## 8. Practice Session Experiment

Evaluasi kontribusi setiap sesi Free Practice melalui tiga skenario:

- FP1 saja.
- FP1 + FP2.
- FP1 + FP2 + FP3.

Bandingkan kemampuan prediksi qualifying pace dan race pace pada setiap skenario dengan pembagian data dan aturan missing data yang sama.

Tujuannya mengetahui apakah penambahan informasi dari setiap sesi meningkatkan kemampuan prediksi.

## 9. Tyre Degradation Model

Bangun model sederhana untuk mengestimasi perubahan lap time berdasarkan compound dan umur ban.

### Data

- Stint race dari musim training (data dengan compound dan tyre life aktual).
- Long run FP2 dari event yang sedang dianalisis.

### Koreksi Bahan Bakar

Mobil semakin ringan selama stint, sehingga lap time cenderung turun dan menutupi efek degradasi. Gunakan koreksi bahan bakar sebagai asumsi eksplisit (detik per lap), lalu lakukan sensitivity analysis terhadap nilai koefisien tersebut.

### Model

Mulai dengan regresi sederhana per compound:

```text
fuel_corrected_lap_time = base + compound_offset + deg_rate_compound * tyre_age
```

Pertimbangkan:

- Compound (SOFT/MEDIUM/HARD bersifat relatif per event, jadi pertimbangkan juga nominasi C1–C5 atau karakteristik sirkuit).
- Tyre age dan apakah ban baru atau bekas (`FreshTyre`).
- Circuit dan track temperature.
- Offset degradasi per tim, diestimasi dari long run FP2 dan ditarik ke rata-rata compound apabila datanya sedikit.

Coba model nonlinier (misalnya suku kuadratik untuk cliff degradasi) hanya jika regresi linear terbukti tidak memadai.

Akui bahwa fuel load, traffic, mode mesin, dan konfigurasi kendaraan tidak sepenuhnya diketahui.

## 10. Race Simulation

Bangun simulator balapan sederhana sebagai environment untuk algoritma optimasi.

### Komponen

- Jumlah lap balapan.
- Base race pace pembalap dari Model B (dikonversi dari gap relatif ke detik menggunakan pace referensi event).
- Compound offset dan degradasi ban dari Bagian 9, termasuk offset per tim.
- Efek bahan bakar per lap.
- Pit stop time loss, diestimasi dari data: `in-lap + out-lap - 2 x clean lap` pada race historis di sirkuit yang sama.
- Panjang setiap stint.
- Ketersediaan compound.

Fungsi objektif:

```text
Total Race Time = Σ estimated lap time + Σ pit stop time loss
```

### Hubungan Machine Learning dan Optimasi

Base pace yang konstan menambah nilai yang sama pada setiap strategi, sehingga tidak mengubah strategi optimal. Agar hasil prediksi benar-benar memengaruhi rekomendasi strategi, simulator menggunakan karakteristik degradasi per tim atau pembalap yang diestimasi dari long run Free Practice.

Jelaskan hubungan ini secara eksplisit di laporan dan presentasi. Jika pengaruh perbedaan degradasi antartim ternyata kecil, laporkan apa adanya.

### Validasi Simulator

Sebelum dipakai GA, lakukan backtest:

- Jalankan strategi aktual pembalap (lap pit dan compound sebenarnya) di simulator.
- Bandingkan estimasi total race time dengan total race time aktual.
- Gunakan race tanpa SC, VSC, atau red flag untuk validasi utama.
- Laporkan error rata-rata dan contoh kasus yang meleset.

Hindari memasukkan hasil race aktual dari Grand Prix yang sedang diprediksi ke simulator untuk keperluan prediksi. Data tersebut hanya boleh dipakai untuk validasi.

Simulator tidak harus merepresentasikan seluruh kompleksitas Formula 1. Fokus pada simulasi strategi ban dan pit stop dalam skenario balapan kering tanpa interaksi antarmobil.

## 11. Genetic Algorithm

Gunakan Genetic Algorithm untuk mencari strategi balapan yang meminimalkan estimasi total race time.

Representasi kromosom:

- Jumlah pit stop.
- Lap pit stop.
- Urutan tyre compound.

Contoh:

- Start: Medium.
- Pit stop 1: Lap 20.
- Stint 2: Hard.
- Pit stop 2: Lap 42.
- Stint 3: Medium.

Implementasikan komponen utama Genetic Algorithm:

- Population initialization.
- Fitness function.
- Selection.
- Crossover.
- Mutation.
- Elitism.
- Termination condition.

Terapkan constraints:

- Pit stop berada dalam rentang lap yang valid.
- Urutan pit stop harus benar.
- Panjang stint minimal sejumlah lap tertentu (dokumentasikan nilainya).
- Total panjang stint harus sesuai jumlah lap balapan.
- Race kering wajib menggunakan minimal dua compound kering yang berbeda.
- Jumlah pit stop tidak melebihi batas yang ditentukan pengguna.
- Ketersediaan set ban disederhanakan dan didokumentasikan (misalnya semua set dianggap baru).

Tentukan cara menangani strategi yang melanggar constraint (repair atau penalti) dan jelaskan alasannya.

Dokumentasikan nilai population size, mutation rate, crossover rate, jumlah generasi, dan random seed.

Implementasikan Genetic Algorithm sendiri dengan kode yang mudah dipahami mahasiswa, bukan sekadar memanggil library optimasi tanpa menjelaskan mekanismenya.

## 12. Optimization Evaluation

Bandingkan Genetic Algorithm dengan:

- Fixed one-stop strategy.
- Fixed two-stop strategy.
- Random search dengan jumlah evaluasi fitness yang sama dengan GA.
- Exhaustive search.

Ruang pencarian strategi 1–2 pit stop dengan tiga compound hanya puluhan ribu kombinasi, sehingga exhaustive search dapat dijalankan. Gunakan hasilnya sebagai solusi optimal acuan dan ukur **optimality gap** Genetic Algorithm terhadapnya. Untuk 3 pit stop, laporkan apakah exhaustive search masih layak dari sisi waktu komputasi.

Gunakan simulator, constraints, dan fungsi objektif yang sama untuk setiap metode.

Evaluasi berdasarkan:

- Estimated total race time.
- Improvement terhadap baseline.
- Optimality gap terhadap exhaustive search.
- Computation time dan jumlah evaluasi fitness.
- Convergence curve.
- Konsistensi hasil pada beberapa random seed.

Laporkan jika Genetic Algorithm tidak lebih baik daripada metode sederhana.

Jangan mengklaim strategi hasil optimasi pasti lebih cepat dalam balapan nyata. Hasil optimasi berlaku berdasarkan asumsi simulator.

## 13. Streamlit Application

Bangun aplikasi interaktif sebagai demonstrasi sistem AI. Aplikasi membaca data dan model yang sudah diproses, bukan mengunduh data FastF1 saat dijalankan.

### Page 1 — Race Weekend Overview

- Pilihan musim dan Grand Prix.
- Informasi sirkuit.
- Ringkasan FP1, FP2, dan FP3.

### Page 2 — Pace Prediction

- Prediksi qualifying pace.
- Prediksi race pace.
- Predicted driver ranking dibandingkan baseline practice pace.
- Visualisasi perbandingan performa.

### Page 3 — Strategy Optimization

Input:

- Driver.
- Circuit.
- Starting tyre.
- Available compounds.
- Pit stop time loss.
- Maximum number of pit stops.
- Parameter simulasi (misalnya koefisien koreksi bahan bakar).

Output:

- Recommended pit stop laps.
- Recommended tyre sequence.
- Estimated total race time.
- Perbandingan strategi alternatif.
- Tyre degradation visualization.
- Genetic Algorithm convergence curve.

### Page 4 — Model Evaluation

- Hasil evaluasi machine learning.
- Hasil validasi simulator.
- Hasil evaluasi Genetic Algorithm.
- Penjelasan keterbatasan sistem.

## 14. Repository Structure

Gunakan struktur yang modular dan mudah dipelajari.

```text
f1-race-strategy-optimization/
├── data/
│   ├── raw/          # cache FastF1, tidak di-commit
│   ├── interim/
│   └── processed/
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_data_preparation.ipynb
│   ├── 03_pace_prediction.ipynb
│   ├── 04_tyre_degradation.ipynb
│   └── 05_strategy_optimization.ipynb
├── src/
│   ├── data_collection.py
│   ├── preprocessing.py
│   ├── feature_engineering.py
│   ├── tyre_model.py
│   ├── race_simulator.py
│   └── genetic_algorithm.py
├── models/
├── app.py
├── requirements.txt
├── README.md
├── PLAN.md
└── .gitignore
```

Struktur tersebut bersifat rancangan awal. Sesuaikan dengan kebutuhan dan hindari pemisahan file yang tidak diperlukan.

Letakkan logika utama di `src/` agar dapat diuji lewat script Python tanpa kernel Jupyter. Notebook memanggil fungsi dari `src/` dan berfokus pada penjelasan serta visualisasi.

## 15. Notebook Writing Style

Gunakan pola penulisan notebook yang edukatif, terstruktur, dan mudah dibaca.

- Awali notebook dengan tujuan dan penjelasan singkat.
- Gunakan Markdown cell sebelum code cell.
- Setiap bagian memiliki tujuan yang jelas.
- Hindari code cell yang terlalu panjang.
- Berikan interpretasi setelah visualisasi atau hasil eksperimen.
- Jangan menampilkan output yang berulang dan tidak penting.
- Gunakan fungsi untuk proses yang digunakan berulang kali.
- Hindari abstraksi kode yang berlebihan.
- Pastikan notebook dapat dijalankan secara berurutan.
- Akhiri notebook dengan kesimpulan.

Prioritaskan keterbacaan bagi mahasiswa dan dosen.

## 16. Execution Roadmap

Kerjakan proyek secara bertahap. Setiap fase memiliki checkpoint yang harus terpenuhi sebelum lanjut.

| Phase | Kegiatan | Checkpoint |
|---|---|---|
| 1 | Data feasibility (PoC 3 GP 2025) | Laporan kelengkapan data selesai dan compound tersedia untuk sebagian besar lap |
| 2 | Pengumpulan penuh 2022–2025 | Dataset per lap tersimpan dan jumlah event aktual dilaporkan |
| 3 | Data cleaning dan feature engineering | Aturan cleaning dan missing data terdokumentasi |
| 4 | Pace prediction | Model dan baseline dievaluasi pada test set 2025 |
| 5 | Tyre degradation estimation | Koefisien degradasi per compound masuk akal (positif) |
| 6 | Race simulation | Backtest simulator dilaporkan |
| 7 | Genetic Algorithm | GA berjalan dan memenuhi semua constraint |
| 8 | Optimization evaluation | Optimality gap terhadap exhaustive search dilaporkan |
| 9 | Streamlit development | Aplikasi berjalan dari data yang sudah diproses |
| 10 | Documentation and presentation | README, laporan, dan slide selesai |

### Minimum Viable Project

MVP adalah alur lengkap pada data minimal:

1. Data FastF1 untuk satu musim training dan satu musim test.
2. Model B (race pace) dengan baseline.
3. Model degradasi linear per compound.
4. Simulator yang sudah di-backtest.
5. GA yang dibandingkan dengan exhaustive search.

Model A, eksperimen sesi Free Practice, offset degradasi per tim, dan Streamlit dikerjakan setelah MVP berjalan.

Jangan langsung mengimplementasikan seluruh proyek sekaligus. Pastikan setiap fase menghasilkan output yang valid sebelum melanjutkan ke fase berikutnya.

## 17. Known Risks and Limitations

- Label compound SOFT/MEDIUM/HARD bersifat relatif per event, sehingga perbandingan antarsirkuit tidak sepenuhnya setara.
- Fuel load tidak diketahui dan hanya dikoreksi dengan asumsi.
- Program run di Free Practice (fuel load, mode mesin, setup) berbeda antartim dan tidak terlihat dalam data.
- Simulator tidak memodelkan traffic, overtaking, undercut/overcut, atau safety car.
- Data training 2022–2023 relatif sedikit untuk model seperti XGBoost.
- Performa tim berubah antarmusim, sehingga pola dari 2022 belum tentu berlaku di 2025.

## 18. Final Deliverables

- Dataset yang dibangun dan didokumentasikan, termasuk laporan kelengkapan data.
- Jupyter Notebook yang terstruktur.
- Model prediksi qualifying pace dan race pace.
- Tyre degradation model beserta asumsi koreksi bahan bakar.
- Race simulator beserta hasil backtest.
- Genetic Algorithm.
- Hasil perbandingan strategi, termasuk optimality gap.
- Aplikasi Streamlit.
- README dan dokumentasi metodologi.
- Draft materi presentasi.

## Initial Instruction

Sebelum menulis kode implementasi, lakukan audit terhadap data FastF1 untuk tiga Grand Prix proof of concept: ketersediaan kolom, kelengkapan compound dan tyre life, kebutuhan fitur, batasan penelitian, dan kelayakan simulator.

Buat implementation plan yang realistis. Identifikasi potensi masalah metodologi dan ketergantungan antarkomponen.

Prioritaskan pembangunan Minimum Viable Project terlebih dahulu. Jangan mengembangkan fitur tambahan sebelum sistem prediksi dan optimasi utama terbukti dapat bekerja.
