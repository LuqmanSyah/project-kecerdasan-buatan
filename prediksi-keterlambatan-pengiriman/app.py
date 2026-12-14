"""Demo prediksi risiko keterlambatan pengiriman pesanan e-commerce (XGBoost).

Jalankan:  streamlit run app.py
"""

import datetime as dt
import json
from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st

from fitur import RASIO_AWAL, jarak_antar_negara_bagian, susun_pesanan

FOLDER_MODEL = Path(__file__).parent / "models"

st.set_page_config(page_title="Prediksi Keterlambatan Pengiriman", page_icon="🚚", layout="centered")


@st.cache_resource
def muat_model():
    simpan = joblib.load(FOLDER_MODEL / "model_xgb.pkl")
    metrik = json.loads((FOLDER_MODEL / "metrik.json").read_text())
    referensi = json.loads((FOLDER_MODEL / "referensi.json").read_text())
    return simpan, metrik, referensi


def angka(x, desimal=2):
    """Format angka gaya Indonesia: 1.234,56"""
    teks = f"{x:,.{desimal}f}"
    return teks.replace(",", "_").replace(".", ",").replace("_", ".")


def persen(x, desimal=1):
    return angka(x * 100, desimal) + "%"


simpan, metrik, referensi = muat_model()
pipeline, threshold = simpan["pipeline"], simpan["threshold"]
default = referensi["nilai_default"]
koordinat = referensi["koordinat_negara_bagian"]
daftar_metode = [m for m in referensi["metode_bayar"] if m != "not_defined"]

# Nilai awal setiap input. Disimpan di session_state supaya tombol contoh bisa mengisinya.
NILAI_AWAL = {
    "penjual": "SP",
    "pembeli": "SP",
    "kategori": "bed_bath_table",
    "jumlah_barang": 1,
    "harga": default["harga_total"],
    "ongkir": default["ongkir_total"],
    "berat": default["berat_total_kg"],
    "mode_volume": "Volume total (liter)",
    "volume": default["volume_total_liter"],
    "panjang": 20.0,
    "lebar": 15.0,
    "tinggi": 10.0,
    "metode": "credit_card",
    "cicilan": 1,
    "tanggal": dt.date.today(),
    "jam": 14,
    "estimasi": default["estimasi_hari"],
    "jarak_manual": False,
    "jarak_km": 0.0,
    "volume_7_hari": default["volume_pesanan_7_hari"],
    "riwayat_pesanan": 0,
    "riwayat_terlambat": RASIO_AWAL,
    "batas_kirim": default["batas_kirim_hari"],
    "jumlah_penjual": 1,
    "jumlah_metode_bayar": 1,
}

# Dua contoh dari langkah 24 notebook (tanggal dipilih supaya bulan, hari, dan jamnya sama).
CONTOH_PESANAN = {
    "Contoh: SP → SP, jarak dekat": {
        "penjual": "SP", "pembeli": "SP", "kategori": "health_beauty",
        "jumlah_barang": 1, "harga": 80.0, "ongkir": 9.5, "berat": 0.4,
        "mode_volume": "Volume total (liter)", "volume": 3.0,
        "metode": "credit_card", "cicilan": 1,
        "tanggal": dt.date(2018, 6, 13), "jam": 10, "estimasi": 12,  # Rabu, Juni
        "jarak_manual": True, "jarak_km": 25.0,
        "volume_7_hari": 1200, "riwayat_pesanan": 300, "riwayat_terlambat": 0.03,
        "batas_kirim": 6.0, "jumlah_penjual": 1, "jumlah_metode_bayar": 1,
    },
    "Contoh: SP → MA, bulan November": {
        "penjual": "SP", "pembeli": "MA", "kategori": "furniture_decor",
        "jumlah_barang": 2, "harga": 350.0, "ongkir": 85.0, "berat": 12.0,
        "mode_volume": "Volume total (liter)", "volume": 60.0,
        "metode": "boleto", "cicilan": 1,
        "tanggal": dt.date(2017, 11, 24), "jam": 21, "estimasi": 20,  # Jumat, Black Friday
        "jarak_manual": True, "jarak_km": 2300.0,
        "volume_7_hari": 2800, "riwayat_pesanan": 15, "riwayat_terlambat": 0.15,
        "batas_kirim": 6.0, "jumlah_penjual": 1, "jumlah_metode_bayar": 1,
    },
}

for kunci, nilai in NILAI_AWAL.items():
    st.session_state.setdefault(kunci, nilai)


def isi_contoh(nilai):
    st.session_state.update(nilai)


def tampilkan_hasil(prob, pesanan):
    terlambat = prob >= threshold

    if terlambat:
        st.error("⚠️ **Berpotensi terlambat**")
    else:
        st.success("✅ **Tepat waktu**")

    kiri, kanan = st.columns(2)
    kiri.metric(
        "Skor risiko",
        persen(prob),
        help="Keluaran predict_proba model XGBoost. Karena kelas terlambat diberi bobot lebih besar "
        "saat training (scale_pos_weight), skor ini lebih tinggi dari peluang terlambat yang sebenarnya. "
        "Pakai untuk membandingkan pesanan, bukan sebagai persentase peluang.",
    )
    kanan.metric(
        "Threshold",
        persen(threshold),
        help="Pesanan dengan skor risiko ≥ threshold diprediksi terlambat. Threshold dipilih dari "
        "F1-score tertinggi pada prediksi out-of-fold data training (langkah 19 notebook).",
    )

    data = pd.DataFrame({
        "baris": [""],
        "skor": [prob],
        "threshold": [threshold],
        "warna": ["terlambat" if terlambat else "tepat waktu"],
    })
    dasar = alt.Chart(data).encode(y=alt.Y("baris:N", axis=None))
    batang = dasar.mark_bar(size=24).encode(
        x=alt.X("skor:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%", title=None)),
        color=alt.Color(
            "warna:N",
            scale=alt.Scale(domain=["terlambat", "tepat waktu"], range=["#d6453d", "#2b8a3e"]),
            legend=None,
        ),
        tooltip=[alt.Tooltip("skor:Q", format=".1%", title="skor risiko")],
    )
    garis = dasar.mark_tick(color="#e8a317", thickness=3, size=40).encode(
        x="threshold:Q",
        tooltip=[alt.Tooltip("threshold:Q", format=".1%")],
    )
    st.altair_chart((batang + garis).properties(height=50), width="stretch")
    st.caption("Garis kuning adalah threshold.")

    with st.expander("Lihat 23 fitur yang dikirim ke model"):
        st.dataframe(pesanan.T.rename(columns={0: "nilai"}).astype(str), width="stretch")


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.header("Tentang")
    st.write(
        "Demo project mata kuliah **Kecerdasan Buatan**: prediksi apakah pesanan e-commerce "
        "Olist (Brasil, 2016–2018) akan **terlambat** dari estimasi yang dijanjikan, memakai "
        "model **XGBoost** dengan 23 fitur yang sudah diketahui saat pesanan dibuat."
    )

    st.subheader("Kinerja pada data testing")
    nama_metrik = {
        "accuracy": "Accuracy",
        "precision": "Precision",
        "recall": "Recall",
        "f1": "F1-score",
        "roc_auc": "ROC-AUC",
        "pr_auc": "PR-AUC",
    }
    tabel_metrik = pd.DataFrame({
        "Split acak": {nama: metrik["split_acak"][k] for k, nama in nama_metrik.items()},
        "Split waktu": {nama: metrik["split_waktu"][k] for k, nama in nama_metrik.items()},
    })
    st.dataframe(tabel_metrik.style.format("{:.4f}"), width="stretch")
    st.caption(
        f"Split acak: {angka(metrik['jumlah_test'], 0)} pesanan testing, "
        f"{angka(metrik['jumlah_train'], 0)} pesanan training, threshold "
        f"{angka(metrik['threshold'], 3)}. Kelas terlambat sebagai kelas positif; "
        f"{angka(metrik['persen_terlambat'])}% pesanan terlambat, sehingga PR-AUC tebakan acak "
        f"sekitar {angka(metrik['persen_terlambat'] / 100)}."
    )

    st.subheader("Keterbatasan")
    waktu = metrik["split_waktu"]
    st.caption(
        f"Pada split berdasarkan waktu (latih {waktu['periode_train']}, uji "
        f"{waktu['periode_test']}), ROC-AUC turun dari {angka(metrik['split_acak']['roc_auc'])} "
        f"ke {angka(waktu['roc_auc'])} dan PR-AUC dari {angka(metrik['split_acak']['pr_auc'])} "
        f"ke {angka(waktu['pr_auc'])}, dengan hanya {angka(waktu['persen_terlambat_test'])}% "
        "pesanan terlambat. Fitur `bulan` dan `volume_pesanan_7_hari` menghafal periode yang "
        "sedang banyak keterlambatan (misalnya November 2017 dan Februari–Maret 2018), dan pola "
        "itu tidak berulang di masa depan. Jadi hasil split acak terlalu optimistis, dan skor "
        "untuk tanggal di luar 2016–2018 hanya ilustrasi."
    )
    st.caption(
        "Jarak otomatis dihitung dari titik tengah negara bagian, bukan dari kode pos seperti "
        "pada data training, sehingga jarak di dalam satu negara bagian menjadi 0 km."
    )

# ---------------------------------------------------------------------------
# Halaman utama
# ---------------------------------------------------------------------------

st.title("🚚 Prediksi Keterlambatan Pengiriman")
st.write("Isi data pesanan saat checkout, lalu lihat skor risiko keterlambatannya.")

kolom = st.columns(len(CONTOH_PESANAN))
for kol, (label, nilai) in zip(kolom, CONTOH_PESANAN.items()):
    kol.button(label, on_click=isi_contoh, args=(nilai,), width="stretch")

st.subheader("Lokasi")
kiri, kanan = st.columns(2)
kiri.selectbox("Negara bagian penjual", referensi["negara_bagian_penjual"], key="penjual")
kanan.selectbox("Negara bagian pembeli", referensi["negara_bagian_pembeli"], key="pembeli")

jarak_otomatis = jarak_antar_negara_bagian(st.session_state["penjual"], st.session_state["pembeli"], koordinat)

st.subheader("Barang")
kiri, kanan = st.columns(2)
kiri.selectbox("Kategori produk", referensi["kategori_produk"], key="kategori")
kanan.number_input("Jumlah barang", min_value=1, max_value=50, step=1, key="jumlah_barang")

kiri, kanan = st.columns(2)
kiri.number_input("Harga total (R$)", min_value=0.0, step=10.0, format="%.2f", key="harga")
kanan.number_input("Ongkos kirim total (R$)", min_value=0.0, step=1.0, format="%.2f", key="ongkir")

st.number_input("Berat total (kg)", min_value=0.0, step=0.1, format="%.2f", key="berat")
st.radio("Ukuran barang", ["Volume total (liter)", "Dimensi per barang (cm)"], horizontal=True, key="mode_volume")

if st.session_state["mode_volume"] == "Volume total (liter)":
    st.number_input("Volume total (liter)", min_value=0.0, step=1.0, format="%.2f", key="volume")
    volume_total = st.session_state["volume"]
else:
    p, l, t = st.columns(3)
    p.number_input("Panjang (cm)", min_value=0.0, step=1.0, key="panjang")
    l.number_input("Lebar (cm)", min_value=0.0, step=1.0, key="lebar")
    t.number_input("Tinggi (cm)", min_value=0.0, step=1.0, key="tinggi")
    volume_total = (
        st.session_state["panjang"] * st.session_state["lebar"] * st.session_state["tinggi"] / 1000
        * st.session_state["jumlah_barang"]
    )
    st.caption(f"Volume total: {angka(volume_total)} liter (panjang × lebar × tinggi / 1000 × jumlah barang).")

st.subheader("Pembayaran")
kiri, kanan = st.columns(2)
kiri.selectbox("Metode bayar", daftar_metode, key="metode")
kanan.number_input("Jumlah cicilan", min_value=1, max_value=24, step=1, key="cicilan")

st.subheader("Waktu")
kiri, kanan = st.columns(2)
kiri.date_input("Tanggal beli", key="tanggal", format="DD/MM/YYYY")
kanan.slider("Jam beli", min_value=0, max_value=23, key="jam")
st.number_input(
    "Estimasi pengiriman yang dijanjikan (hari)",
    min_value=1,
    max_value=160,
    step=1,
    key="estimasi",
    help="Selisih tanggal estimasi sampai dengan tanggal beli, seperti yang ditampilkan ke pembeli saat checkout.",
)

with st.expander("Pengaturan lanjutan"):
    st.caption("Nilai awalnya adalah median data training atau nilai untuk penjual baru.")

    st.checkbox(
        f"Isi jarak sendiri (otomatis: {angka(jarak_otomatis, 0)} km dari titik tengah negara bagian)",
        key="jarak_manual",
    )
    if st.session_state["jarak_manual"]:
        st.number_input("Jarak penjual ke pembeli (km)", min_value=0.0, step=10.0, key="jarak_km")

    kiri, kanan = st.columns(2)
    kiri.number_input(
        "Jumlah pesanan Olist 7 hari terakhir",
        min_value=0,
        step=100,
        key="volume_7_hari",
        help="Gambaran kepadatan pengiriman. Pada data training nilainya 0 sampai sekitar 3.500.",
    )
    kanan.number_input(
        "Batas kirim penjual (hari)",
        min_value=0.0,
        step=0.5,
        format="%.2f",
        key="batas_kirim",
        help="Batas waktu penjual menyerahkan barang ke kurir, dihitung dari waktu beli.",
    )

    kiri, kanan = st.columns(2)
    kiri.number_input(
        "Riwayat pesanan penjual",
        min_value=0,
        step=10,
        key="riwayat_pesanan",
        help="Jumlah pesanan penjual yang sudah sampai sebelum pesanan ini. 0 = penjual baru.",
    )
    kanan.number_input(
        "Rasio terlambat penjual",
        min_value=0.0,
        max_value=1.0,
        step=0.01,
        format="%.3f",
        key="riwayat_terlambat",
        help=f"Rasio keterlambatan pesanan penjual sebelumnya, ditarik ke {angka(RASIO_AWAL)} jika "
        f"riwayatnya sedikit: (terlambat + {angka(RASIO_AWAL)} × 10) / (pesanan + 10). "
        f"Penjual baru = {angka(RASIO_AWAL)}.",
    )

    kiri, kanan = st.columns(2)
    kiri.number_input("Jumlah penjual dalam pesanan", min_value=1, max_value=10, step=1, key="jumlah_penjual")
    kanan.number_input("Jumlah metode bayar", min_value=1, max_value=5, step=1, key="jumlah_metode_bayar")

jarak = st.session_state["jarak_km"] if st.session_state["jarak_manual"] else jarak_otomatis

st.caption(
    f"Jarak yang dipakai: **{angka(jarak, 0)} km**"
    + (" (diisi sendiri)" if st.session_state["jarak_manual"] else " (titik tengah negara bagian)")
)

if st.button("Prediksi", type="primary", width="stretch"):
    if st.session_state["jumlah_penjual"] > st.session_state["jumlah_barang"]:
        st.warning("Jumlah penjual tidak boleh lebih dari jumlah barang.")
        st.stop()

    pesanan = susun_pesanan(
        negara_bagian_penjual=st.session_state["penjual"],
        negara_bagian_pembeli=st.session_state["pembeli"],
        kategori_produk=st.session_state["kategori"],
        jarak_km=jarak,
        jumlah_barang=st.session_state["jumlah_barang"],
        jumlah_penjual=st.session_state["jumlah_penjual"],
        harga_total=st.session_state["harga"],
        ongkir_total=st.session_state["ongkir"],
        berat_total_kg=st.session_state["berat"],
        volume_total_liter=volume_total,
        metode_bayar=st.session_state["metode"],
        jumlah_metode_bayar=st.session_state["jumlah_metode_bayar"],
        cicilan=st.session_state["cicilan"],
        waktu_beli=dt.datetime.combine(st.session_state["tanggal"], dt.time(st.session_state["jam"])),
        estimasi_hari=st.session_state["estimasi"],
        batas_kirim_hari=st.session_state["batas_kirim"],
        volume_pesanan_7_hari=st.session_state["volume_7_hari"],
        riwayat_pesanan_penjual=st.session_state["riwayat_pesanan"],
        riwayat_terlambat_penjual=st.session_state["riwayat_terlambat"],
    )

    prob = float(pipeline.predict_proba(pesanan)[:, 1][0])
    tampilkan_hasil(prob, pesanan)
