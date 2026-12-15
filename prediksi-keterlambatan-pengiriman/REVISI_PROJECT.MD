# Instruksi Revisi Proyek Akhir Kecerdasan Buatan

## 1. Konteks Proyek

Saya sedang mengembangkan proyek akhir mata kuliah Kecerdasan Buatan dengan judul:

**Prediksi Risiko Keterlambatan Pengiriman Pesanan E-Commerce Menggunakan Perbandingan Algoritma Random Forest dan XGBoost.**

Repository:
https://github.com/LuqmanSyah/project-kecerdasan-buatan

Direktori proyek:
`prediksi-keterlambatan-pengiriman/`

Dataset:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Proyek ini sudah memiliki notebook utama, feature engineering, pelatihan dan evaluasi model, aplikasi Streamlit, serta dokumentasi.

Namun, terdapat beberapa masukan dari anggota kelompok dan hasil code review yang perlu ditindaklanjuti:

- Notebook utama terlalu panjang dan kompleks.
- Penulisan kode, khususnya import library, dapat diringkas.
- Distribusi kelas tepat waktu dan terlambat sangat tidak seimbang.
- Perlu eksperimen dengan jumlah kelas yang seimbang.
- Relevansi beberapa fitur terhadap target prediksi perlu diuji.
- Performa model pada chronological split masih rendah.
- Terdapat beberapa potensi masalah metodologi yang perlu diperiksa.

Tujuan revisi bukan mengejar akurasi setinggi mungkin, melainkan menghasilkan proyek yang ringkas, mudah dipahami, reproducible, dan valid secara metodologis.

## 2. Peran dan Tanggung Jawab

Bertindaklah sebagai Machine Learning Engineer, Data Scientist, sekaligus code reviewer yang membantu mahasiswa mengembangkan proyek akhir.

Lakukan analisis terhadap proyek yang sudah ada sebelum melakukan perubahan. Jangan membangun ulang seluruh proyek dari awal apabila implementasi sebelumnya masih dapat digunakan.

Jangan membuat kode terlalu kompleks untuk tingkat proyek akhir mata kuliah. Utamakan readability, kesederhanaan, konsistensi, dan kemudahan menjelaskan kode saat presentasi.

Kerjakan perubahan secara langsung, jalankan pengujian yang diperlukan, dan dokumentasikan hasil aktual.

## 3. Pelajari Referensi Gaya Penulisan Notebook

**Bagian ini merupakan ketentuan penting.**

Sebelum membuat atau merevisi notebook, pelajari notebook proyek sebelumnya yang berada di direktori:

`klasifikasi-email-spam/`

Notebook tersebut merupakan referensi utama gaya penulisan karena sebelumnya saya membuatnya dengan mengikuti pola penulisan notebook dosen saya.

Analisis hal-hal berikut:

- Struktur dan urutan Markdown cell.
- Penamaan judul dan subjudul.
- Pembagian kode ke dalam setiap cell.
- Panjang dan kompleksitas code cell.
- Gaya penulisan import library.
- Penggunaan komentar.
- Penamaan variabel.
- Cara menampilkan dataset.
- Cara menampilkan visualisasi.
- Cara melakukan training dan evaluasi model.
- Cara menuliskan interpretasi hasil.

Terapkan pola tersebut secara konsisten pada notebook proyek prediksi keterlambatan pengiriman.

Jangan menyalin logika klasifikasi email spam ke proyek ini. Gunakan notebook tersebut hanya sebagai referensi gaya penulisan, struktur, dan keterbacaan.

Apabila notebook referensi tidak ditemukan, laporkan keterbatasan tersebut dan gunakan prinsip penulisan berikut sebagai alternatif.

## 4. Standar Penulisan Notebook

Gunakan gaya notebook pembelajaran mahasiswa yang sederhana, natural, terstruktur, dan mudah dibaca.

### Ketentuan umum

- Gunakan bahasa Indonesia untuk penjelasan Markdown.
- Gunakan istilah teknis bahasa Inggris apabila lebih lazim digunakan.
- Gunakan penamaan variabel yang konsisten dengan proyek sebelumnya.
- Setiap cell memiliki satu tujuan yang jelas.
- Pisahkan tahapan utama menggunakan Markdown heading.
- Hindari satu cell yang berisi terlalu banyak proses berbeda.
- Hindari memecah setiap baris kode menjadi cell tersendiri.
- Hindari komentar yang menjelaskan kode yang sudah jelas.
- Hindari penjelasan teori yang terlalu panjang.
- Hindari pengulangan kode dan visualisasi yang tidak diperlukan.
- Hindari penggunaan class, decorator, dan abstraksi kompleks apabila tidak diperlukan.
- Gunakan fungsi sederhana untuk proses yang berulang.
- Jangan menyembunyikan seluruh proses Machine Learning ke dalam modul Python sehingga notebook sulit dipahami.

Notebook harus dapat dibaca secara berurutan dari atas ke bawah seperti materi praktikum dosen.

### Penulisan import library

Gabungkan import yang berasal dari modul yang sama.

Contoh yang tidak diinginkan:

```python
from sklearn.metrics import accuracy_score
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score
```

Contoh yang diinginkan:

```python
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, average_precision_score,
    confusion_matrix, classification_report
)
```

Gunakan satu baris apabila masih cukup pendek.

```python
from sklearn.model_selection import train_test_split, StratifiedKFold
```

Hapus library yang tidak digunakan dan hindari import berulang pada cell yang berbeda.

### Prinsip keterbacaan

Jangan mengejar jumlah baris atau cell sesedikit mungkin dengan mengorbankan keterbacaan.

Lebih baik menggunakan kode sederhana yang mudah dijelaskan mahasiswa daripada kode singkat tetapi terlalu kompleks.

## 5. Audit Proyek yang Sudah Ada

Sebelum melakukan revisi, periksa:

- Notebook utama.
- Notebook klasifikasi email spam sebagai referensi.
- `fitur.py`.
- `train.py`.
- `app.py`.
- `requirements.txt`.
- `README.md`.
- File evaluasi model.
- Model dan artefak pendukung.
- Struktur dataset yang digunakan.

Identifikasi:

1. Kode yang redundan.
2. Import yang tidak digunakan.
3. Tahapan yang dapat disederhanakan.
4. Visualisasi yang berulang.
5. Potensi data leakage.
6. Ketidaksesuaian preprocessing training dan inference.
7. Fitur yang kurang relevan.
8. Permasalahan pembagian dataset.
9. Ketidaksesuaian hasil eksperimen dengan dokumentasi.

Periksa kondisi aktual repository. Jangan menganggap semua temuan review sebelumnya masih berlaku apabila kode sudah diperbarui.

Pertahankan notebook dan hasil eksperimen awal melalui Git history. Jangan menghapus perubahan pengguna yang tidak berkaitan dengan tugas ini.

## 6. Pisahkan Notebook Berdasarkan Tujuan

Jangan memasukkan seluruh eksperimen ke dalam satu notebook yang sangat panjang.

Gunakan tiga notebook dengan tanggung jawab yang berbeda.

### Notebook 1 — Penelitian Utama

`Prediksi_Keterlambatan_Pengiriman_RF_XGBoost.ipynb`

Notebook utama menjadi alur penelitian inti yang akan digunakan saat presentasi.

Struktur yang disarankan:

1. Pendahuluan.
2. Import Library.
3. Load Dataset.
4. Exploratory Data Analysis.
5. Data Preprocessing.
6. Feature Engineering.
7. Pembagian Dataset.
8. Training Random Forest.
9. Training XGBoost.
10. Evaluasi dan Perbandingan Model.
11. Analisis Hasil.
12. Kesimpulan.

Sederhanakan notebook utama dengan mengurangi eksperimen berulang, visualisasi yang kurang penting, dan penjelasan yang terlalu panjang.

Pertahankan proses yang diperlukan untuk memahami penelitian dari dataset mentah hingga hasil evaluasi model.

Notebook utama harus menampilkan konfigurasi final yang dipilih berdasarkan eksperimen pendukung, bukan seluruh proses pencarian konfigurasi.

### Notebook 2 — Eksperimen Class Balancing

`Eksperimen_Class_Balancing.ipynb`

Notebook ini dibuat untuk menindaklanjuti masukan anggota kelompok mengenai ketidakseimbangan jumlah data tepat waktu dan terlambat.

Fokus pada pengaruh metode penanganan class imbalance terhadap performa Random Forest dan XGBoost.

### Notebook 3 — Eksperimen Feature Selection

`Eksperimen_Feature_Selection.ipynb`

Notebook ini dibuat untuk menguji apakah fitur yang digunakan benar-benar membantu model memprediksi keterlambatan.

Fokus pada analisis relevansi fitur, ablation study, dan kemampuan generalisasi model berdasarkan waktu.

Sesuaikan penamaan file apabila proyek sebelumnya memiliki konvensi penamaan yang berbeda.

Jangan membuat notebook tambahan lain kecuali benar-benar diperlukan.

## 7. Eksperimen Class Balancing

Dataset sebelumnya memiliki distribusi kelas sekitar:

- Tepat waktu: 93,2%.
- Terlambat: 6,8%.

Verifikasi kembali jumlah dan distribusi kelas berdasarkan dataset aktual.

Bandingkan konfigurasi berikut:

| Algoritma | Metode penanganan imbalance |
|---|---|
| Random Forest | Tanpa balancing |
| Random Forest | Class Weighting |
| Random Forest | Random Undersampling |
| Random Forest | Random Oversampling |
| XGBoost | Tanpa balancing |
| XGBoost | Class Weighting |
| XGBoost | Random Undersampling |
| XGBoost | Random Oversampling |

Random Undersampling dengan rasio 1:1 wajib diuji karena merupakan masukan langsung dari anggota kelompok.

Random Oversampling juga digunakan sebagai pembanding agar dapat mengetahui dampak pengurangan data mayoritas dibandingkan penambahan data minoritas.

SMOTE atau SMOTENC bersifat opsional. Jangan menambahkannya apabila membuat notebook terlalu kompleks atau tidak memberikan nilai tambahan yang jelas.

### Ketentuan eksperimen

- Gunakan dataset sumber dan definisi target yang sama.
- Gunakan fitur yang sama untuk seluruh eksperimen balancing.
- Gunakan pembagian data yang sama.
- Gunakan random seed yang konsisten.
- Gunakan hyperparameter dasar yang konsisten dalam setiap algoritma agar pengaruh balancing dapat dibandingkan.
- Jangan menggunakan class weighting bersamaan dengan resampling dalam eksperimen utama.
- Lakukan balancing hanya pada data training.
- Pertahankan distribusi asli pada validation dan testing.
- Apabila menggunakan cross-validation, lakukan resampling di dalam setiap training fold.
- Jangan menggunakan testing set untuk menentukan threshold atau memilih konfigurasi terbaik.

Urutan yang benar:

Dataset asli → Train/Validation/Test Split → Balancing Training Data → Training Model → Validation → Evaluasi Akhir.

Tampilkan distribusi kelas sebelum dan sesudah balancing serta jumlah data yang dipertahankan atau ditambahkan.

### Metrik evaluasi

Gunakan:

- Accuracy.
- Precision.
- Recall.
- F1-score.
- ROC-AUC.
- Average Precision (AP).
- Confusion Matrix.

Jadikan F1-score kelas terlambat dan Average Precision sebagai metrik utama dalam pembahasan.

Tambahkan DummyClassifier sebagai baseline untuk menunjukkan apakah model benar-benar memiliki kemampuan prediksi dibandingkan pendekatan sederhana.

Gunakan satu tabel perbandingan hasil seluruh eksperimen.

Tidak perlu menampilkan classification report dan grafik terpisah untuk setiap eksperimen apabila hasilnya sudah dapat dirangkum dalam tabel.

Jelaskan apakah balancing benar-benar meningkatkan performa, menurunkan performa, atau hanya mengubah trade-off antara Precision dan Recall.

Jangan mengasumsikan bahwa distribusi kelas 50:50 pasti memberikan hasil terbaik.

## 8. Eksperimen Feature Selection dan Ablation Study

Terdapat masukan bahwa fitur pada dataset kurang relevan dan hasil prediksi mungkin bersifat terlalu acak.

Jangan langsung menerima atau menolak asumsi tersebut. Uji menggunakan eksperimen yang terukur.

### Analisis fitur

Periksa relevansi fitur seperti:

- Jarak pengiriman.
- Estimasi durasi pengiriman.
- Berat produk.
- Volume produk.
- Jumlah barang.
- Biaya pengiriman.
- Rasio biaya pengiriman.
- Lokasi penjual dan pembeli.
- Riwayat keterlambatan penjual.
- Volume pesanan historis.
- Harga produk.
- Metode pembayaran.
- Jumlah cicilan.
- Bulan pembelian.
- Hari pembelian.
- Batas waktu pengiriman penjual.

Sesuaikan daftar tersebut dengan fitur aktual yang digunakan proyek.

Gunakan Permutation Importance pada validation set untuk mengetahui kontribusi fitur terhadap performa model.

Jangan menyimpulkan bahwa sebuah fitur menyebabkan keterlambatan hanya berdasarkan feature importance. Interpretasikan sebagai kontribusi prediktif, bukan hubungan sebab-akibat.

### Ablation study

Bandingkan beberapa konfigurasi berikut:

| Eksperimen | Konfigurasi |
|---|---|
| A | Seluruh fitur yang valid |
| B | Tanpa fitur pembayaran |
| C | Tanpa fitur harga produk |
| D | Tanpa fitur bulan pembelian |
| E | Tanpa fitur volume pesanan historis |
| F | Tanpa fitur riwayat penjual |
| G | Hanya fitur yang relevan dengan proses logistik |

Periksa juga konfigurasi tanpa `shipping_limit_date` atau fitur turunannya apabila waktu ketersediaan informasi tersebut belum dapat dipastikan.

Gunakan metode balancing yang dipilih dari eksperimen sebelumnya berdasarkan validation set.

Tidak perlu menjalankan seluruh kombinasi metode balancing dan subset fitur karena akan menambah kompleksitas tanpa manfaat yang jelas.

Gunakan pembagian dataset, random seed, dan prosedur evaluasi yang konsisten.

Tentukan subset fitur yang memberikan keseimbangan terbaik antara performa, jumlah fitur, validitas informasi, dan kemudahan implementasi aplikasi.

Jangan membuang fitur hanya karena secara intuitif terlihat tidak relevan. Gunakan hasil eksperimen sebagai dasar keputusan.

## 9. Perbaiki Metodologi Evaluasi

### Random split

Pertahankan random split sebagai pembanding dengan penelitian sebelumnya.

Gunakan stratified split agar distribusi kelas tetap terjaga.

Namun, jangan menjadikan random split sebagai satu-satunya bukti bahwa model mampu memprediksi pesanan pada masa mendatang.

### Chronological split

Karena proyek memprediksi risiko keterlambatan pesanan, evaluasi berdasarkan urutan waktu lebih merepresentasikan skenario penggunaan nyata.

Gunakan chronological split yang independen dari random split.

Contoh pembagian:

- 60% periode awal: Training.
- 20% periode berikutnya: Validation.
- 20% periode terakhir: Testing.

Proporsi dapat disesuaikan apabila distribusi kelas dan jumlah data tidak memadai. Dokumentasikan alasan penyesuaian.

Ketentuan:

- Urutkan data berdasarkan waktu pembelian.
- Hitung class weight hanya dari training set yang bersangkutan.
- Lakukan tuning hyperparameter dan threshold menggunakan training serta validation set.
- Jangan menggunakan threshold hasil random split untuk chronological split.
- Jangan menggunakan parameter hasil tuning yang memanfaatkan data dari periode testing.
- Pastikan label pesanan training sudah diketahui sebelum cutoff pelatihan.
- Pastikan hasil pengiriman pada masa mendatang tidak digunakan sebagai fitur historis.
- Pastikan preprocessing yang mempelajari statistik data hanya di-fit pada training set.

Gunakan chronological validation sebagai dasar utama untuk memilih konfigurasi model yang ditujukan untuk aplikasi.

Jangan memilih model, balancing, threshold, atau subset fitur berdasarkan hasil testing. Gunakan testing set sebagai evaluasi akhir setelah konfigurasi dikunci.

Karena testing set proyek sebelumnya sudah pernah digunakan, jelaskan bahwa pengujian ulang menggunakan periode yang sama merupakan evaluasi retrospektif, bukan holdout baru yang sepenuhnya independen.

Analisis perubahan distribusi target dan performa model antarperiode.

Apabila performa chronological split tetap rendah setelah revisi, laporkan hasil tersebut secara jujur. Jangan melakukan manipulasi data atau pemilihan split hanya untuk mendapatkan metrik yang tinggi.

## 10. Periksa Potensi Data Leakage

Tetapkan secara eksplisit kapan prediksi dilakukan, misalnya pada saat checkout.

Seluruh fitur harus merupakan informasi yang tersedia pada waktu prediksi tersebut.

Periksa:

- Tanggal pengiriman aktual.
- Tanggal pesanan diterima.
- Durasi pengiriman aktual.
- Skor ulasan pelanggan.
- Status akhir pesanan.
- Tanggal persetujuan pembayaran.
- `shipping_limit_date`.
- Riwayat keterlambatan penjual.
- Volume pesanan historis.
- Fitur agregasi berdasarkan waktu.

Tanggal pengiriman aktual boleh digunakan untuk membentuk target, tetapi tidak boleh menjadi input prediksi.

Pastikan fitur riwayat keterlambatan penjual hanya menggunakan pesanan yang hasil pengirimannya sudah diketahui sebelum waktu prediksi.

Apabila riwayat diperbarui menggunakan hasil pesanan dari periode testing, jelaskan bahwa evaluasi menyimulasikan sistem dengan pembaruan riwayat secara dinamis dan pastikan urutan ketersediaan informasinya benar.

Jangan menganggap sebuah fitur valid hanya karena terdapat dalam dataset.

## 11. Perbaikan Feature Engineering

Periksa implementasi feature engineering pada proyek sebelumnya.

Beberapa hal yang perlu diperhatikan:

- Pastikan satu baris dataset merepresentasikan satu pesanan.
- Hindari duplikasi akibat penggabungan beberapa tabel.
- Periksa missing value dan nilai yang tidak masuk akal.
- Jangan mengubah seluruh missing value berat atau volume menjadi nol tanpa alasan yang jelas.
- Periksa apakah `jumlah_metode_bayar` menghitung jumlah metode unik atau jumlah catatan pembayaran.
- Pastikan perhitungan jarak konsisten antara training dan aplikasi.
- Pertahankan smoothing riwayat penjual apabila implementasinya valid.
- Jangan menambahkan fitur baru hanya untuk memperbanyak jumlah fitur.
- Dokumentasikan fitur yang dibuat, dihapus, atau diperbaiki beserta alasannya.

Prioritaskan kualitas fitur dibandingkan kuantitas fitur.

## 12. Pemilihan Model Final

Setelah eksperimen selesai, tentukan konfigurasi final berdasarkan hasil validation yang telah ditetapkan.

Pertimbangkan:

- F1-score.
- Average Precision.
- Recall kelas terlambat.
- Precision kelas terlambat.
- Stabilitas performa berdasarkan waktu.
- Ukuran model.
- Waktu training.
- Kecepatan inference.
- Kemudahan implementasi aplikasi.

Jangan otomatis memilih XGBoost hanya karena merupakan algoritma yang lebih kompleks.

Random Forest juga dapat menjadi model final apabila memberikan hasil yang lebih baik dan layak diimplementasikan.

Jangan mengejar accuracy tinggi pada dataset yang tidak seimbang.

Apabila model memiliki skor prediksi yang belum dikalibrasi, gunakan istilah skor risiko, bukan probabilitas keterlambatan yang dianggap akurat secara absolut.

## 13. Sinkronisasi Aplikasi Streamlit

Setelah model final ditentukan, periksa dan sesuaikan:

- `app.py`.
- `train.py`.
- `fitur.py`.
- File model.
- File metrik.
- File referensi fitur.
- `requirements.txt`.

Pastikan model yang digunakan aplikasi merupakan konfigurasi yang memang dipilih berdasarkan eksperimen.

Pastikan fitur pada aplikasi dan training memiliki:

- Nama yang sama.
- Urutan yang sesuai.
- Tipe data yang sama.
- Definisi yang sama.
- Perhitungan yang konsisten.

Periksa perbedaan perhitungan jarak berdasarkan kode pos dan titik tengah wilayah.

Apabila aplikasi belum dapat menghitung jarak dengan metode yang sama seperti training, gunakan input manual atau pendekatan lain yang konsisten dan dokumentasikan keterbatasannya.

Berikan peringatan bahwa model dilatih menggunakan data historis e-commerce Brasil periode 2016–2018 dan bukan model operasional untuk marketplace Indonesia saat ini.

Pertahankan aplikasi yang sederhana.

Jangan melakukan redesign besar-besaran pada antarmuka apabila tidak diperlukan.

SHAP, explainable AI tambahan, dan fitur visual lainnya bersifat opsional. Prioritaskan validitas model dan konsistensi aplikasi terlebih dahulu.

## 14. Pembaruan Dokumentasi

Perbarui README sesuai hasil akhir eksperimen.

Dokumentasikan secara ringkas:

- Latar belakang proyek.
- Dataset yang digunakan.
- Struktur repository.
- Algoritma yang dibandingkan.
- Tahapan preprocessing.
- Metode class balancing.
- Eksperimen feature selection.
- Model dan konfigurasi final.
- Hasil evaluasi random split.
- Hasil evaluasi chronological split.
- Keterbatasan model.
- Cara menjalankan notebook.
- Cara melakukan training ulang.
- Cara menjalankan aplikasi.

Jangan menampilkan metrik eksperimen lama sebagai hasil final apabila model telah diperbarui.

Jangan menuliskan hasil yang belum benar-benar diperoleh dari eksekusi eksperimen.

## 15. Validasi Hasil Pengerjaan

Sebelum menyatakan tugas selesai, pastikan:

- [ ] Notebook referensi klasifikasi email spam sudah dipelajari apabila tersedia.
- [ ] Gaya penulisan notebook mengikuti referensi tersebut.
- [ ] Notebook utama lebih ringkas dan mudah dibaca.
- [ ] Import library sudah dirapikan.
- [ ] Tidak terdapat kode atau visualisasi berulang yang tidak diperlukan.
- [ ] Notebook eksperimen balancing tersedia.
- [ ] Random Undersampling dengan rasio 1:1 sudah diuji.
- [ ] Random Oversampling sudah diuji.
- [ ] Class Weighting sudah diuji.
- [ ] Random Forest dan XGBoost dibandingkan secara adil.
- [ ] Balancing hanya diterapkan pada training set.
- [ ] DummyClassifier tersedia sebagai baseline.
- [ ] Eksperimen feature selection dan ablation study tersedia.
- [ ] Potensi data leakage telah diperiksa.
- [ ] Evaluasi chronological split telah diperbaiki.
- [ ] Threshold tidak ditentukan menggunakan testing set.
- [ ] Pemilihan model dan fitur tidak menggunakan testing set.
- [ ] Seluruh notebook dapat dijalankan dari awal sampai akhir.
- [ ] Hasil eksperimen berasal dari eksekusi aktual.
- [ ] Model final konsisten dengan aplikasi Streamlit.
- [ ] Aplikasi dapat dijalankan tanpa error.
- [ ] README dan file metrik sudah diperbarui.
- [ ] Keterbatasan penelitian dijelaskan secara jujur.

Apabila dataset atau dependency tidak tersedia, jelaskan kendalanya secara eksplisit. Jangan membuat output notebook, metrik evaluasi, atau klaim keberhasilan pengujian secara fiktif.

## 16. Output Akhir yang Diharapkan

Hasil akhir berupa:

1. Notebook utama yang sudah disederhanakan.
2. Notebook eksperimen Class Balancing.
3. Notebook eksperimen Feature Selection.
4. Source code pendukung yang sudah disesuaikan.
5. Model final berdasarkan hasil eksperimen.
6. Aplikasi Streamlit yang konsisten dengan model final.
7. README yang sudah diperbarui.
8. Ringkasan perubahan dan hasil eksperimen.

Pada akhir pengerjaan, berikan laporan singkat yang mencakup:

- File yang dibuat atau dimodifikasi.
- Masalah yang ditemukan.
- Perbaikan yang dilakukan.
- Perbandingan hasil sebelum dan sesudah revisi apabila tersedia.
- Hasil eksperimen balancing.
- Hasil eksperimen feature selection.
- Alasan pemilihan model final.
- Keterbatasan yang masih ada.
- Pengujian yang berhasil dan yang belum dapat dilakukan.

Jangan melakukan commit atau push ke remote repository tanpa persetujuan saya.

## 17. Prinsip Utama

Ingat bahwa proyek ini merupakan proyek akhir mata kuliah Kecerdasan Buatan, bukan penelitian tesis atau sistem Machine Learning berskala industri.

Prioritaskan:

**Readability > Complexity**

**Valid Methodology > High Accuracy**

**Relevant Features > More Features**

**Reproducibility > Impressive Claims**

**Simple Implementation > Overengineering**

Buatlah proyek yang benar-benar dapat dipahami, dijelaskan, dan dipertanggungjawabkan oleh mahasiswa saat presentasi.

Mulai dengan membaca notebook referensi klasifikasi email spam dan mengaudit proyek saat ini. Setelah itu, lakukan revisi, jalankan eksperimen, evaluasi hasil, dan sinkronkan seluruh komponen proyek.
