"""Demo prediksi risiko keterlambatan pengiriman pesanan e-commerce.

Jalankan dengan streamlit run app.py.
"""

import json
from math import cos, log2, radians
from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import pydeck as pdk
import streamlit as st

from fitur import haversine_km, jarak_kode_pos, susun_pesanan, tambah_koordinat

FOLDER_MODEL = Path(__file__).parent / "models"

st.set_page_config(page_title="Prediksi Keterlambatan Pengiriman", page_icon="🚚", layout="centered")


@st.cache_resource
def muat_model():
    simpan = joblib.load(FOLDER_MODEL / "model_final.pkl")
    metrik = json.loads((FOLDER_MODEL / "metrik.json").read_text(encoding="utf-8"))
    referensi = json.loads((FOLDER_MODEL / "referensi.json").read_text(encoding="utf-8"))
    koord_zip = pd.read_csv(
        FOLDER_MODEL / "koordinat_kode_pos.csv",
        index_col="prefix",
    ).rename(columns={"lat": "geolocation_lat", "lng": "geolocation_lng"})
    koord_state = pd.DataFrame.from_dict(
        referensi["koordinat_negara_bagian"],
        orient="index",
        columns=["geolocation_lat", "geolocation_lng"],
    )
    return simpan, metrik, referensi, koord_zip, koord_state


def angka(x, desimal=2):
    """Format angka gaya Indonesia."""
    teks = f"{x:,.{desimal}f}"
    return teks.replace(",", "_").replace(".", ",").replace("_", ".")


def persen(x, desimal=1):
    return angka(x * 100, desimal) + "%"


simpan, metrik, referensi, koord_zip, koord_state = muat_model()
pipeline, threshold = simpan["pipeline"], simpan["threshold"]
default = referensi["nilai_default"]

# Session state memungkinkan tombol contoh mengisi semua input.
NILAI_AWAL = {
    "penjual": "SP",
    "pembeli": "RJ",
    "zip_penjual": "01310",
    "zip_pembeli": "20040",
    "jumlah_barang": int(default["jumlah_barang"]),
    "jumlah_penjual": int(default["jumlah_penjual"]),
    "ongkir": default["ongkir_total"],
    "berat": default["berat_total_kg"],
    "volume": default["volume_total_liter"],
    "estimasi": int(default["estimasi_hari"]),
    "jarak_manual": False,
    "jarak_km": default["jarak_km"],
}

CONTOH_PESANAN = {
    "Contoh SP → SP": {
        "penjual": "SP", "pembeli": "SP", "zip_penjual": "01310", "zip_pembeli": "04029",
        "jumlah_barang": 1, "jumlah_penjual": 1, "ongkir": 9.5, "berat": 0.4,
        "volume": 3.0, "estimasi": 12,
    },
    "Contoh SP → MA": {
        "penjual": "SP", "pembeli": "MA", "zip_penjual": "01310", "zip_pembeli": "65010",
        "jumlah_barang": 2, "jumlah_penjual": 1, "ongkir": 85.0, "berat": 12.0,
        "volume": 60.0, "estimasi": 20,
    },
}

for kunci, nilai in NILAI_AWAL.items():
    st.session_state.setdefault(kunci, nilai)


def isi_contoh(nilai):
    st.session_state.update(NILAI_AWAL | nilai)


def kosongkan_prefix(kunci):
    st.session_state[kunci] = ""


def titik_lokasi(prefix, wilayah):
    kode = int(prefix) if prefix else None
    lokasi = pd.DataFrame({"prefix": [kode], "state": [wilayah]})
    lokasi = tambah_koordinat(lokasi, "prefix", "state", "lokasi", koord_zip, koord_state)
    sumber = "prefix kode pos" if kode in koord_zip.index else "median negara bagian"
    return lokasi.at[0, "lokasi_lat"], lokasi.at[0, "lokasi_lng"], sumber


def tampilkan_peta(asal_penjual, zip_pembeli, pembeli):
    lokasi_penjual = [titik_lokasi(prefix, wilayah) for prefix, wilayah in asal_penjual]
    lokasi_pembeli = titik_lokasi(zip_pembeli, pembeli)
    if any(pd.isna(lat) or pd.isna(lng) for lat, lng, _ in [*lokasi_penjual, lokasi_pembeli]):
        st.info("Peta tidak dapat ditampilkan karena koordinat lokasi tidak ditemukan.")
        return

    lat_pembeli, lng_pembeli, sumber = lokasi_pembeli
    posisi_pembeli = [lng_pembeli, lat_pembeli]
    titik = [{
        "posisi": posisi_pembeli,
        "warna": [220, 38, 38],
        "keterangan": f"Pembeli\nPrefix {zip_pembeli or '–'} · {pembeli}\nKoordinat: {sumber}",
    }]
    rute = []
    for nomor, ((prefix, wilayah), (lat, lng, sumber)) in enumerate(
        zip(asal_penjual, lokasi_penjual), start=1,
    ):
        peran = "Penjual utama" if nomor == 1 else f"Penjual {nomor}"
        posisi = [lng, lat]
        jarak_rute = float(haversine_km(lat, lng, lat_pembeli, lng_pembeli))
        jarak_teks = f"{angka(jarak_rute)} km"
        titik.append({
            "posisi": posisi,
            "warna": [0, 104, 201] if nomor == 1 else [232, 110, 0],
            "keterangan": f"{peran}\nPrefix {prefix or '–'} · {wilayah}\n"
            f"Koordinat: {sumber}\nJarak ke pembeli: {jarak_teks}",
        })
        rute.append({
            "asal": posisi,
            "tujuan": posisi_pembeli,
            "warna": [128, 128, 128],
            "lebar": 1,
            "jarak_km": jarak_rute,
            "keterangan": f"{peran} → pembeli: {jarak_teks}",
        })

    rute_terjauh = max(rute, key=lambda baris: baris["jarak_km"])
    rute_terjauh.update(warna=[209, 58, 27], lebar=5)
    rute.sort(key=lambda baris: baris["lebar"])

    semua_lng, semua_lat = zip(*(baris["posisi"] for baris in titik))
    lat_tengah = (min(semua_lat) + max(semua_lat)) / 2
    lng_tengah = (min(semua_lng) + max(semua_lng)) / 2
    rentang = max(
        max(semua_lat) - min(semua_lat),
        (max(semua_lng) - min(semua_lng)) * cos(radians(lat_tengah)),
    )
    zoom = log2(360 / rentang) - 1 if rentang else 12
    deck = pdk.Deck(
        layers=[
            pdk.Layer(
                "LineLayer", rute, get_source_position="asal", get_target_position="tujuan",
                get_color="warna", get_width="lebar", width_units=pdk.types.String("pixels"),
                pickable=True,
            ),
            pdk.Layer(
                "ScatterplotLayer", titik, get_position="posisi", get_fill_color="warna",
                get_radius=7, radius_units=pdk.types.String("pixels"), stroked=True,
                get_line_color=[255, 255, 255],
                line_width_min_pixels=1, pickable=True,
            ),
        ],
        initial_view_state=pdk.ViewState(
            latitude=lat_tengah, longitude=lng_tengah, zoom=max(2, min(12, zoom)),
        ),
        map_provider="carto",
        map_style=pdk.map_styles.CARTO_LIGHT,
        tooltip={"text": "{keterangan}"},
    )
    st.pydeck_chart(deck, height=380, width="stretch")
    st.caption(
        ":blue[●] Penjual utama · :orange[●] Penjual lain · :red[●] Pembeli · "
        "garis tebal = penjual terjauh (dipakai model)"
    )
    st.caption(
        "Garis menunjukkan jarak garis lurus (Haversine) yang dipakai model. "
        "Jarak jalan biasanya lebih panjang. Untuk São Paulo → São Luís, "
        "jarak garis lurusnya 2.352,51 km dan rute mobil Google Maps 2.941 km."
    )


def tampilkan_hasil(skor, pesanan):
    terlambat = skor >= threshold

    if terlambat:
        st.error("⚠️ **Berpotensi terlambat**")
    else:
        st.success("✅ **Tepat waktu**")

    kiri, kanan = st.columns(2)
    kiri.metric(
        "Skor risiko",
        persen(skor),
        help=f"Skor risiko dari {simpan['model']} belum dikalibrasi. "
        "Gunakan skor untuk membandingkan risiko antar pesanan.",
    )
    kanan.metric(
        "Threshold",
        persen(threshold),
        help="Pesanan dengan skor risiko ≥ threshold diprediksi terlambat. "
        "Threshold dipilih berdasarkan F1-score tertinggi pada validation split waktu.",
    )

    data = pd.DataFrame({
        "baris": [""],
        "skor": [skor],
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

    with st.expander(f"Lihat {len(simpan['fitur'])} fitur yang dikirim ke model"):
        st.dataframe(pesanan.T.rename(columns={0: "nilai"}).astype(str), width="stretch")


with st.sidebar:
    st.header("Tentang")
    st.write(
        "Demo mata kuliah **Kecerdasan Buatan** untuk menilai risiko pesanan Olist "
        f"tiba melewati tanggal estimasi. Model **{simpan['model']}** memakai "
        f"{len(simpan['fitur'])} fitur logistik saat checkout."
    )

    st.subheader("Kinerja pada data testing")
    nama_metrik = {
        "accuracy": "Accuracy",
        "precision": "Precision",
        "recall": "Recall",
        "f1": "F1-score",
        "roc_auc": "ROC-AUC",
        "ap": "Average Precision",
    }
    waktu = metrik["split_waktu"][simpan["model"]]
    acak = metrik["split_acak"][simpan["model"]]
    tabel_metrik = pd.DataFrame({
        "Split waktu (utama)": {nama: waktu[k] for k, nama in nama_metrik.items()},
        "Split acak (pembanding)": {nama: acak[k] for k, nama in nama_metrik.items()},
    })
    st.dataframe(tabel_metrik.style.format("{:.4f}"), width="stretch")

    subset = metrik["subset"]["waktu"]["testing"]
    st.caption(
        f"Testing split waktu mencakup {angka(subset['jumlah_pesanan'], 0)} pesanan "
        f"pada {subset['tanggal_awal']} hingga {subset['tanggal_akhir']}."
    )

    st.subheader("Keterbatasan")
    baseline = metrik["dummy"]["split_waktu"]["Dummy most_frequent"]["ap"]
    st.warning(
        "Model dilatih dari data historis e-commerce Brasil periode 2016–2018 dan hanya untuk "
        "demonstrasi. Model ini bukan model operasional untuk marketplace Indonesia saat ini."
    )
    st.caption(
        f"AP split waktu masih rendah ({angka(waktu['ap'], 4)} dengan baseline "
        f"{angka(baseline, 4)}). Hasil ini berasal dari evaluasi retrospektif."
    )


st.title("🚚 Prediksi Keterlambatan Pengiriman")
st.write("Isi data pesanan saat checkout, lalu lihat skor risiko keterlambatannya.")

kolom = st.columns(len(CONTOH_PESANAN))
for kol, (label, nilai) in zip(kolom, CONTOH_PESANAN.items()):
    kol.button(label, on_click=isi_contoh, args=(nilai,), width="stretch")

st.subheader("Lokasi")
kiri, kanan = st.columns(2)
penjual = kiri.selectbox(
    "Negara bagian penjual utama", referensi["negara_bagian_penjual"], key="penjual",
    on_change=kosongkan_prefix, args=("zip_penjual",),
    help="Untuk pesanan dengan beberapa penjual, pilih penjual dari barang termahal.",
)
pembeli = kanan.selectbox(
    "Negara bagian pembeli", referensi["negara_bagian_pembeli"], key="pembeli",
    on_change=kosongkan_prefix, args=("zip_pembeli",),
)
zip_penjual = kiri.text_input("Prefix kode pos penjual", key="zip_penjual", max_chars=5).strip()
zip_pembeli = kanan.text_input("Prefix kode pos pembeli", key="zip_pembeli", max_chars=5).strip()
st.caption("Isi 5 digit pertama kode pos Brasil. Prefix kosong atau tidak ditemukan memakai median negara bagian.")

st.subheader("Barang")
kiri, kanan = st.columns(2)
jumlah_barang = kiri.number_input("Jumlah barang", min_value=1, max_value=50, step=1, key="jumlah_barang")
jumlah_penjual = kanan.number_input("Jumlah penjual", min_value=1, max_value=10, step=1, key="jumlah_penjual")

kiri, kanan = st.columns(2)
berat = kiri.number_input("Berat total (kg)", min_value=0.0, step=0.1, format="%.3f", key="berat")
volume = kanan.number_input("Volume total (liter)", min_value=0.0, step=1.0, format="%.3f", key="volume")
ongkir = st.number_input("Ongkos kirim total (R$)", min_value=0.0, step=1.0, format="%.2f", key="ongkir")

st.subheader("Estimasi pengiriman")
estimasi = st.number_input(
    "Estimasi pengiriman yang dijanjikan (hari)",
    min_value=1,
    max_value=160,
    step=1,
    key="estimasi",
    help="Selisih tanggal estimasi sampai dengan tanggal beli saat checkout.",
)

asal_penjual = [(zip_penjual, penjual)]
with st.expander("Pengaturan lanjutan"):
    for nomor in range(2, jumlah_penjual + 1):
        kiri, kanan = st.columns(2)
        kunci_prefix = f"zip_penjual_{nomor}"
        wilayah = kiri.selectbox(
            f"Negara bagian penjual {nomor}", referensi["negara_bagian_penjual"],
            key=f"penjual_{nomor}", on_change=kosongkan_prefix, args=(kunci_prefix,),
        )
        prefix = kanan.text_input(
            f"Prefix kode pos penjual {nomor}", key=kunci_prefix, max_chars=5,
        ).strip()
        asal_penjual.append((prefix, wilayah))

    jarak_manual = st.checkbox("Isi jarak sendiri", key="jarak_manual")
    if jarak_manual:
        jarak = st.number_input(
            "Jarak garis lurus penjual terjauh ke pembeli (km)",
            min_value=0.0,
            step=10.0,
            key="jarak_km",
        )

prefix_valid = all(
    not prefix or (len(prefix) == 5 and prefix.isascii() and prefix.isdigit())
    for prefix in [zip_pembeli, *(prefix for prefix, _ in asal_penjual)]
)
if not jarak_manual and prefix_valid:
    jarak = max(
        jarak_kode_pos(prefix, wilayah, zip_pembeli, pembeli, koord_zip, koord_state)
        for prefix, wilayah in asal_penjual
    )

if jarak_manual or prefix_valid:
    sumber = "diisi sendiri" if jarak_manual else "berdasarkan prefix kode pos atau median negara bagian"
    st.caption(f"Jarak yang dipakai **{angka(jarak)} km** ({sumber}).")
else:
    st.warning("Prefix kode pos harus berisi 5 digit angka atau dikosongkan.")

if jarak_manual:
    st.caption("Peta tidak ditampilkan karena jarak diisi sendiri.")
elif prefix_valid:
    st.subheader("Peta rute")
    tampilkan_peta(asal_penjual, zip_pembeli, pembeli)

if st.button("Prediksi", type="primary", width="stretch", disabled=not (jarak_manual or prefix_valid)):
    if jumlah_penjual > jumlah_barang:
        st.warning("Jumlah penjual tidak boleh lebih dari jumlah barang.")
        st.stop()

    pesanan = susun_pesanan(
        negara_bagian_penjual=penjual,
        negara_bagian_pembeli=pembeli,
        jarak_km=jarak,
        beda_negara_bagian=any(wilayah != pembeli for _, wilayah in asal_penjual),
        jumlah_barang=jumlah_barang,
        jumlah_penjual=jumlah_penjual,
        ongkir_total=ongkir,
        berat_total_kg=berat,
        volume_total_liter=volume,
        estimasi_hari=estimasi,
    )

    skor = float(pipeline.predict_proba(pesanan)[:, 1][0])
    tampilkan_hasil(skor, pesanan)
