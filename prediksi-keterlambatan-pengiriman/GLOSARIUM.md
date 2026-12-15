# Glosarium

Glosarium ini membantu pembaca README, naskah presentasi, dan demo yang baru mengenal analisis data. Cari istilah berdasarkan topiknya atau sesuai ejaan yang muncul di dokumen dan aplikasi.

## Data dan e-commerce

**Baris barang**. Catatan satu barang di dalam pesanan. Satu pesanan bisa muncul di beberapa baris barang, termasuk ketika pembeli membeli dari beberapa penjual.

**Black Friday**. Periode promosi belanja yang berlangsung pada akhir November. Naskah presentasi menyebutnya saat membahas lonjakan keterlambatan pada bulan tersebut.

**Checkout**. Saat pembeli menyelesaikan pemesanan. Model memberi skor dengan memakai informasi yang tersedia ketika pesanan dibuat.

**Data historis**. Catatan kejadian pada masa lalu. Proyek memakai transaksi Brasil yang sudah tercatat untuk melatih dan menguji model.

**Data mentah**. Catatan awal sebelum dipilih, dibersihkan, atau digabungkan. Data mentah Olist menyimpan pesanan, barang, dan pembayaran di tabel terpisah.

**Dataset**. Kumpulan data yang dipakai untuk analisis. Dataset Olist terdiri dari beberapa tabel, sedangkan dataset fitur proyek merangkum setiap pesanan dalam satu baris.

**Datetime**. Bentuk data tanggal dan jam yang dipahami program sehingga waktu bisa diurutkan dan dihitung selisihnya. Lihat juga Timestamp.

**Delivered**. Status yang berarti pesanan sudah sampai ke pembeli. Proyek hanya memberi label pada pesanan berstatus ini yang mempunyai tanggal sampai dan tanggal estimasi lengkap.

**E-commerce (comércio eletrônico)**. Jual beli melalui internet. Pesanan di proyek ini berasal dari transaksi e-commerce di Brasil.

**Estimasi tiba**. Tanggal kedatangan yang dijanjikan saat checkout. Tanggal ini dibandingkan dengan tanggal sampai untuk menentukan apakah pesanan terlambat.

**ID (identitas), order_id**. Kode yang mengidentifikasi suatu catatan. Di proyek ini, `order_id` menghubungkan catatan barang dan pembayaran dengan pesanan yang sama.

**Indeks**. Penanda yang dipakai program untuk merujuk ke baris tabel. Berkas dataset menyimpan identitas pesanan dan menghilangkan kolom nomor baris buatan program.

**Kategori produk**. Kelompok jenis barang di katalog. Pada tahap pembuatan data, nilai `unknown` menandakan terjemahan kategori yang kosong.

**Kelas**. Kelompok hasil yang dapat diprediksi model. Proyek memakai kelas positif untuk pesanan terlambat dan kelas negatif untuk pesanan tepat waktu.

**Label**. Hasil yang benar-benar tercatat dan dipakai untuk melatih atau menilai model. Nilainya 1 jika tanggal sampai lewat dari tanggal estimasi dan 0 jika pesanan tiba lebih awal atau pada hari yang dijanjikan.

**Marketplace**. Pasar daring yang mempertemukan banyak penjual dan pembeli. Barang dalam pesanan yang sama dapat berasal dari penjual berbeda.

**Metadata**. Keterangan yang menyertai data. Tanggal checkout, estimasi, dan kedatangan disimpan sebagai kolom keterangan waktu, sementara input model diambil dari daftar fitur terpilih.

**Noise (gangguan dalam data)**. Variasi atau ketidakpastian yang menyulitkan model menemukan pola yang stabil. Pesanan yang terlambat sedikit bisa sulit dibedakan dari pesanan tepat waktu hanya dari informasi checkout.

**not_defined**. Nilai pengganti untuk metode pembayaran ketika catatan pembayarannya kosong. Artinya metode tersebut tidak tercatat.

**Olist (Brazilian E-Commerce Public Dataset by Olist)**. Olist adalah perusahaan Brasil yang menerbitkan kumpulan data transaksi yang dipakai proyek ini. Dataset publik tersebut memuat antara lain pesanan, barang, pembeli, penjual, dan pembayaran.

**order_approved_at**. Kolom waktu persetujuan pembayaran. Proyek memakainya untuk memeriksa kapan batas kirim kemungkinan ditetapkan.

**Pembayaran, metode pembayaran, dan cicilan**. Metode adalah cara pembeli membayar, sedangkan cicilan adalah pembagian pembayaran menjadi beberapa angsuran. Dataset fitur merangkum metode dari catatan pembayaran bernilai terbesar, jumlah metode berbeda, dan jumlah cicilan maksimum.

**Penjual utama**. Penjual dari barang termahal dalam pesanan. Lokasinya menjadi salah satu fitur, sementara fitur jarak diambil dari penjual yang paling jauh dari pembeli.

**R$ (real Brasil)**. Lambang mata uang Brasil. Aplikasi memakai R$ untuk ongkos kirim.

**Selisih hari**. Perbedaan antara tanggal sampai dan tanggal estimasi dalam hari kalender. Nilai positif berarti pesanan tiba setelah estimasi.

**shipping_limit_date**. Kolom yang mencatat tenggat penjual menyerahkan barang kepada kurir. Proyek menemukan bahwa waktu penetapannya kemungkinan mengikuti persetujuan pembayaran.

**Target**. Hasil yang ingin dipelajari model. Target utama ialah apakah pesanan terlambat.

**Target alternatif**. Hasil lain yang diuji, seperti pesanan yang tiba lebih dari 3 atau 7 hari setelah estimasi, atau selisih hari kedatangan terhadap estimasi.

**Timestamp**. Catatan tanggal dan jam suatu kejadian, misalnya waktu checkout, persetujuan pembayaran, atau pesanan sampai.

**Ulasan (review)**. Penilaian atau komentar pembeli mengenai pesanannya. Ulasan bisa baru muncul setelah checkout, sehingga proyek mengeluarkannya dari input model.

## Menyiapkan data dan fitur

**Agregasi (ringkasan data), agregasi waktu**. Menggabungkan beberapa catatan menjadi satu nilai, misalnya menjumlahkan ongkir semua barang dalam satu pesanan. Agregasi waktu merangkum catatan dalam rentang tertentu, misalnya volume pesanan sebelum checkout.

**Batas kirim (batas_kirim_hari)**. Fitur yang mengukur waktu dari checkout hingga tenggat kirim paling awal di antara barang dalam pesanan. Ketersediaannya saat checkout diragukan sehingga fitur ini tidak dipakai pada model aplikasi.

**Beda negara bagian (beda_negara_bagian)**. Penanda bahwa setidaknya ada satu penjual di negara bagian yang berbeda dari pembeli.

**Berat total (berat_total_kg)**. Berat seluruh barang dalam pesanan dalam kilogram. Jika berat semua barang kosong, totalnya juga dibiarkan kosong saat pembuatan dataset.

**Bulan**. Bulan saat pembelian tercatat. Eksperimen mengujinya sebagai salah satu fitur penanda periode.

**Data preprocessing (prapemrosesan data)**. Menyiapkan data agar dapat dibaca model, misalnya mengisi nilai kosong dan mengubah nama negara bagian menjadi angka. Aturan untuk mengolah masukan model utama dipelajari dari data training.

**Durasi kirim dan selisih estimasi terhadap durasi rute**. Durasi kirim adalah lama dari checkout sampai pesanan diterima. Fitur selisih membandingkan waktu yang dijanjikan dengan rata-rata durasi untuk rute yang sama.

**Encoding (pengodean), encoder**. Encoding mengubah bentuk data agar dapat dipakai model. Encoder adalah bagian yang melakukan perubahan itu, misalnya mengubah nama negara bagian menjadi kolom penanda.

**Estimasi pengiriman yang dijanjikan (estimasi_hari)**. Selisih hari antara tanggal pembelian dan tanggal estimasi tiba. Di aplikasi, istilah ini muncul sebagai estimasi pengiriman yang dijanjikan.

**Feature engineering (rekayasa fitur)**. Menyiapkan masukan model dari catatan yang ada. Contohnya menghitung jarak dari koordinat dan merangkum barang menjadi satu baris per pesanan.

**Feature extraction (pembentukan fitur baru)**. Membuat masukan baru dari fitur yang sudah ada. Proyek menguji komponen PCA, kepadatan barang, dan ringkasan riwayat rute.

**Feature selection (pemilihan fitur)**. Menentukan fitur yang akan dipakai. Proyek membandingkan beberapa kelompok masukan untuk melihat mana yang membantu pada periode baru.

**FeatureUnion**. Alat yang menyatukan keluaran dari beberapa langkah pengolahan fitur. Eksperimen memakainya untuk menambahkan komponen PCA ke fitur logistik.

**Fitur (feature), input**. Informasi yang masuk ke model untuk membuat prediksi, seperti jarak dan ongkir. Fitur kandidat adalah masukan yang dipertimbangkan dalam eksperimen.

**Fitur fisik**. Masukan yang diturunkan dari ukuran barang atau pengiriman, seperti kepadatan barang, ongkir per kilogram, dan ongkir per kilometer.

**Fitur kategori**. Masukan berbentuk kelompok atau nama, seperti negara bagian pembeli. Lihat juga One-hot encoding.

**Fitur logistik**. Masukan tentang barang, biaya, lokasi, dan waktu yang dijanjikan untuk pengiriman. Model akhir menggunakan kelompok ini karena nilainya bisa diperoleh saat checkout.

**Fitur numerik**. Masukan berupa angka yang menunjukkan ukuran atau jumlah, seperti berat total dan jumlah penjual. Proyek juga menyimpan penanda beda negara bagian sebagai angka.

**Fitur penanda periode**. Masukan yang membantu model mengenali asal periode transaksi, seperti bulan atau volume pesanan terakhir. Masukan semacam ini dapat membantu pada split acak ketika periode yang sama tercampur.

**Fitur produk**. Masukan yang berasal dari isi atau katalog barang, seperti kategori, berat, dan volume.

**Fitur rute**. Masukan hasil rangkuman pengiriman pada pasangan negara bagian penjual dan pembeli. Contohnya rata-rata durasi, selisih terhadap estimasi, dan proporsi terlambat untuk pesanan yang sudah tiba sebelum checkout.

**Fitur turunan**. Informasi baru yang dihitung dari kolom yang sudah ada. Ongkir per kilometer, misalnya, memakai ongkir dan jarak.

**FITUR_FINAL dan FITUR_TERPILIH**. Nama daftar masukan yang dipakai dalam notebook. Keduanya menunjuk ke fitur logistik Skenario G dalam eksperimen terkait.

**Flag periode ramai**. Penanda bahwa checkout jatuh dalam masa belanja ramai, misalnya Black Friday. Eksperimen pembentukan fitur membahas penanda ini sebagai kemungkinan masukan.

**Frekuensi kategori**. Jumlah kemunculan suatu kategori pada data yang dipakai untuk mempelajari encoding. Kategori yang jarang muncul dapat digabungkan, sesuai pengaturan `min_frequency`.

**Imputasi median**. Mengisi nilai kosong dengan nilai tengah yang dipelajari dari data training. Proyek memakai cara ini untuk fitur ukuran atau jumlah, misalnya ketika berat total tidak tersedia.

**jarak_km**. Jarak garis lurus dari pembeli ke penjual terjauh dalam pesanan, dalam kilometer. Lihat juga Haversine.

**Jumlah barang (jumlah_barang)**. Banyaknya baris barang dalam pesanan.

**Jumlah penjual (jumlah_penjual)**. Banyaknya penjual berbeda dalam satu pesanan. Beberapa barang dari penjual yang sama tetap dihitung sebagai satu penjual.

**Kepadatan barang**. Perbandingan berat barang terhadap volumenya. Nilainya menunjukkan berat barang untuk setiap satuan ruang yang ditempatinya.

**Komponen PCA**. Masukan baru yang dibentuk dari gabungan fitur yang sudah diolah. Komponen awal merangkum variasi paling besar menurut cara kerja PCA.

**log1p (np.log1p)**. Transformasi logaritma yang tetap dapat dipakai saat nilai awalnya nol. Pada Logistic Regression, transformasi ini merapatkan nilai sangat besar pada jarak, berat, volume, dan ongkir.

**Median**. Nilai tengah setelah data diurutkan, atau rata-rata dari dua nilai tengah jika jumlah datanya genap. Proyek memakai median untuk mengisi nilai kosong dan memperkirakan lokasi.

**merge_asof**. Cara mencocokkan catatan dengan kejadian terdekat berdasarkan waktu. Di proyek ini, setiap checkout mengambil riwayat penjual yang terakhir diketahui sebelum checkout tersebut.

**Negara bagian pembeli (negara_bagian_pembeli)**. Wilayah dari alamat pembeli. Model memperlakukannya sebagai fitur kategori.

**Negara bagian penjual (negara_bagian_penjual)**. Wilayah dari alamat penjual utama, yaitu penjual barang termahal dalam pesanan.

**Nilai kosong**. Nilai yang tidak tercatat, misalnya ketika berat barang tidak tersedia. Lihat juga Imputasi median.

**Normalisasi tanggal**. Menyeragamkan catatan waktu ke tingkat tanggal dengan mengabaikan jam. Pesanan yang tiba pada tanggal estimasi tetap dianggap tepat waktu.

**One-hot encoding**. Mengubah kategori menjadi kolom penanda. Misalnya, kolom untuk São Paulo menyala saat negara bagiannya São Paulo dan mati untuk kategori lain.

**Ongkir per kg dan ongkir per km**. Ukuran ongkos kirim untuk setiap kilogram berat atau kilometer jarak. Keduanya diuji sebagai fitur turunan.

**Ongkir total (ongkir_total)**. Jumlah biaya pengiriman semua barang dalam pesanan. Aplikasi meminta nilai ini dalam real Brasil.

**PCA (Principal Component Analysis, analisis komponen utama)**. Teknik yang menggabungkan fitur menjadi komponen, dengan urutan berdasarkan banyaknya variasi data yang dirangkum. Proyek menguji komponen untuk mengganti atau menambah fitur asli.

**Pembatasan nilai (clipping)**. Menahan nilai agar berada antara batas bawah dan batas atas. Eksperimen regresi membatasi target selisih hari sebelum melatih model.

**Penskalaan**. Mengubah skala angka agar fitur dengan satuan berbeda bisa diolah secara lebih sebanding. Proyek mencobanya pada Logistic Regression dan sebelum PCA.

**Pipeline (rangkaian langkah)**. Susunan tahap yang dijalankan berurutan, dari menyiapkan masukan hingga memberi skor lewat model. Pipeline menerapkan aturan imputasi dan encoding yang sama pada data berikutnya.

**Preprocessor**. Bagian dari pipeline yang menyiapkan data sebelum dikirim ke model. Contohnya tahap imputasi dan one-hot encoding.

**Rasio**. Perbandingan satu nilai dengan nilai lain, misalnya ongkir terhadap harga barang.

**Rasio keterlambatan**. Bagian dari semua pesanan yang tiba terlambat dalam suatu kelompok, misalnya pada riwayat penjual atau rute.

**Rasio ongkir**. Perbandingan ongkir total terhadap harga barang dalam satu pesanan. Rasio ini menunjukkan besar ongkir dibandingkan nilai barang.

**Rata-rata global, rata-rata kumulatif**. Rata-rata global merangkum seluruh kelompok yang menjadi acuan, misalnya semua rute. Rata-rata kumulatif diperbarui ketika catatan baru masuk, sehingga hanya catatan yang sudah tersedia saat itu yang ikut dihitung.

**Riwayat penjual**. Catatan jumlah pesanan penjual utama yang sudah tiba dan bagian yang terlambat. Riwayat untuk suatu checkout hanya mencakup kedatangan yang sudah tercatat sebelum checkout tersebut.

**Riwayat rute**. Ringkasan pengiriman sebelumnya antara negara bagian penjual dan pembeli. Nilainya diperbarui saat pesanan sampai.

**searchsorted**. Alat yang mencari posisi batas pada daftar terurut. Eksperimen fitur rute memakainya untuk menemukan catatan kedatangan yang sudah tersedia sebelum checkout.

**Sebaran menceng (skewed)**. Sebaran yang memiliki ekor lebih panjang di salah satu sisi. Pada contoh ongkir, sejumlah nilai yang jauh lebih besar daripada kebanyakan pesanan dapat membuat sebaran menceng ke kanan.

**Smoothing (penghalusan)**. Menarik ringkasan dari riwayat pendek mendekati nilai acuan agar beberapa kejadian pertama tidak terlalu menentukan hasil. Proyek menggunakannya antara lain pada rasio keterlambatan penjual.

**Standardisasi**. Penskalaan yang membuat fitur berpusat di rata-ratanya sendiri dan mengukur nilainya dalam satuan simpangan baku. Eksperimen melakukan langkah ini sebelum PCA.

**String**. Nilai yang dibaca program sebagai teks, seperti singkatan negara bagian. CatBoost dapat menerima teks negara bagian sebagai fitur kategori.

**Transformasi**. Perubahan bentuk atau skala data. Median atau kategori yang dipelajari pada training dipakai kembali ketika validation dan testing ditransformasi.

**Varians dan varians kumulatif**. Varians mengukur seberapa tersebar nilai dari rata-ratanya. Dalam PCA, varians kumulatif menunjukkan bagian variasi awal yang dirangkum oleh komponen yang dipertahankan.

**Volume pesanan 7 hari (volume_pesanan_7_hari)**. Jumlah pembelian selama tujuh hari sebelum checkout. Pembelian dengan timestamp yang sama dengan checkout dikecualikan.

**Volume total (volume_total_liter)**. Jumlah volume barang berdasarkan dimensi yang tercatat, dalam liter. Ukuran ini menunjukkan banyaknya ruang yang ditempati barang.

**Waktu beli**. Waktu ketika pesanan dibuat. Proyek mengambil bulan, hari dalam minggu, dan jam dari catatan ini sebagai kandidat fitur.

## Model dan cara belajar

**Algoritma**. Urutan langkah yang dipakai program untuk menyelesaikan suatu tugas. Random Forest dan XGBoost menggunakan langkah berbeda untuk membangun dan menggabungkan pohon keputusan.

**Bagging**. Cara melatih beberapa model pada sampel yang diambil terpisah dari data training, lalu menggabungkan hasilnya. Random Forest memakai cara ini untuk membuat prediksi dari banyak pohon.

**Boosting**. Cara membangun model secara bertahap. Setiap pohon baru membantu memperbaiki kesalahan yang masih tersisa dari gabungan pohon sebelumnya.

**CatBoost**. Model berbasis boosting yang dapat mengolah fitur kategori secara langsung. Dalam eksperimen, nama negara bagian diberikan sebagai teks.

**Daun (leaf)**. Bagian akhir pohon keputusan setelah suatu pesanan melewati serangkaian pertanyaan. Pesanan yang jatuh di daun yang sama mendapat keluaran yang sama dari pohon tersebut.

**Dummy most_frequent**. Model pembanding yang selalu memilih kelas yang paling sering muncul pada training. Di proyek ini kelas itu adalah tepat waktu.

**Dummy stratified**. Model pembanding yang menebak kelas secara acak mengikuti proporsi kelas pada training. Peluang tebakannya mengikuti frekuensi kelas tanpa melihat ciri tiap pesanan.

**DummyClassifier**. Alat untuk membuat model pembanding yang mengikuti aturan tebakan sederhana. `most_frequent` dan `stratified` adalah dua strategi yang dipakai proyek.

**Fit (.fit)**. Menjalankan langkah belajar pada data. Pipeline di-fit pada training untuk mempelajari aturan pengolahan data dan melatih model.

**Kecerdasan buatan (AI, artificial intelligence)**. Bidang yang membuat program mampu melakukan tugas seperti menemukan pola dan memberi prediksi. Proyek ini menggunakan pembelajaran mesin untuk memberi skor keterlambatan.

**Kedalaman pohon**. Banyaknya langkah percabangan pada jalur terpanjang hingga mencapai daun. Pohon dangkal membatasi jumlah keputusan berurutan yang dapat diambil.

**Klasifikasi**. Tugas mengelompokkan pesanan ke dalam kategori seperti tepat waktu atau berpotensi terlambat. Model bisa lebih dulu memberi skor, lalu menggunakan threshold untuk memilih kelas.

**Koefisien**. Angka yang dipelajari Logistic Regression untuk setiap masukan. Tanda dan besar koefisien menunjukkan arah dan besar pengaruh fitur pada perhitungan skor ketika fitur lain tetap.

**LightGBM**. Model boosting yang menggabungkan pohon keputusan dan dirancang untuk pelatihan yang efisien. Proyek menguji batas jumlah daun dan batas minimum jumlah sampel per daun.

**Logistic Regression (regresi logistik)**. Model klasifikasi yang menggabungkan masukan dengan koefisien untuk menghitung skor kelas. Dalam proyek ini, model tersebut diuji sebagai pembanding untuk mendeteksi pesanan terlambat.

**Model**. Program yang mengolah masukan untuk memberi prediksi. Model utama belajar dari contoh pesanan berlabel, sedangkan model dummy hanya mengikuti aturan tebakan.

**Model berbasis pohon**. Model yang membuat keputusan melalui satu pohon atau gabungan banyak pohon. Random Forest, XGBoost, LightGBM, dan CatBoost termasuk kelompok ini.

**Model final**. Model yang dipilih dan dipakai pada aplikasi. Proyek menggunakan XGBoost dari training split waktu dengan konfigurasi dan threshold yang dipilih di validation.

**Overfitting (terlalu menyesuaikan data latih)**. Model terlalu mengikuti detail data training sehingga kinerjanya dapat turun pada pesanan baru. Membatasi kedalaman pohon atau memperbesar jumlah minimum contoh per daun bisa menahan gejala ini.

**Pembelajaran mesin (machine learning)**. Cara membuat program belajar pola dari contoh. Dalam proyek ini contoh berisi ciri pesanan dan label keterlambatannya.

**Pohon keputusan (decision tree)**. Model yang menyaring contoh lewat rangkaian pertanyaan, misalnya apakah jarak pengiriman melewati batas tertentu. Jawaban menentukan cabang yang diikuti sampai ke daun.

**Prediksi**. Keluaran model untuk pesanan yang dimasukkan. Aplikasi menampilkan kelas yang dipilih dengan membandingkan skor risiko dengan threshold.

**Random Forest (RF, hutan acak)**. Model yang melatih banyak pohon keputusan memakai sampel dan pilihan fitur yang bervariasi. Skornya dirangkum dari skor semua pohon.

**Regresi (regression)**. Tugas memperkirakan nilai berbentuk angka, misalnya selisih hari dari tanggal estimasi. Lihat juga XGBoost regresi selisih hari.

**Regularisasi (regularization)**. Pembatasan agar model tidak terlalu mengikuti detail data latih. Pada Logistic Regression, regularisasi mengendalikan besarnya koefisien.

**XGBoost (XGB, Extreme Gradient Boosting)**. Model yang membangun pohon keputusan berurutan untuk memperbaiki prediksi gabungan. Proyek memilih XGBoost klasifikasi sebagai model aplikasi.

**XGBoost regresi selisih hari**. Varian eksperimen yang menebak selisih hari antara tanggal tiba dan estimasi. Nilai yang lebih besar dipakai sebagai skor risiko keterlambatan yang lebih tinggi.

**XGB-Terlambat**. Nama pembanding dalam eksperimen target alternatif untuk XGBoost yang dilatih dengan label terlambat biasa. Eksperimen juga melatih Random Forest dan XGBoost klasifikasi dengan label keterlambatan parah.

## Parameter dan konfigurasi

**alpha**. Pengaturan kekuatan regularisasi Logistic Regression dalam eksperimen model lain.

**class_weight dan class_weight="balanced"**. Pengaturan bobot masing-masing kelas. Opsi `balanced` membuat kelas yang lebih jarang mendapat bobot lebih besar dengan melihat frekuensi kelas pada training.

**colsample_bytree**. Bagian dari fitur yang diambil secara acak untuk membangun setiap pohon XGBoost.

**depth**. Pengaturan batas kedalaman pohon pada CatBoost. Lihat juga Kedalaman pohon.

**Grid dan grid tuning**. Grid adalah daftar nilai atau kombinasi pengaturan yang dicoba. Grid tuning membandingkan hasil model dari kombinasi-kombinasi tersebut.

**Hyperparameter (pengaturan model)**. Pilihan yang ditetapkan sebelum pelatihan, misalnya batas kedalaman pohon atau jumlah pohon.

**Jumlah daun maksimum (num_leaves)**. Pengaturan batas jumlah ujung cabang pada setiap pohon LightGBM. Eksperimen menguji beberapa batas ini.

**Jumlah sampel minimum per daun (min_child_samples)**. Pengaturan LightGBM untuk membatasi banyaknya contoh pada satu daun. Pengaturan ini membantu menghindari daun yang hanya mewakili sedikit contoh.

**Konfigurasi**. Gabungan pilihan yang dipakai dalam suatu percobaan, seperti daftar fitur, metode balancing, dan hyperparameter.

**learning_rate**. Pengaturan seberapa besar kontribusi setiap pohon baru pada prediksi gabungan. Langkah yang lebih kecil membuat model memperbarui prediksi secara lebih bertahap.

**max_depth**. Batas kedalaman pohon. Pada XGBoost final, nilai 3 membatasi panjang jalur keputusan tiap pohon.

**min_child_weight**. Pengaturan XGBoost untuk membatasi bobot informasi minimum pada kelompok hasil pemisahan sebuah cabang. Makin besar nilainya, makin banyak bukti dari data yang dibutuhkan untuk membuat pemisahan.

**min_count**. Batas minimum jumlah nilai yang tercatat agar hasil penjumlahan diisi. Dalam Feature Engineering, pengaturan ini membuat berat atau volume total tetap kosong ketika nilai semua barang kosong.

**min_frequency**. Batas frekuensi untuk menentukan kategori yang dianggap jarang saat encoding. Kategori yang kemunculannya di bawah batas dapat digabungkan.

**min_samples_leaf**. Jumlah minimum contoh training yang harus berada pada setiap daun Random Forest. Nilai lebih besar mencegah pemisahan yang menyisakan kelompok sangat kecil.

**n_estimators**. Jumlah pohon yang diminta saat melatih Random Forest atau XGBoost pada konfigurasi yang dibahas proyek.

**n_jobs**. Pengaturan jumlah pekerjaan yang dijalankan secara paralel saat model belajar. Nama ini muncul pada pengaturan model yang disimpan di berkas metrik.

**param**. Nama singkat untuk nilai pengaturan yang sedang dicoba. Notebook validasi bergulir memakainya untuk mengganti `min_samples_leaf` atau `max_depth` sesuai model.

**random_state**. Nilai awal yang mengendalikan proses acak agar percobaan bisa diulang dengan pilihan acak yang sama.

**sample_weight dan model__sample_weight**. Bobot untuk setiap pesanan saat training. Dalam pipeline, `model__sample_weight` mengirim bobot tersebut ke tahap yang melatih model.

**scale_pos_weight**. Pengaturan XGBoost untuk memperbesar pengaruh contoh kelas positif saat belajar. Pada model final, nilainya berasal dari perbandingan jumlah pesanan tepat waktu dan terlambat pada training.

**subsample**. Bagian baris data latih yang diambil secara acak untuk membangun setiap pohon XGBoost.

**Tuning (penyetelan hyperparameter)**. Mencoba beberapa pengaturan model, lalu membandingkan kinerjanya. Notebook utama memakai AP pada validation sebagai dasar pemilihan.

## Pembagian data dan validasi

**Cutoff (batas waktu)**. Waktu terakhir ketika informasi masih boleh masuk ke bagian data tertentu. Pada split waktu, training hanya memasukkan pesanan yang sudah sampai sebelum validation dimulai.

**Data leakage (kebocoran data)**. Informasi yang seharusnya belum tersedia ikut dipakai untuk belajar atau memproses data. Contohnya memakai tanggal sampai sebagai input ketika model seharusnya memberi skor saat checkout.

**Distribusi kelas dan proporsi kelas**. Distribusi kelas menunjukkan pembagian pesanan ke tiap kelas. Proporsi kelas adalah bagian dari seluruh pesanan yang masuk satu kelas, misalnya bagian yang terlambat.

**Drift (pergeseran distribusi)**. Perubahan sebaran data dari waktu ke waktu. Di proyek ini, salah satu yang berubah adalah proporsi pesanan terlambat antara training, validation, dan testing.

**Evaluasi retrospektif**. Penilaian berdasarkan data masa lalu yang hasilnya sudah diketahui ketika analisis dilakukan. Di proyek ini, periode testing waktu juga pernah dipakai pada versi sebelumnya.

**Expanding window (jendela yang meluas)**. Cara memperpanjang rentang data training ketika jendela penilaian bergerak maju. Pesanan lama tetap dapat dipakai selama memenuhi cutoff.

**Holdout**. Bagian data yang disisihkan dari pelatihan dan pemilihan model untuk menilai hasil akhir. Kemandirian testing sebagai holdout baru di proyek ini terbatas karena periodenya sudah dipakai pada versi sebelumnya.

**Jendela bergulir (J1–J4)**. Rentang penilaian berurutan yang dipakai untuk menguji model pada beberapa periode. Pada setiap jendela, model dilatih kembali dengan pesanan sebelumnya yang sudah tiba.

**Jendela geser (sliding window)**. Rentang training yang bergerak mengikuti awal evaluasi dengan panjang yang tetap. Eksperimen bobot terbaru mengujinya dengan mengambil pesanan dari beberapa bulan terakhir.

**Jendela training**. Rentang waktu yang menentukan pesanan mana yang boleh dipakai untuk melatih model.

**Label yang belum tersedia**. Status keterlambatan yang masih belum bisa ditentukan untuk pesanan yang belum tiba pada waktu penilaian. Memakai hanya pesanan yang sudah tiba untuk kalibrasi dapat membuat sampelnya lebih banyak berisi pesanan tepat waktu.

**Selang waktu evaluasi**. Periode pesanan yang dinilai dengan sebuah model, misalnya satu jendela bergulir.

**Split (pembagian data)**. Pemisahan dataset menjadi bagian dengan peran berbeda, yaitu training, validation, dan testing.

**Split acak**. Pembagian setelah pesanan diacak. Pesanan dari periode yang sama dapat masuk ke bagian data yang berbeda.

**Split waktu**. Pembagian berdasarkan urutan checkout, dari pesanan lebih lama hingga pesanan lebih baru. Proyek menjadikannya evaluasi utama karena model ditujukan untuk memberi skor pada pesanan sesudah masa training.

**Stratifikasi**. Cara membagi data sambil menjaga agar proporsi tiap kelas relatif serupa antarbagiannya. Proyek menerapkannya pada split acak.

**Subset**. Bagian dari kumpulan data atau daftar fitur yang lebih besar. Contohnya, testing adalah subset pesanan dan Skenario G adalah subset fitur.

**Testing (pengujian akhir)**. Bagian data untuk mengukur kinerja setelah model, pengaturan, dan threshold dipilih.

**Training (pelatihan)**. Tahap ketika model belajar dari contoh pesanan. Istilah ini juga berarti bagian data yang dipakai untuk belajar.

**Validasi bergulir (rolling-origin, time-series CV)**. Cara mengecek hasil pada beberapa jendela waktu secara berurutan. CV berarti cross-validation atau validasi silang, dan versi ini menjaga agar data latih berasal dari masa sebelum periode yang dinilai.

**Validation (validasi)**. Bagian data untuk memilih fitur, model, pengaturan, atau threshold sebelum membuka hasil testing.

**Validation standar**. Seluruh bagian validation pada split waktu utama. Eksperimen menilainya dengan satu model yang dilatih sebelum periode tersebut, sementara validasi bergulir melatih model untuk tiap jendela.

## Ketidakseimbangan kelas dan pembobotan

**Bobot**. Angka yang menentukan besarnya pengaruh contoh saat model belajar. Bobot bisa diberikan berdasarkan kelas atau umur pesanan.

**Class balancing (penanganan ketidakseimbangan kelas)**. Cara memberi ruang lebih besar pada kelas yang jarang saat training. Proyek membandingkan perubahan bobot, pengurangan, dan penambahan contoh.

**Class weighting (pembobotan kelas)**. Memberi pengaruh yang berbeda pada contoh berdasarkan kelasnya tanpa mengubah jumlah baris training. XGBoost final memberi bobot lebih besar pada pesanan terlambat.

**Data tidak seimbang**. Keadaan ketika satu kelas jauh lebih sering muncul daripada kelas lain. Pada dataset ini, pesanan tepat waktu jauh lebih banyak.

**Half-life (waktu paruh)**. Selang usia yang membuat bobot pesanan tinggal separuh. Dengan half-life 3 bulan, contoh yang berumur 3 bulan berbobot 0,5.

**half_life_bulan, umur_hari, dan w**. Dalam eksperimen bobot terbaru, `half_life_bulan` menyatakan waktu paruh dalam bulan, `umur_hari` menyatakan usia pesanan dalam hari, dan `w` adalah bobot yang dihasilkan.

**Jumlah efektif bobot**. Perkiraan banyaknya contoh setara berbobot sama berdasarkan cara bobot tersebar. Nilainya turun jika sebagian kecil contoh membawa sebagian besar bobot, meski jumlah baris tidak berubah.

**Kelas mayoritas dan kelas minoritas**. Kelas mayoritas berisi lebih banyak contoh, sedangkan kelas minoritas berisi lebih sedikit. Pada proyek ini, kelas tepat waktu adalah mayoritas dan kelas terlambat adalah minoritas.

**Kelas positif dan kelas negatif**. Positif adalah hasil yang ingin dideteksi, yaitu terlambat. Negatif adalah hasil lainnya, yaitu tepat waktu.

**Peluruhan eksponensial**. Cara mengurangi bobot menurut umur sehingga bobot berkurang dengan perbandingan yang sama setiap kali usia bertambah selama selang yang sama. Lihat juga Half-life.

**Random Oversampling (penambahan sampel acak)**. Menambah salinan contoh dari kelas yang lebih sedikit. Proyek menyalin contoh pesanan terlambat secara acak pada training sampai perbandingan kelasnya 1:1.

**Random Undersampling (pengurangan sampel acak)**. Mengambil sebagian contoh dari kelas yang lebih banyak. Random Forest dalam notebook utama memakai lebih sedikit contoh tepat waktu agar jumlah masing-masing kelas pada training sama.

**Rasio 1:1**. Perbandingan yang menunjukkan kedua kelas berjumlah sama pada sampel untuk training.

**Recency weighting (pembobotan pesanan terbaru)**. Memberi pengaruh lebih besar pada pesanan baru saat pelatihan. Eksperimen memberi bobot yang makin kecil untuk pesanan yang makin lama.

**Sampling (pengambilan sampel), sampling berbobot**. Memilih contoh dari kumpulan data. Pada sampling berbobot, besar bobot memengaruhi peluang suatu contoh terpilih.

**Tanpa balancing, tanpa bobot**. Skenario tanpa balancing membiarkan komposisi kelas dan pengaruh tiap contoh apa adanya. Pada eksperimen pesanan terbaru, tanpa bobot berarti tanpa bobot kebaruan, sementara penanganan kelas tiap model tetap bisa digunakan.

## Mengukur kinerja

**Accuracy (akurasi)**. Bagian dari seluruh prediksi yang benar. Nilainya bisa tinggi jika model selalu memilih tepat waktu karena pesanan terlambat jarang.

**AP waktu dan AP acak**. AP waktu adalah Average Precision dari penilaian pada split waktu, sedangkan AP acak berasal dari split acak. Baseline tiap pembagian mengikuti proporsi keterlambatan pada bagian yang dinilai.

**Average Precision (AP, presisi rata-rata berbobot)**. Ukuran kemampuan model menaruh pesanan terlambat di urutan atas. AP merangkum precision di berbagai batas skor dengan memberi bobot menurut tambahan recall pada masing-masing batas.

**Baseline, baseline AP**. Patokan untuk membandingkan hasil model. Baseline AP dari skor yang sama untuk semua pesanan sama dengan proporsi terlambat pada bagian data yang dinilai. Pada testing split waktu, AP XGBoost 0,0771 dan baseline-nya 0,0349.

**Brier score (skor Brier)**. Rata-rata kesalahan kuadrat dari taksiran peluang terhadap hasil yang benar-benar terjadi. Skor yang lebih kecil menunjukkan taksiran yang lebih dekat ke hasil aktual menurut ukuran ini.

**Confusion matrix (matriks hasil klasifikasi)**. Tabel jumlah pesanan menurut prediksi dan hasil sebenarnya. Empat isinya disebut TP, FP, TN, dan FN.

**F1-score (F1, skor F1)**. Ukuran yang menggabungkan precision dan recall, dan menjadi rendah jika salah satunya rendah. Nilainya bergantung pada threshold yang dipakai.

**False Negative (FN, negatif palsu)**. Pesanan yang ternyata terlambat tetapi lolos tanpa tanda peringatan.

**False Positive (FP, positif palsu)**. Peringatan yang diberikan pada pesanan yang ternyata tepat waktu. XGBoost menghasilkan 4.056 peringatan palsu pada testing split waktu.

**Korelasi Spearman**. Ukuran kesesuaian urutan dua kelompok nilai yang berpasangan. Pada eksperimen regresi, ukurannya menunjukkan apakah urutan prediksi selisih hari mengikuti urutan selisih hari yang sebenarnya.

**Kurva precision-recall**. Grafik yang memperlihatkan bagaimana precision dan recall berubah ketika batas skor digeser. Grafik ini membantu melihat pertukaran antara peringatan yang tepat dan banyaknya pesanan terlambat yang terdeteksi.

**Kurva ROC**. Grafik yang memperlihatkan perbandingan tingkat deteksi pesanan terlambat dengan tingkat salah tandai pada pesanan tepat waktu ketika ambang skor digeser. Luas di bawahnya disebut ROC-AUC.

**Lift AP**. Perbandingan AP model dengan baseline AP pada bagian data yang sama. Nilai 1 berarti AP model sama dengan baseline.

**Log loss (kerugian logaritmik)**. Ukuran kesalahan taksiran peluang yang memberi hukuman sangat besar ketika model sangat yakin pada hasil yang salah. Nilai yang lebih kecil berarti hasil yang lebih baik menurut ukuran ini.

**MAE (Mean Absolute Error, rata-rata kesalahan absolut)**. Rata-rata besar selisih antara prediksi dan hasil sebenarnya, tanpa memperhitungkan arah kesalahan. Pada eksperimen regresi, satuannya adalah hari.

**Matriks AP dan lift, lift diagonal**. Tabel yang membandingkan hasil model dengan berbagai label pengujian. Bagian diagonal membandingkan model dengan label yang sama seperti yang dipakai untuk melatihnya.

**Metrik**. Ukuran berupa angka yang menilai salah satu sisi kinerja model. Proyek memakai beberapa metrik karena satu angka saja tidak menunjukkan semua jenis keberhasilan dan kesalahan.

**Peringkat seri**. Keadaan ketika beberapa pesanan menerima skor yang sama. Regresi isotonik dapat membuat skor yang semula berbeda menjadi seri.

**Precision (ketepatan peringatan)**. Bagian dari semua pesanan yang ditandai yang benar-benar terlambat. Pada testing split waktu, 351 dari 4.407 peringatan XGBoost mengenai pesanan yang terlambat.

**Recall (cakupan deteksi)**. Bagian dari semua pesanan yang benar-benar terlambat yang berhasil ditandai. Pada testing split waktu, XGBoost menandai 351 dari 674 pesanan terlambat.

**ROC-AUC (area under the receiver operating characteristic curve, luas di bawah kurva ROC)**. Merangkum kemampuan skor memisahkan dua kelas di berbagai threshold. Makin tinggi nilainya, makin sering pesanan terlambat mendapat skor di atas pesanan tepat waktu.

**Simpangan baku sampel**. Ukuran seberapa jauh hasil dalam sampel menyebar dari rata-rata. Eksperimen memakainya untuk menunjukkan seberapa besar AP berubah antarkurun evaluasi.

**True Negative (TN, negatif benar)**. Pesanan yang tidak ditandai dan memang tiba tepat waktu.

**True Positive (TP, positif benar)**. Pesanan yang ditandai dan benar-benar terlambat.

## Skor, threshold, dan kalibrasi

**Berpotensi terlambat**. Label yang ditampilkan aplikasi ketika skor mencapai atau melampaui threshold. Tanda ini membantu memprioritaskan pesanan untuk diperiksa.

**Bin dan bin kuantil**. Bin adalah kelompok nilai pada grafik. Pada bin kuantil, pesanan diurutkan menurut skor lalu dibagi ke kelompok dengan jumlah yang kurang lebih sama.

**CalibratedClassifierCV**. Alat scikit-learn untuk menyesuaikan keluaran model klasifikasi agar dapat ditafsirkan sebagai perkiraan peluang. Di eksperimen, model yang sudah dilatih dapat dibekukan saat tahap penyesuaian.

**Data kalibrasi dan pasangan kalibrasi**. Data kalibrasi berisi skor dan hasil yang dipakai untuk mempelajari penyesuaian peluang. Pada pasangan bergulir, proyek mempelajari penyesuaian pada satu jendela dan menilainya pada jendela berikutnya.

**Diagram reliabilitas (reliability diagram)**. Grafik yang membandingkan rata-rata skor peluang dengan proporsi keterlambatan yang terjadi di tiap kelompok skor. Titik dekat garis diagonal menunjukkan bahwa keduanya hampir sama.

**EM (Expectation-Maximization)**. Metode yang mengulang langkah penaksiran hingga hasilnya stabil atau sampai batas percobaan. Dalam eksperimen ini, prosedur Saerens memperkirakan prior keterlambatan periode baru dari skor terkalibrasi tanpa memakai label periode tersebut.

**F1 ideal**. F1 tertinggi ketika ambang dipilih memakai hasil pada jendela yang sedang dinilai. Validasi bergulir memakainya sebagai pembanding bagi F1 dari ambang yang dibawa dari jendela sebelumnya.

**F1 maksimum**. Nilai F1 tertinggi dari sejumlah threshold yang dicoba pada data tertentu. Pada proyek ini, validation split waktu dipakai untuk mencari threshold tersebut sebelum testing.

**FrozenEstimator**. Alat scikit-learn yang mempertahankan model yang sudah di-fit saat tahap kalibrasi. Yang dipelajari pada tahap itu adalah cara menyesuaikan skor model.

**Histogram skor**. Grafik batang yang menunjukkan banyaknya skor dalam tiap rentang nilai.

**Isotonic regression (regresi isotonik)**. Cara kalibrasi yang mempelajari penyesuaian skor tanpa membalik urutannya. Beberapa skor berbeda bisa mendapat nilai baru yang sama.

**Kalibrasi skor (score calibration)**. Menyesuaikan skor supaya perkiraan peluang sesuai dengan kejadian yang diamati pada kelompok pesanan dengan skor serupa. Penyesuaian dapat meleset ketika pola atau proporsi keterlambatan berubah.

**Kalibrator**. Bagian yang mempelajari dan menerapkan penyesuaian skor menjadi perkiraan peluang. Eksperimen membandingkan beberapa kalibrator, termasuk Platt scaling.

**Konvergensi**. Keadaan ketika hasil dari langkah hitung yang diulang mulai stabil. Pada EM, perubahan perkiraan prior antarulangan menjadi kecil.

**Koreksi bobot kelas**. Penyesuaian skor dengan memperhitungkan pengaruh pembobotan kelas saat XGBoost dilatih. Eksperimen memakai `scale_pos_weight` untuk menyesuaikan odds.

**Kuantil**. Batas nilai yang memisahkan bagian tertentu dari data yang sudah diurutkan. Dalam strategi Top k%, batas diambil dari skor data kalibrasi.

**Odds**. Perbandingan peluang sebuah kejadian dengan peluang bahwa kejadian tersebut tidak terjadi. Eksperimen memakainya untuk menyesuaikan skor ketika proporsi terlambat diperkirakan berubah.

**Oracle (pembanding dengan informasi hasil)**. Strategi eksperimen yang memakai proporsi keterlambatan sesungguhnya pada periode evaluasi. Informasi ini tersedia setelah label periode itu lengkap.

**Penyesuaian prior (prior adjustment)**. Menyesuaikan peluang dari model ketika proporsi keterlambatan periode baru diperkirakan berbeda dari periode kalibrasi. Eksperimen membandingkan perkiraan prior dari EM dengan prior yang sudah diketahui oleh oracle.

**Platt scaling (kalibrasi Platt)**. Kalibrasi yang mempelajari hubungan berbentuk kurva S antara skor model dan peluang kejadian. Proyek mengujinya pada skor XGBoost.

**Prior (peluang awal)**. Perkiraan proporsi kelas positif pada sebuah periode sebelum ciri pesanan tertentu diperhitungkan. Di sini, prior merujuk pada proporsi pesanan terlambat.

**Probabilitas (peluang)**. Taksiran seberapa mungkin suatu kejadian berlangsung. Pada proyek ini, membaca skor sebagai peluang memerlukan kalibrasi yang memadai.

**Skor konstan**. Nilai skor yang sama untuk semua pesanan. Model dengan skor konstan tidak mengurutkan satu pesanan di atas yang lain.

**Skor risiko (skor mentah)**. Keluaran XGBoost untuk mengurutkan pesanan dari tingkat risiko lebih rendah ke lebih tinggi. Angka 84,0% di demo menunjukkan posisi pada skala risiko mentah. Penafsiran sebagai peluang memerlukan kalibrasi.

**Tepat waktu**. Pada hasil aplikasi, prediksi untuk pesanan dengan skor di bawah threshold. Pada data berlabel, artinya pesanan benar-benar tiba paling lambat pada tanggal estimasi.

**Threshold (ambang skor)**. Skor terendah yang membuat aplikasi menandai pesanan sebagai berpotensi terlambat. Ambang XGBoost final, 0,6239, dipilih dari F1 tertinggi pada validation split waktu.

**Top k% (top-k%, kelompok skor tertinggi)**. Strategi yang mengambil batas dari persentase teratas skor pada data kalibrasi. Ketika batas itu diterapkan ke periode lain, persentase yang ditandai dapat berubah.

## Eksperimen dan pembacaan hasil

**Ablation study (uji penghilangan fitur)**. Melatih ulang model setelah membuang fitur atau kelompok fitur tertentu, lalu melihat perubahan hasil. Contohnya, proyek mencoba membuang bulan atau hanya menyisakan fitur logistik.

**Aturan 0,005**. Konfigurasi baru hanya dipakai jika AP-nya naik minimal 0,005, karena kenaikan yang lebih kecil bisa saja kebetulan. Saat memilih model utama, jika selisih AP kedua model kurang dari 0,005, F1 di validation menjadi penentu.

**Eksperimen lanjutan**. Pengujian tambahan untuk melihat apakah pilihan sebelumnya bertahan atau apakah ada kandidat yang lebih baik. Contohnya validasi bergulir dan kalibrasi skor.

**Eksperimen pendukung**. Pengujian yang menentukan pengaturan notebook utama. Proyek memakai eksperimen penanganan kelas, pemilihan fitur, dan pembentukan fitur baru.

**Exploratory Data Analysis (EDA, analisis data eksploratif)**. Pemeriksaan awal data sebelum model dilatih. Proyek antara lain melihat sebaran kelas dan perubahan keterlambatan menurut bulan.

**Hubungan statistik dan sebab-akibat**. Hubungan statistik berarti dua hal tampak berkaitan dalam data. Untuk menyimpulkan sebab-akibat, perlu bukti bahwa perubahan pada satu hal menyebabkan perubahan pada hal lain.

**Kandidat aturan (Skenario I)**. Kelompok fitur yang disusun dengan aturan penghapusan berdasarkan hasil ablation study. Kelompok ini dibandingkan dengan Skenario G pada validation.

**Permutation importance (ukuran kontribusi dengan pengacakan)**. Memeriksa seberapa besar metrik berubah ketika nilai satu fitur diacak pada data penilaian, sementara model tetap sama. Hasilnya membantu melihat fitur yang dipakai model pada periode itu.

**Protokol evaluasi**. Tata cara untuk membagi data, membuat keputusan, dan mengukur hasil. Split waktu dan split acak memakai cara pembagian yang berbeda.

**Skenario fitur A–I**. Kode untuk pilihan kelompok fitur dalam eksperimen pemilihan fitur. A memakai semua kandidat, D membuang bulan, H membuang batas kirim, G hanya memakai fitur logistik, dan I adalah kandidat aturan.

**Skenario G**. Kelompok 10 fitur logistik terpilih yang bisa diperoleh saat checkout. Isinya mencakup jarak, perbedaan negara bagian, jumlah barang dan penjual, berat, volume, ongkir, estimasi hari, serta negara bagian pembeli dan penjual utama.

**Skenario P1, P2, T1, T2, T3, dan C**. Kode percobaan pembentukan fitur di lampiran README. P1 mengganti fitur logistik dengan PCA dan P2 menambah komponen PCA ke fitur logistik. T1 menambahkan fitur rute, T2 fitur fisik, T3 keduanya, dan C menambahkan PCA ke T3.

**Stabilitas threshold**. Seberapa tetap ambang skor bekerja pada periode berbeda. Eksperimen membandingkan hasil ketika ambang periode sebelumnya dipakai pada jendela berikutnya.

## Aplikasi, berkas, dan alat

**Artefak model**. Berkas yang dihasilkan oleh pelatihan dan yang dipakai kembali oleh aplikasi. Contohnya pipeline tersimpan, berkas metrik, dan tabel referensi untuk mengolah input.

**Badge Open In Colab**. Tombol pada notebook untuk membukanya di Google Colab.

**Bash**. Salah satu program untuk menjalankan perintah yang diketik. Blok perintah di README memakai penanda Bash.

**Branch main**. Cabang utama, yaitu salah satu jalur penyimpanan versi berkas di repositori. Notebook dapat mengambil salinan dataset dari cabang ini di GitHub sebagai cadangan.

**Colab (Google Colaboratory)**. Layanan untuk membuka dan menjalankan notebook di browser. Sesi Colab adalah lingkungan kerja yang aktif ketika notebook dijalankan.

**CSV (Comma-Separated Values), CSV.GZ**. CSV adalah berkas teks yang menyimpan tabel dengan nilai-nilai yang dipisahkan, umumnya memakai koma. CSV.GZ adalah berkas CSV yang dipadatkan dengan gzip supaya ukurannya lebih kecil.

**DataFrame**. Bentuk tabel dalam program, dengan baris dan kolom bernama. Proyek memakainya untuk membaca dataset dan menyiapkan input aplikasi.

**Default (nilai bawaan)**. Pengaturan atau nilai yang sudah terisi sebelum pengguna mengubahnya. Aplikasi mengambil sejumlah nilai awal dari berkas referensi.

**Dependensi dan requirements.txt**. Dependensi adalah paket program yang diperlukan agar proyek bisa dijalankan. `requirements.txt` berisi daftar paket yang perlu dipasang.

**Direktori kerja, direktori induk, dan subfolder**. Direktori adalah folder. Direktori kerja adalah folder tempat program sedang dijalankan, direktori induk berada satu tingkat di atasnya, dan subfolder berada di dalam folder lain.

**Git history (riwayat Git)**. Catatan versi berkas yang pernah disimpan. README memakai riwayat ini untuk mengambil metrik versi proyek sebelumnya.

**GitHub**. Layanan untuk menyimpan dan berbagi berkas proyek beserta riwayat versinya. Notebook dapat mengambil data dari salinan proyek di layanan ini.

**Import dan load dataset**. Import membuat alat dari sebuah paket dapat dipakai dalam program. Load dataset berarti mengambil data dari berkas atau lokasi lain agar siap diolah.

**IPYNB (.ipynb)**. Format berkas notebook. Satu berkas dapat berisi sel kode, sel Markdown, dan hasil yang pernah ditampilkan.

**Joblib**. Paket Python yang dipakai untuk menyimpan dan membuka kembali pipeline model.

**JSON (.json)**. Berkas teks yang menyimpan data dalam bentuk nama dan nilai. `metrik.json` menyimpan hasil penilaian, sedangkan `referensi.json` menyimpan nilai awal dan pilihan wilayah untuk aplikasi.

**Jupyter Notebook**. Alat untuk membuka dan menjalankan notebook. README mencantumkan cara memakainya dari komputer sendiri.

**Kaggle**. Layanan untuk menemukan dan berbagi dataset. Dataset Olist yang dipakai proyek tersedia di Kaggle.

**KaggleHub**. Paket Python yang dipakai skrip untuk mengunduh dataset dari Kaggle.

**Library (pustaka), paket**. Kumpulan alat pemrograman siap pakai yang bisa dipasang dan dipanggil dari program.

**Localhost dan port**. Localhost adalah alamat yang menunjuk ke komputer sendiri. Port adalah nomor pada alamat yang mengarahkan browser ke layanan tertentu, seperti demo Streamlit.

**Markdown (.md)**. Format teks yang memakai tanda sederhana untuk judul, daftar, dan tautan. README, glosarium, dan sel penjelasan di notebook menggunakan format ini.

**Matplotlib**. Paket Python untuk membuat grafik dari data, seperti grafik keterlambatan per bulan.

**Model operasional**. Model yang dipakai dalam kegiatan sehari-hari, misalnya untuk memantau pengiriman pada marketplace. Aplikasi proyek dibuat sebagai demo akademis.

**Notebook**. Dokumen yang menggabungkan penjelasan, langkah pengolahan, dan hasil. Notebook utama memuat alur dari pembagian data hingga penyimpanan model.

**NumPy**. Paket Python untuk mengolah kumpulan angka dan melakukan perhitungan. Proyek memakainya saat mengolah fitur numerik.

**Output (keluaran)**. Hasil yang diberikan program setelah dijalankan, misalnya grafik, tabel, atau skor risiko.

**Pandas**. Paket Python untuk membaca, menggabungkan, dan meringkas tabel data.

**Path**. Alamat yang menunjukkan lokasi berkas atau folder. `Path` juga nama alat Python yang dipakai untuk bekerja dengan alamat berkas tersebut.

**Pip**. Alat untuk memasang paket Python. README memakainya untuk memasang dependensi.

**PKL (.pkl), model_final.pkl**. Format berkas untuk menyimpan objek Python. Berkas model proyek menyimpan pipeline terlatih, nama model, daftar fitur, dan threshold.

**PPTX (.pptx)**. Format berkas presentasi yang menyimpan slide. Naskah lisan proyek mengikuti urutan slide dalam berkas ini.

**Python**. Bahasa pemrograman yang digunakan untuk mengolah data, melatih model, dan menjalankan aplikasi proyek.

**Repositori (repo)**. Tempat menyimpan berkas proyek dan riwayat perubahannya.

**Scikit-learn**. Paket Python untuk menyiapkan data, melatih model, dan menghitung metrik. Proyek menggunakannya antara lain untuk Random Forest dan one-hot encoding.

**SciPy**. Paket Python untuk perhitungan ilmiah. Eksperimen target alternatif memakainya untuk mengukur korelasi Spearman.

**Screenshot (tangkapan layar)**. Gambar yang merekam tampilan layar saat itu. README memakai tangkapan layar demo dan peta untuk mendokumentasikan contoh.

**Sel notebook**. Bagian terpisah di dalam notebook. Sel kode berisi perintah, sedangkan sel Markdown berisi penjelasan.

**Sidebar (panel samping)**. Bagian di sisi aplikasi yang menampilkan kinerja pada testing dan keterangan cakupan model.

**Skrip (script)**. Berkas yang berisi perintah untuk sebuah tugas. Di proyek ini, `train.py` melatih ulang model, `buat_peta.py` membuat peta, dan `app.py` menjalankan demo.

**Streamlit**. Paket Python untuk membuat aplikasi yang tampil di browser. Proyek memakainya untuk formulir checkout, peta, skor, dan hasil prediksi.

**Virtual environment (lingkungan Python terpisah)**. Tempat untuk memasang paket khusus proyek tanpa bercampur dengan paket proyek lain. README membuatnya dengan `venv` di folder `.venv`.

## Peta dan lokasi di aplikasi

**Bujur (longitude)**. Bagian koordinat yang menunjukkan posisi ke timur atau barat.

**Geolokasi (geolocation)**. Informasi yang menempatkan suatu lokasi pada peta. Data Olist menyediakan titik yang dipakai untuk memperkirakan posisi dari prefix kode pos.

**Google Maps**. Layanan peta yang memberi petunjuk perjalanan. Proyek memakai jarak rute mobilnya sebagai pembanding jarak garis lurus.

**Haversine**. Cara menghitung jarak terpendek di permukaan bumi antara dua koordinat dengan menganggap bumi berbentuk bola. Jarak inilah yang dipakai model.

**Jarak garis lurus**. Jarak antara perkiraan lokasi penjual dan pembeli yang mengikuti permukaan bumi secara langsung. Di peta aplikasi, garis tebal menunjukkan jarak dari penjual terjauh.

**Jarak jalan**. Panjang rute yang mengikuti jalan yang tersedia. Rute mobil Google Maps memberi contoh jarak jalan.

**Jarak manual**. Jarak garis lurus dari penjual terjauh yang diisi sendiri pada formulir. Aplikasi bisa memberi skor dari jarak ini tanpa menampilkan peta.

**Koordinat**. Pasangan lintang dan bujur untuk menempatkan sebuah titik pada peta.

**Lintang (latitude)**. Bagian koordinat yang menunjukkan posisi ke utara atau selatan dari khatulistiwa.

**Median koordinat per prefix**. Nilai tengah lintang dan nilai tengah bujur dari catatan dengan awalan kode pos yang sama. Titik ini mewakili perkiraan lokasi pembeli atau penjual.

**Median negara bagian**. Nilai tengah masing-masing koordinat pada negara bagian yang dipilih. Aplikasi memakainya saat prefix kode pos kosong atau tidak ditemukan.

**Negara bagian**. Wilayah administratif di Brasil yang dipakai untuk menyatakan lokasi pembeli atau penjual. Pilihan aplikasi juga mencakup Distrito Federal.

**Penjual terjauh**. Penjual dengan jarak garis lurus terbesar dari pembeli di antara semua penjual dalam pesanan. Jaraknya menjadi fitur `jarak_km`.

**Peta rute**. Tampilan posisi pembeli dan penjual dengan garis di antara kedua lokasi. Jalur di demo menggambarkan jarak garis lurus, sedangkan eksperimen fitur rute memakai pasangan negara bagian sebagai kelompok.

**Prefix kode pos**. Awalan yang terdiri dari 5 digit pertama kode pos Brasil. Contohnya, `01310` mewakili lokasi di São Paulo dan `65010` mewakili lokasi di São Luís, Maranhão.

**São Luís**. Kota di Maranhão yang menjadi tujuan pada contoh aplikasi SP → MA.

**São Paulo**. Nama negara bagian berkode SP sekaligus nama sebuah kota di negara bagian tersebut. Contoh SP → SP menunjukkan pengiriman di dalam kota São Paulo.

## Kode wilayah Brasil

**AC**. Singkatan untuk Acre.

**AL**. Singkatan untuk Alagoas.

**AM**. Singkatan untuk Amazonas.

**AP**. Dalam pilihan wilayah, singkatan untuk Amapá. Pada tabel hasil model, AP berarti Average Precision.

**BA**. Singkatan untuk Bahia.

**CE**. Singkatan untuk Ceará.

**DF**. Singkatan untuk Distrito Federal, wilayah yang mencakup Brasília.

**ES**. Singkatan untuk Espírito Santo.

**GO**. Singkatan untuk Goiás.

**Kode wilayah atau UF (unidade da federação)**. Singkatan wilayah administratif Brasil, yang ditampilkan pada pilihan lokasi di aplikasi. Panah pada contoh SP → MA menunjukkan arah pengiriman dari São Paulo ke Maranhão.

**MA**. Singkatan untuk Maranhão.

**MG**. Singkatan untuk Minas Gerais.

**MS**. Singkatan untuk Mato Grosso do Sul.

**MT**. Singkatan untuk Mato Grosso.

**PA**. Singkatan untuk Pará.

**PB**. Singkatan untuk Paraíba.

**PE**. Singkatan untuk Pernambuco.

**PI**. Singkatan untuk Piauí.

**PR**. Singkatan untuk Paraná.

**RJ**. Singkatan untuk Rio de Janeiro.

**RN**. Singkatan untuk Rio Grande do Norte.

**RO**. Singkatan untuk Rondônia.

**RR**. Singkatan untuk Roraima.

**RS**. Singkatan untuk Rio Grande do Sul.

**SC**. Singkatan untuk Santa Catarina.

**SE**. Singkatan untuk Sergipe.

**SP**. Singkatan untuk São Paulo.

**TO**. Singkatan untuk Tocantins.
