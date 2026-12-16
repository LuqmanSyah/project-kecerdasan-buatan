# Evaluasi Generalisasi Model Naive Bayes dan Support Vector Machine dalam Deteksi Spam Berbahasa Indonesia Menggunakan TF-IDF

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/LuqmanSyah/project-kecerdasan-buatan/blob/main/klasifikasi-email-spam/Klasifikasi_Email_Spam_NB_SVM.ipynb)

Project akhir mata kuliah Kecerdasan Buatan. Kami membandingkan **Multinomial Naive Bayes** dan **SVM linear** dengan fitur **TF-IDF** untuk memisahkan email berbahasa Indonesia menjadi **spam** atau **ham** (email biasa). Setelah itu, kedua model diuji pada **SMS Indonesia asli** untuk melihat seberapa baik model bekerja di luar data latihnya.

## Ringkasan cepat

| Pertanyaan | Jawaban singkat |
|---|---|
| Data apa yang dipakai? | 2.620 email berbahasa Indonesia berlabel spam/ham dari Kaggle. Email ini merupakan terjemahan korpus Enron. |
| Metode apa saja? | Multinomial Naive Bayes dan SVM linear, dengan fitur TF-IDF. |
| Hasil di data email | Naive Bayes (`alpha = 0.05`): accuracy 0,9924 (4 salah dari 524 email). SVM (`C = 10`): accuracy 0,9828. |
| Hasil di SMS Indonesia asli | Tanpa dilatih ulang, accuracy turun ke 0,6760 (NB) dan 0,5604 (SVM). |
| Kenapa turun? | Bukan karena pesan pendek. Saat dilatih langsung dengan SMS, accuracy kembali ke 0,9343 (NB) dan 0,9632 (SVM). Penyebab utamanya adalah data latih. |
| Hasil akhirnya apa? | Notebook eksperimen dan aplikasi demo Streamlit. |

## Daftar isi

1. [Identitas](#1-identitas)
2. [Latar belakang, rumusan masalah, dan tujuan](#2-latar-belakang-rumusan-masalah-dan-tujuan)
3. [Konsep dasar](#3-konsep-dasar)
4. [Dataset](#4-dataset)
5. [Prapemrosesan](#5-prapemrosesan)
6. [Struktur repo](#6-struktur-repo)
7. [Cara menjalankan](#7-cara-menjalankan)
8. [Alur eksperimen](#8-alur-eksperimen)
9. [Hasil](#9-hasil)
10. [Kesimpulan](#10-kesimpulan)
11. [Keterbatasan](#11-keterbatasan)
12. [Referensi](#12-referensi)

---

## 1. Identitas

| Item | Isi |
|---|---|
| Mata kuliah | Kecerdasan Buatan |
| Dosen pengampu | Dr. Rahmat Budiarsa, S.Kom. |
| Anggota | Ilham Firmansyah (20240801102), Luqman Syahreno (20240801016), Dafa Rafi Nur Wansyah (20240801157), Muhammad Aditya (20240801234), Christopher Tupen (20240801049) |

## 2. Latar belakang, rumusan masalah, dan tujuan

**Latar belakang.** Email spam (promosi, penipuan, obat ilegal) bercampur dengan email penting. Memilahnya secara manual memakan waktu dan berisiko membuat orang membuka tautan berbahaya.

**Rumusan masalah.**

1. Bagaimana kinerja Multinomial Naive Bayes dan SVM linear dengan TF-IDF dalam mengklasifikasikan email spam berbahasa Indonesia?
2. Seberapa baik kedua model bekerja pada SMS Indonesia asli tanpa dilatih ulang?
3. Apa penyebab utama penurunan kinerja: panjang pesan atau data latih?

**Tujuan.** Membangun dan membandingkan kedua model, lalu menguji kemampuan generalisasinya di luar data latih.

## 3. Konsep dasar

- **TF-IDF** mengubah teks menjadi angka. Kata yang sering muncul di satu pesan tetapi jarang muncul di pesan lain mendapat bobot tinggi.
- **Multinomial Naive Bayes** menghitung peluang setiap kata muncul di spam atau ham. Parameter `alpha` mengatur penghalusan peluang.
- **SVM linear** mencari garis pemisah dengan margin terlebar antara spam dan ham. Parameter `C` mengatur toleransi kesalahan.
- **Metrik**: *accuracy* (persentase tebakan benar), *precision* (dari yang ditandai spam, berapa yang benar spam), *recall* (dari semua spam, berapa yang tertangkap), dan *F1* (gabungan precision dan recall). Kelas spam menjadi kelas positif.
- **Generalisasi**: kemampuan model bekerja pada data yang berbeda dari data latihnya.

## 4. Dataset

**Data utama:** [Indonesian Email Spam](https://www.kaggle.com/datasets/gevabriel/indonesian-email-spam) (Kaggle, Gevabriel), dengan kolom `Kategori` (spam/ham) dan `Pesan`.

| | Jumlah |
|---|---|
| Data awal | 2.636 |
| Setelah buang duplikat | 2.620 (1.368 spam, 1.252 ham) |
| Training / testing (80:20, stratified) | 2.096 / 524 |

**Data uji generalisasi:** [Dataset SMS Spam Bahasa Indonesia](https://raw.githubusercontent.com/nadyatyandra/IndonesianSMSSpamDetector/main/dataset/dataset_sms_spam_v1.csv) karya Rahmi & Wibisono (2016). Setelah duplikat dibuang, tersisa 1.142 SMS: 568 normal (ham) dan 574 spam (335 penipuan, 239 promo). Dataset ini tidak disimpan di repo. Aplikasi mengunduhnya sekali, lalu menyimpan salinan lokal di `data/` (diabaikan git).

## 5. Prapemrosesan

1. **Buang duplikat** *sebelum* split, supaya tidak terjadi kebocoran data.
2. **Case folding**, lalu hapus URL, alamat email, angka, dan tanda baca.
3. **Stopword removal** dengan 809 stopword dari Sastrawi.
4. **Stemming** (Sastrawi) hanya diuji sebagai eksperimen. Model final tidak memakai stemming.
5. **TF-IDF** (`min_df=2`, `max_df=0.95`, `sublinear_tf=True`) di-fit hanya pada data training dan menghasilkan 9.488 fitur.

## 6. Struktur repo

```
klasifikasi-email-spam/
├── Klasifikasi_Email_Spam_NB_SVM.ipynb   # notebook eksperimen utama
├── app.py                                # aplikasi demo Streamlit
├── train.py                              # melatih ulang dan menyimpan model final
├── evaluasi_sms.py                       # uji model final pada SMS Indonesia asli
├── preprocessing.py                      # fungsi prapemrosesan (dipakai app.py dan train.py)
├── models/                               # model .pkl, metrik.json, metrik_sms.json
├── data/                                 # salinan lokal dataset SMS (dibuat otomatis, tidak masuk git)
├── images/                               # grafik untuk README
├── NASKAH_PRESENTASI.md, NASKAH_NOTEBOOK.md
├── Presentasi_Klasifikasi_Email_Spam.pptx
└── requirements.txt
```

## 7. Cara menjalankan

### 7.1 Notebook

Klik badge **Open in Colab** di atas, lalu pilih *Runtime → Run all*. Dataset diunduh otomatis lewat `kagglehub`. Proses stemming memakan waktu beberapa menit.

### 7.2 Aplikasi demo

Sudah diuji dengan Python 3.12. Model sudah tersedia di [models/](models/), jadi aplikasi bisa langsung dijalankan.

```bash
git clone https://github.com/LuqmanSyah/project-kecerdasan-buatan.git
cd project-kecerdasan-buatan/klasifikasi-email-spam
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi menampilkan prediksi kedua model secara berdampingan, probabilitas spam (NB), skor keputusan (SVM), dan kata yang paling berpengaruh. Tab **📱 Uji data asli (SMS)** menampilkan hasil uji SMS beserta contoh SMS acak. Dataset SMS diunduh saat tab itu pertama kali dibuka, lalu disimpan di `data/dataset_sms_spam_v1.csv`, sehingga saat dijalankan berikutnya aplikasi tidak perlu internet. Untuk memakai file CSV lain, isi variabel `SMS_DATASET_PATH` dengan path file tersebut.

![Tampilan aplikasi demo](images/demo_app.png)

### 7.3 Melatih ulang dan menghitung ulang metrik

```bash
python train.py          # model final: tanpa stemming, unigram, alpha=0.05, C=10
python evaluasi_sms.py   # hasil disimpan di models/metrik_sms.json
```

## 8. Alur eksperimen

```mermaid
flowchart TD
    A["Dataset email<br/>2.636 pesan"] --> B["Buang duplikat<br/>2.620 pesan"]
    B --> C["Prapemrosesan<br/>bersihkan teks + stopword"]
    C --> D["Split 80:20<br/>2.096 latih, 524 uji"]
    D --> E["TF-IDF<br/>9.488 fitur"]
    E --> F["Naive Bayes dan SVM linear"]
    F --> G["5-fold CV + tuning<br/>alpha dan C"]
    G --> H["Evaluasi di data uji email"]
    H --> I["Uji generalisasi<br/>1.142 SMS Indonesia asli"]
    I --> J["Uji penyebab<br/>email dipotong + latih dengan SMS"]
```

## 9. Hasil

### 9.1 Data testing email (524 email)

| Model | Parameter | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|
| Multinomial NB | alpha = 1.0 | 0,9885 | 0,9891 | 0,9891 | 0,9891 |
| Multinomial NB (tuning) | alpha = 0.05 | **0,9924** | **0,9927** | 0,9927 | **0,9927** |
| SVM linear | C = 1 | 0,9866 | 0,9785 | **0,9964** | 0,9873 |
| SVM linear (tuning) | C = 10 | 0,9828 | 0,9715 | **0,9964** | 0,9838 |

Pada 5-fold cross-validation, F1 rata-rata adalah 0,9864 ± 0,0047 (NB) dan 0,9873 ± 0,0052 (SVM). Selisihnya masih di dalam standar deviasi, jadi kedua model praktis setara pada data email. Stemming dan bigram tidak menaikkan skor terbaik.

![Confusion matrix](images/confusion_matrix.png)

<p>
  <img src="images/tuning_alpha_nb.png" alt="Tuning alpha Naive Bayes" width="49%">
  <img src="images/tuning_c_svm.png" alt="Tuning C SVM" width="49%">
</p>

### 9.2 Kata yang paling berpengaruh

![Kata paling berpengaruh](images/kata_berpengaruh.png)

Kata khas spam masuk akal (*viagra*, *gratis*, *klik*, *obat*, *uang*). Kata khas ham justru didominasi nama orang dan perusahaan dari korpus Enron (*enron*, *vince*, *kaminski*).

### 9.3 Uji generalisasi dan penyebabnya

| Skenario | Accuracy NB | Accuracy SVM |
|---|---|---|
| Data testing email | 0,9924 | 0,9828 |
| SMS Indonesia asli, tanpa latih ulang | 0,6760 | 0,5604 |
| Email testing dipotong menjadi 10 kata | 0,9408 | 0,9256 |
| Dilatih langsung dengan SMS (5-fold CV) | 0,9343 ± 0,0146 | 0,9632 ± 0,0137 |

- Pada SMS, spam tetap tertangkap (recall 0,9042 untuk NB dan 0,9617 untuk SVM), tetapi 315 (NB) dan 480 (SVM) dari 568 SMS normal ikut ditandai spam.
- Email yang dipotong menjadi 10 kata masih mencapai accuracy di atas 0,92, jadi pesan yang pendek bukan penyebab utama.
- Saat dilatih dengan SMS, kedua metode mencapai 93–96%. Metodenya mampu; yang membatasi adalah data latih.

![Tab uji data asli (SMS)](images/demo_uji_sms.png)

## 10. Kesimpulan

1. **Kinerja di email (rumusan masalah 1).** Naive Bayes dengan `alpha = 0.05` memberi hasil terbaik di data testing (F1 0,9927, 4 salah dari 524 email). Namun pada cross-validation, selisihnya dengan SVM masih di dalam standar deviasi.
2. **Generalisasi (rumusan masalah 2).** Pada SMS Indonesia asli, accuracy turun dari 0,99 menjadi 0,6760 (NB) dan 0,5604 (SVM). Penurunan ini terutama disebabkan oleh banyaknya SMS normal yang ditandai spam.
3. **Penyebab (rumusan masalah 3).** Panjang pesan hanya menjelaskan sebagian kecil penurunan. Penyebab utamanya adalah data latih berupa email terjemahan Enron yang tidak mewakili pesan Indonesia asli. Temuan kata ham yang didominasi nama Enron sejalan dengan hal ini.

**Saran:** latih ulang model dengan data berbahasa Indonesia asli sebelum dipakai untuk pesan sungguhan, dan tambahkan normalisasi kata gaul atau singkatan untuk pesan pendek.

## 11. Keterbatasan

1. Dataset email merupakan terjemahan email Enron, bukan email Indonesia asli.
2. Uji SMS mencampur dua perbedaan sekaligus: email dibanding SMS, dan teks terjemahan dibanding teks asli. Uji pemotongan dan uji in-domain hanya memisahkan keduanya secara sebagian.
3. Dugaan bias nama Enron belum diuji langsung, misalnya dengan menghapus nama-nama tersebut lalu melatih ulang model.
4. Pada dataset SMS, SMS promo dihitung sebagai spam sesuai pelabelan dataset aslinya.
5. Parameter `alpha` dan `C` pada uji in-domain tidak di-tuning ulang untuk SMS.
6. Evaluasi di data email memakai satu pembagian data testing (524 email), sehingga selisih kecil antarmodel tidak bisa dianggap pasti.

## 12. Referensi

1. Gevabriel, "Indonesian Email Spam," Kaggle. https://www.kaggle.com/datasets/gevabriel/indonesian-email-spam
2. Rahmi & Wibisono (2016), "Dataset SMS Spam Bahasa Indonesia." https://raw.githubusercontent.com/nadyatyandra/IndonesianSMSSpamDetector/main/dataset/dataset_sms_spam_v1.csv
3. Library: scikit-learn, PySastrawi, pandas, NumPy, Matplotlib, Streamlit, Altair, kagglehub.
