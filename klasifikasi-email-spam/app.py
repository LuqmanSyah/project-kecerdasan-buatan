"""Demo klasifikasi email spam bahasa Indonesia.

Jalankan:  streamlit run app.py
"""

import io
import json
import os
from http.client import HTTPException
from pathlib import Path
from urllib.request import urlopen

import altair as alt
import joblib
import numpy as np
import pandas as pd
import streamlit as st

from evaluasi_sms import JENIS_SMS, PANJANG_EMAIL, URL_SMS, muat_dataset
from preprocessing import siapkan_teks

FOLDER_MODEL = Path(__file__).parent / "models"
# Salinan lokal dataset SMS: diunduh sekali, lalu dipakai tanpa internet. Tidak masuk git.
FILE_SMS_LOKAL = Path(__file__).parent / "data" / "dataset_sms_spam_v1.csv"
NAMA_MODEL = {"naive_bayes": "Multinomial Naive Bayes", "svm": "SVM (Linear)"}
WARNA_MODEL = ["#a6293a", "#5b6b82"]
LABEL_METRIK = {"accuracy": "Accuracy", "precision": "Precision", "recall": "Recall", "f1": "F1-score"}

CONTOH_EMAIL = {
    "Contoh spam": (
        "Selamat! Anda terpilih sebagai pemenang undian berhadiah uang tunai Rp50.000.000. "
        "Klik tautan berikut dan masukkan data rekening Anda untuk klaim hadiah gratis sekarang juga."
    ),
    "Contoh ham": (
        "Halo semua, terlampir jadwal rapat proyek minggu depan. Mohon dicek kembali dan "
        "kabari saya jika ada perubahan. Terima kasih atas kerja samanya."
    ),
}

st.set_page_config(page_title="Deteksi Email Spam", page_icon="📧", layout="centered")


@st.cache_resource
def muat_model():
    model = {nama: joblib.load(FOLDER_MODEL / f"{nama}.pkl") for nama in NAMA_MODEL}
    metrik = json.loads((FOLDER_MODEL / "metrik.json").read_text())
    return model, metrik


def unduh_sms(tujuan):
    """Unduh dataset SMS, periksa isinya, lalu simpan sebagai salinan lokal."""
    with urlopen(URL_SMS, timeout=10) as respons:
        isi = respons.read()

    df = muat_dataset(io.BytesIO(isi))  # ValueError jika isinya tidak valid

    try:
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        sementara = tujuan.with_suffix(".tmp")
        sementara.write_bytes(isi)
        sementara.replace(tujuan)
    except OSError:
        pass  # gagal menyimpan salinan tidak menghalangi aplikasi memakai data yang sudah diunduh

    return df


@st.cache_data(show_spinner="Memuat dataset SMS…")
def muat_sms(sumber):
    if sumber != URL_SMS:
        return muat_dataset(sumber)

    if FILE_SMS_LOKAL.exists():
        return muat_dataset(FILE_SMS_LOKAL)

    return unduh_sms(FILE_SMS_LOKAL)


def bobot_kata(pipeline):
    """Bobot tiap kata: positif mengarah ke spam, negatif mengarah ke ham."""
    model = pipeline.named_steps["model"]

    if hasattr(model, "feature_log_prob_"):
        return model.feature_log_prob_[1] - model.feature_log_prob_[0]

    koef = model.coef_
    return np.asarray(koef.toarray() if hasattr(koef, "toarray") else koef)[0]


def kontribusi_kata(pipeline, teks_siap, jumlah=8):
    """Kata di dalam pesan yang paling mendorong prediksi (TF-IDF x bobot kata)."""
    tfidf = pipeline.named_steps["tfidf"]
    vektor = tfidf.transform([teks_siap])
    indeks = vektor.indices

    if len(indeks) == 0:
        return pd.DataFrame(columns=["Kata", "Kontribusi"])

    nilai = vektor.data * bobot_kata(pipeline)[indeks]
    kata = tfidf.get_feature_names_out()[indeks]

    df = pd.DataFrame({"Kata": kata, "Kontribusi": nilai})
    df = df.reindex(df["Kontribusi"].abs().sort_values(ascending=False).index)
    return df.head(jumlah).reset_index(drop=True)


def tampilkan_hasil(nama, pipeline, teks_siap, konteks="email"):
    prediksi = int(pipeline.predict([teks_siap])[0])
    model = pipeline.named_steps["model"]

    st.markdown(f"**{nama}**")

    if prediksi == 1:
        st.error("🚫 SPAM")
    else:
        st.success("✅ HAM (bukan spam)")

    if hasattr(model, "predict_proba"):
        prob = pipeline.predict_proba([teks_siap])[0][1]
        st.metric("Probabilitas spam", f"{prob:.1%}")
    else:
        skor = pipeline.decision_function([teks_siap])[0]
        st.metric(
            "Skor keputusan",
            f"{skor:+.2f}",
            help="Jarak ke garis pemisah SVM. Positif berarti spam, negatif berarti ham. "
            "Makin jauh dari 0, makin yakin modelnya.",
        )

    kontribusi = kontribusi_kata(pipeline, teks_siap)
    if not kontribusi.empty:
        st.caption(f"Kata paling berpengaruh pada {konteks} ini")
        kontribusi["Arah"] = np.where(kontribusi["Kontribusi"] > 0, "spam", "ham")
        grafik = (
            alt.Chart(kontribusi)
            .mark_bar()
            .encode(
                x=alt.X("Kontribusi:Q", title="kontribusi (positif → spam, negatif → ham)"),
                y=alt.Y("Kata:N", sort="-x", title=None),
                color=alt.Color(
                    "Arah:N",
                    scale=alt.Scale(domain=["spam", "ham"], range=["#d6453d", "#2b7bba"]),
                    legend=None,
                ),
                tooltip=["Kata", alt.Tooltip("Kontribusi:Q", format="+.3f")],
            )
            .properties(height=260)
        )
        st.altair_chart(grafik, width="stretch")


def isi_contoh(teks):
    st.session_state["email"] = teks


def tampilkan_kedua_model(model, teks_siap, konteks="email"):
    for kol, (nama, pipeline) in zip(st.columns(2), model.items()):
        with kol:
            tampilkan_hasil(NAMA_MODEL[nama], pipeline, teks_siap, konteks)


def tampilkan_tab_email(model):
    st.title("📧 Deteksi Email Spam")
    st.write("Tempel isi email berbahasa Indonesia, lalu lihat prediksi kedua model.")

    kolom = st.columns(len(CONTOH_EMAIL))
    for kol, (label, teks) in zip(kolom, CONTOH_EMAIL.items()):
        kol.button(label, on_click=isi_contoh, args=(teks,), width="stretch")

    email = st.text_area("Isi email", key="email", height=180, placeholder="Tulis atau tempel isi email di sini...")

    if st.button("Periksa", type="primary", width="stretch"):
        teks_siap = siapkan_teks(email)

        if not teks_siap:
            st.warning("Teks kosong setelah dibersihkan. Masukkan email yang berisi kata-kata.")
            return

        jumlah_dikenal = model["naive_bayes"].named_steps["tfidf"].transform([teks_siap]).nnz
        if jumlah_dikenal == 0:
            st.warning("Tidak ada kata di email ini yang dikenal model, sehingga hasil prediksi tidak bisa diandalkan.")

        tampilkan_kedua_model(model, teks_siap)

        with st.expander("Lihat teks setelah prapemrosesan"):
            st.code(teks_siap, language=None)


def tampilkan_perbandingan(metrik, metrik_sms, jumlah_sms):
    st.subheader("Perbandingan kinerja")
    baris = []
    for dataset, metrik_dataset in (
        (f"Testing email ({metrik['jumlah_test']})", metrik),
        (f"SMS Indonesia ({jumlah_sms})", metrik_sms),
    ):
        for nama, label in NAMA_MODEL.items():
            baris.append({
                "Dataset": dataset,
                "Model": label,
                **{judul: metrik_dataset[nama][kunci] for kunci, judul in LABEL_METRIK.items()},
            })

    st.dataframe(
        pd.DataFrame(baris).style.format("{:.4f}", subset=list(LABEL_METRIK.values())),
        hide_index=True,
        width="stretch",
    )


def tampilkan_grafik_sms(metrik_sms):
    st.subheader("Confusion matrix pada SMS")
    for kol, (nama, label) in zip(st.columns(2), NAMA_MODEL.items()):
        with kol:
            st.markdown(f"**{label}**")
            matriks = pd.DataFrame(
                metrik_sms[nama]["confusion_matrix"],
                index=["Asli ham", "Asli spam"],
                columns=["Prediksi ham", "Prediksi spam"],
            )
            st.table(matriks)

    st.subheader("Persentase ditandai spam per jenis SMS")
    proporsi = pd.DataFrame([
        {"Jenis SMS": jenis, "Model": label, "Proporsi": nilai}
        for nama, label in NAMA_MODEL.items()
        for jenis, nilai in metrik_sms[nama]["ditandai_spam_per_jenis"].items()
    ])
    grafik = (
        alt.Chart(proporsi)
        .mark_bar()
        .encode(
            x=alt.X("Jenis SMS:N", sort=list(JENIS_SMS.values()), axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("Model:N", sort=list(NAMA_MODEL.values())),
            y=alt.Y(
                "Proporsi:Q", title="Ditandai spam", axis=alt.Axis(format=".0%"),
                scale=alt.Scale(domain=[0, 1]),
            ),
            color=alt.Color(
                "Model:N",
                scale=alt.Scale(domain=list(NAMA_MODEL.values()), range=WARNA_MODEL),
                legend=alt.Legend(orient="top", title=None),
            ),
            tooltip=["Jenis SMS", "Model", alt.Tooltip("Proporsi:Q", title="Ditandai spam", format=".1%")],
        )
        .properties(height=240)
    )
    st.altair_chart(grafik, width="stretch")
    st.write(
        "Kedua model masih menangkap sebagian besar SMS penipuan dan promo, tetapi banyak "
        "SMS normal ikut ditandai spam. Hasil ini sejalan dengan dugaan bahwa model mengenali "
        "ham dari ciri khas email Enron. SMS juga jauh lebih pendek daripada email, "
        "sehingga bagian di bawah ini menguji kedua kemungkinan tersebut."
    )


def tampilkan_uji_panjang(metrik_sms):
    st.markdown("**Uji panjang pesan**")
    st.write(
        "Kedua model diuji pada email yang dipotong sebelum prapemrosesan, "
        "dengan akurasi pada SMS asli sebagai pembanding (garis putus-putus)."
    )
    per_panjang = metrik_sms["pemotongan_email"]["per_panjang"]
    panjang = {
        "utuh" if n is None else str(n): "Utuh" if n is None else f"{n} kata"
        for n in PANJANG_EMAIL
    }
    akurasi_email = pd.DataFrame([
        {
            "Panjang": judul, "Urutan": urutan, "Model": label,
            "Accuracy": per_panjang[kunci][nama]["accuracy"],
        }
        for urutan, (kunci, judul) in enumerate(panjang.items())
        for nama, label in NAMA_MODEL.items()
    ])
    akurasi_sms = pd.DataFrame([
        {"Model": label, "Accuracy": metrik_sms[nama]["accuracy"]}
        for nama, label in NAMA_MODEL.items()
    ])
    warna = alt.Color(
        "Model:N",
        scale=alt.Scale(domain=list(NAMA_MODEL.values()), range=WARNA_MODEL),
        legend=alt.Legend(orient="top", title=None),
    )
    y = alt.Y("Accuracy:Q", axis=alt.Axis(format=".0%"), scale=alt.Scale(zero=False))
    tooltip = ["Model", alt.Tooltip("Accuracy:Q", format=".4f")]
    garis = (
        alt.Chart(akurasi_email)
        .mark_line(point=True)
        .encode(
            x=alt.X(
                "Panjang:O", sort=list(panjang.values()), axis=alt.Axis(labelAngle=0),
                title="Panjang email testing",
            ),
            y=y,
            color=warna,
            order=alt.Order("Urutan:Q"),
            tooltip=["Panjang", *tooltip],
        )
    )
    pembanding = alt.Chart(akurasi_sms).mark_rule(strokeDash=[4, 4]).encode(
        y=y, color=warna, tooltip=tooltip,
    )
    st.altair_chart((garis + pembanding).properties(height=240), width="stretch")

    email_nb = per_panjang["10"]["naive_bayes"]
    salah_sms = metrik_sms["naive_bayes"]["confusion_matrix"][0][1]
    jumlah_ham_sms = metrik_sms["jumlah"]["ham"]
    st.write(
        f"Pada potongan 10 kata, Naive Bayes hanya menandai {email_nb['ham_dikira_spam']} dari "
        f"{email_nb['jumlah_ham']} email ham sebagai spam, dibanding {salah_sms} dari "
        f"{jumlah_ham_sms} SMS normal. Selisih ini menunjukkan bahwa panjang pesan "
        "hanya berperan kecil dalam penurunan akurasi pada SMS."
    )


def tampilkan_pembanding_in_domain(metrik_sms):
    st.markdown("**Pembanding in-domain**")
    baris = []
    for nama, label in NAMA_MODEL.items():
        for metrik in ("accuracy", "f1"):
            cv = metrik_sms["in_domain"][nama][metrik]
            baris.append({
                "Model": label,
                "Metrik": LABEL_METRIK[metrik],
                "Dilatih email → diuji SMS": f"{metrik_sms[nama][metrik]:.4f}",
                "Dilatih SMS 5-fold CV": f"{cv['mean']:.4f} ± {cv['std']:.4f}",
            })
    st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch")
    st.write(
        "Kedua metode mampu mengklasifikasikan SMS dengan akurasi tinggi ketika dilatih pada SMS, "
        "dan SVM unggul. Hasil ini menunjukkan bahwa data latih email membatasi kinerja pada SMS."
    )
    st.caption("Parameter alpha dan C memakai nilai dari model email tanpa tuning ulang.")


def tampilkan_penjelajah_sms(model):
    st.subheader("Penjelajah contoh SMS")
    try:
        df = muat_sms(os.environ.get("SMS_DATASET_PATH", URL_SMS))
    except (OSError, ValueError, HTTPException):
        st.warning("Dataset SMS tidak dapat dimuat. Ringkasan evaluasi tetap tersedia di atas.")
        return

    jenis = st.selectbox("Jenis SMS", ["Semua", *JENIS_SMS.values()])
    hasil_nb = st.radio("Hasil Naive Bayes", ["Semua", "Benar", "Salah"], horizontal=True)
    if jenis != "Semua":
        df = df[df["jenis"] == jenis]

    if hasil_nb != "Semua" and not df.empty:
        prediksi = model["naive_bayes"].predict(df["Teks"].map(siapkan_teks))
        benar = df["spam"] == prediksi
        df = df[benar if hasil_nb == "Benar" else ~benar]

    st.write(f"{len(df):,} SMS cocok dengan filter.".replace(",", "."))
    if st.button("🎲 Ambil SMS acak", disabled=df.empty):
        st.session_state["indeks_sms"] = df.sample().index[0]

    indeks = st.session_state.get("indeks_sms")
    if indeks in df.index:
        sms = df.loc[indeks]
        st.info(sms["Teks"])
        label = "spam" if sms["spam"] else "ham"
        st.write(f"**Label asli** · {sms['jenis']} ({label})")
        tampilkan_kedua_model(model, siapkan_teks(sms["Teks"]), konteks="pesan")


def tampilkan_tab_sms(model, metrik, metrik_sms):
    sumber = metrik_sms["sumber"]
    jumlah_sms = f"{metrik_sms['jumlah']['total']:,}".replace(",", ".")
    st.header("Uji data asli (SMS)")
    st.write(
        f"Kedua model dilatih pada email terjemahan Enron, lalu diuji tanpa pelatihan ulang "
        f"pada {jumlah_sms} SMS asli berbahasa Indonesia. Uji lintas domain ini hanya menggunakan "
        "isi pesan, dan SMS umumnya lebih pendek serta banyak memakai singkatan. "
        f"Sumber data: [{sumber['nama']}]({sumber['url']}), {sumber['sitasi']}."
    )
    tampilkan_perbandingan(metrik, metrik_sms, jumlah_sms)
    tampilkan_grafik_sms(metrik_sms)
    if "pemotongan_email" in metrik_sms and "in_domain" in metrik_sms:
        st.subheader("Kenapa akurasinya turun?")
        tampilkan_uji_panjang(metrik_sms)
        tampilkan_pembanding_in_domain(metrik_sms)
    tampilkan_penjelajah_sms(model)


model, metrik = muat_model()
metrik_sms = json.loads((FOLDER_MODEL / "metrik_sms.json").read_text(encoding="utf-8"))

with st.sidebar:
    st.header("Tentang")
    st.write(
        "Demo project akhir mata kuliah **Kecerdasan Buatan**: perbandingan "
        "Multinomial Naive Bayes dan SVM untuk klasifikasi email spam bahasa Indonesia "
        "dengan fitur TF-IDF."
    )

    st.subheader("Kinerja pada data testing")
    st.dataframe(
        pd.DataFrame(
            {
                "Naive Bayes": metrik["naive_bayes"],
                "SVM": metrik["svm"],
            }
        )
        .rename(index=LABEL_METRIK)
        .style.format("{:.4f}"),
        width="stretch",
    )
    st.caption(f"{metrik['jumlah_test']} email testing, {metrik['jumlah_train']} email training.")

    st.subheader("Keterbatasan")
    st.caption(
        "Dataset adalah email bahasa Inggris (korpus Enron) yang diterjemahkan ke bahasa "
        "Indonesia, sehingga model bisa kurang akurat untuk email atau SMS asli berbahasa "
        "Indonesia maupun pesan yang sangat pendek."
    )
    akurasi_sms_nb = f"{metrik_sms['naive_bayes']['accuracy']:.3f}".replace(".", ",")
    st.caption(
        f"Pada data SMS asli, akurasi Naive Bayes {akurasi_sms_nb} dan banyak SMS normal "
        "ditandai spam (lihat tab Uji data asli)."
    )

tab_email, tab_sms = st.tabs(["📧 Periksa email", "📱 Uji data asli (SMS)"])
with tab_email:
    tampilkan_tab_email(model)
with tab_sms:
    tampilkan_tab_sms(model, metrik, metrik_sms)
