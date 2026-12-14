"""Pembuatan label, fitur, pembagian data, dan komponen model.

Dataset lengkap digunakan kedua notebook eksperimen. Training final dan
aplikasi memakai FITUR_FINAL dengan definisi fitur yang sama.
"""

import glob
import os

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import precision_recall_curve
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBClassifier

# langkah 6: batas wilayah Brasil
BATAS_LAT = (-34.0, 5.5)
BATAS_LNG = (-74.0, -34.0)

# langkah 7: smoothing riwayat penjual
RASIO_AWAL = 0.07
BOBOT_AWAL = 10

FITUR_NUMERIK = [
    "jarak_km",
    "beda_negara_bagian",
    "jumlah_barang",
    "jumlah_penjual",
    "harga_total",
    "ongkir_total",
    "rasio_ongkir",
    "berat_total_kg",
    "volume_total_liter",
    "jumlah_metode_bayar",
    "cicilan",
    "estimasi_hari",
    "batas_kirim_hari",
    "bulan",
    "hari_dalam_minggu",
    "jam",
    "volume_pesanan_7_hari",
    "riwayat_pesanan_penjual",
    "riwayat_terlambat_penjual",
]

FITUR_KATEGORI = [
    "negara_bagian_pembeli",
    "negara_bagian_penjual",
    "kategori_produk",
    "metode_bayar",
]

FITUR = FITUR_NUMERIK + FITUR_KATEGORI

FITUR_FINAL = [
    "jarak_km", "beda_negara_bagian", "jumlah_barang", "jumlah_penjual",
    "berat_total_kg", "volume_total_liter", "ongkir_total", "estimasi_hari",
    "negara_bagian_pembeli", "negara_bagian_penjual",
]

KOLOM_TANGGAL = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]


# ---------------------------------------------------------------------------
# Memuat data (langkah 3)
# ---------------------------------------------------------------------------

def muat_tabel(path):
    """Membaca semua tabel Olist yang dipakai dari folder hasil kagglehub."""
    daftar_file = sorted(glob.glob(os.path.join(path, "**", "*.csv"), recursive=True))

    def baca_csv(nama_file, **kwargs):
        file = [f for f in daftar_file if os.path.basename(f) == nama_file][0]
        return pd.read_csv(file, **kwargs)

    return {
        "orders": baca_csv("olist_orders_dataset.csv", parse_dates=KOLOM_TANGGAL),
        "items": baca_csv("olist_order_items_dataset.csv", parse_dates=["shipping_limit_date"]),
        "products": baca_csv("olist_products_dataset.csv"),
        "customers": baca_csv("olist_customers_dataset.csv"),
        "sellers": baca_csv("olist_sellers_dataset.csv"),
        "payments": baca_csv("olist_order_payments_dataset.csv"),
        "geolocation": baca_csv("olist_geolocation_dataset.csv"),
        "kategori": baca_csv("product_category_name_translation.csv"),
    }


# ---------------------------------------------------------------------------
# Fungsi bantu (langkah 6 dan 7)
# ---------------------------------------------------------------------------

def koordinat_median(geolocation):
    """Median koordinat per prefix kode pos dan per negara bagian (cadangan)."""
    geo_bersih = geolocation[
        geolocation["geolocation_lat"].between(*BATAS_LAT)
        & geolocation["geolocation_lng"].between(*BATAS_LNG)
    ]

    koord_zip = geo_bersih.groupby("geolocation_zip_code_prefix")[
        ["geolocation_lat", "geolocation_lng"]
    ].median()

    koord_state = geo_bersih.groupby("geolocation_state")[
        ["geolocation_lat", "geolocation_lng"]
    ].median()

    return koord_zip, koord_state


def tambah_koordinat(tabel, kolom_zip, kolom_state, awalan, koord_zip, koord_state):
    lat = tabel[kolom_zip].map(koord_zip["geolocation_lat"])
    lng = tabel[kolom_zip].map(koord_zip["geolocation_lng"])

    # cadangan: pusat negara bagian jika kode pos tidak ditemukan
    lat = lat.fillna(tabel[kolom_state].map(koord_state["geolocation_lat"]))
    lng = lng.fillna(tabel[kolom_state].map(koord_state["geolocation_lng"]))

    tabel = tabel.copy()
    tabel[awalan + "_lat"] = lat
    tabel[awalan + "_lng"] = lng

    return tabel


def haversine_km(lat1, lng1, lat2, lng2):
    lat1, lng1, lat2, lng2 = map(np.radians, (lat1, lng1, lat2, lng2))

    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lng2 - lng1) / 2) ** 2
    )

    return 2 * 6371 * np.arcsin(np.sqrt(a))


def volume_pesanan_sebelumnya(waktu_semua, waktu, hari=7):
    urut = np.sort(waktu_semua.values)

    # banyaknya pesanan dengan waktu di antara (waktu - hari) dan waktu
    akhir = np.searchsorted(urut, waktu.values, side="left")
    awal = np.searchsorted(urut, (waktu - pd.Timedelta(days=hari)).values, side="left")

    return akhir - awal


def riwayat_penjual(data):
    # setiap pesanan yang sudah sampai adalah "kejadian" yang hasilnya diketahui
    kejadian = (
        data[["penjual_utama", "order_delivered_customer_date", "terlambat"]]
        .sort_values("order_delivered_customer_date")
        .rename(columns={"order_delivered_customer_date": "waktu"})
    )

    kejadian["riwayat_pesanan_penjual"] = kejadian.groupby("penjual_utama").cumcount() + 1
    kejadian["jumlah_terlambat"] = kejadian.groupby("penjual_utama")["terlambat"].cumsum()

    # untuk setiap pesanan, ambil kejadian terakhir milik penjual yang sama
    # yang terjadi SEBELUM waktu pembelian
    pesanan = data[["order_id", "penjual_utama", "order_purchase_timestamp"]].sort_values(
        "order_purchase_timestamp"
    )

    gabung = pd.merge_asof(
        pesanan,
        kejadian[["penjual_utama", "waktu", "riwayat_pesanan_penjual", "jumlah_terlambat"]],
        left_on="order_purchase_timestamp",
        right_on="waktu",
        by="penjual_utama",
        allow_exact_matches=False,
    )

    jumlah = gabung["riwayat_pesanan_penjual"].fillna(0)
    terlambat = gabung["jumlah_terlambat"].fillna(0)

    gabung["riwayat_pesanan_penjual"] = jumlah
    gabung["riwayat_terlambat_penjual"] = rasio_terlambat_penjual(terlambat, jumlah)

    return gabung.set_index("order_id")[["riwayat_pesanan_penjual", "riwayat_terlambat_penjual"]]


def rasio_terlambat_penjual(jumlah_terlambat, jumlah_pesanan):
    """Rasio keterlambatan yang ditarik ke RASIO_AWAL jika riwayatnya sedikit."""
    return (jumlah_terlambat + RASIO_AWAL * BOBOT_AWAL) / (jumlah_pesanan + BOBOT_AWAL)


# ---------------------------------------------------------------------------
# Label dan feature engineering (langkah 5 sampai 7)
# ---------------------------------------------------------------------------

def bangun_dataset(tabel):
    """Satu baris per pesanan delivered, berisi label `terlambat` dan 23 fitur.

    Mengembalikan (df, koord_state). df sudah diurutkan berdasarkan waktu pembelian.
    """
    orders = tabel["orders"]
    items = tabel["items"]
    payments = tabel["payments"]

    # langkah 5: label
    df = orders[
        (orders["order_status"] == "delivered")
        & orders["order_delivered_customer_date"].notnull()
        & orders["order_estimated_delivery_date"].notnull()
    ].copy()

    df["terlambat"] = (
        df["order_delivered_customer_date"].dt.normalize() > df["order_estimated_delivery_date"]
    ).astype(int)

    # langkah 6: koordinat
    koord_zip, koord_state = koordinat_median(tabel["geolocation"])

    # langkah 7: fitur produk dan penjual per barang
    terjemahan = tabel["kategori"].set_index("product_category_name")["product_category_name_english"]

    produk = tabel["products"].copy()
    produk["kategori_produk"] = produk["product_category_name"].map(terjemahan).fillna("unknown")
    produk["berat_kg"] = produk["product_weight_g"] / 1000
    produk["volume_liter"] = (
        produk["product_length_cm"] * produk["product_height_cm"] * produk["product_width_cm"] / 1000
    )

    penjual = tambah_koordinat(
        tabel["sellers"], "seller_zip_code_prefix", "seller_state", "penjual", koord_zip, koord_state
    )

    barang = (
        items
        .merge(produk[["product_id", "kategori_produk", "berat_kg", "volume_liter"]], on="product_id", how="left")
        .merge(penjual[["seller_id", "seller_state", "penjual_lat", "penjual_lng"]], on="seller_id", how="left")
    )

    # jarak penjual ke pembeli
    pembeli = tambah_koordinat(
        tabel["customers"], "customer_zip_code_prefix", "customer_state", "pembeli", koord_zip, koord_state
    )

    df = df.merge(
        pembeli[["customer_id", "customer_state", "pembeli_lat", "pembeli_lng"]],
        on="customer_id",
        how="left",
    )

    barang = barang.merge(
        df[["order_id", "customer_state", "pembeli_lat", "pembeli_lng"]],
        on="order_id",
        how="inner",
    )

    barang["jarak_km"] = haversine_km(
        barang["penjual_lat"], barang["penjual_lng"], barang["pembeli_lat"], barang["pembeli_lng"]
    )
    barang["beda_negara_bagian"] = (barang["seller_state"] != barang["customer_state"]).astype(int)

    # ringkas barang menjadi satu baris per pesanan
    per_pesanan = barang.groupby("order_id")
    agregat = per_pesanan.agg(
        jumlah_barang=("order_item_id", "size"),
        jumlah_penjual=("seller_id", "nunique"),
        harga_total=("price", "sum"),
        ongkir_total=("freight_value", "sum"),
        jarak_km=("jarak_km", "max"),
        beda_negara_bagian=("beda_negara_bagian", "max"),
        batas_kirim=("shipping_limit_date", "min"),
    )
    ukuran = per_pesanan[["berat_kg", "volume_liter"]].sum(min_count=1).rename(columns={
        "berat_kg": "berat_total_kg",
        "volume_liter": "volume_total_liter",
    })
    agregat = agregat.join(ukuran)

    # kategori dan penjual utama diambil dari barang termahal
    utama = (
        barang
        .sort_values(["order_id", "price"], ascending=[True, False])
        .drop_duplicates("order_id")
        .set_index("order_id")[["kategori_produk", "seller_id", "seller_state"]]
        .rename(columns={"seller_id": "penjual_utama", "seller_state": "negara_bagian_penjual"})
    )

    df = (
        df
        .join(agregat, on="order_id", how="inner")
        .join(utama, on="order_id")
        .rename(columns={"customer_state": "negara_bagian_pembeli"})
    )

    # fitur pembayaran
    metode = (
        payments
        .sort_values(["order_id", "payment_value"], ascending=[True, False])
        .drop_duplicates("order_id")
        .set_index("order_id")["payment_type"]
        .rename("metode_bayar")
    )

    ringkas_bayar = payments.groupby("order_id").agg(
        jumlah_metode_bayar=("payment_type", "nunique"),
        cicilan=("payment_installments", "max"),
    )

    df = df.join(metode, on="order_id").join(ringkas_bayar, on="order_id")

    # pesanan tanpa data pembayaran
    df["metode_bayar"] = df["metode_bayar"].fillna("not_defined")
    df["jumlah_metode_bayar"] = df["jumlah_metode_bayar"].fillna(1)
    df["cicilan"] = df["cicilan"].fillna(1)

    # fitur waktu
    waktu_beli = df["order_purchase_timestamp"]

    df["estimasi_hari"] = (df["order_estimated_delivery_date"] - waktu_beli.dt.normalize()).dt.days
    df["batas_kirim_hari"] = (df["batas_kirim"] - waktu_beli).dt.total_seconds() / 86400
    df["bulan"] = waktu_beli.dt.month
    df["hari_dalam_minggu"] = waktu_beli.dt.dayofweek
    df["jam"] = waktu_beli.dt.hour
    df["volume_pesanan_7_hari"] = volume_pesanan_sebelumnya(orders["order_purchase_timestamp"], waktu_beli)
    df["rasio_ongkir"] = hitung_rasio_ongkir(df["ongkir_total"], df["harga_total"])

    # riwayat penjual
    df = df.join(riwayat_penjual(df), on="order_id")

    df = df.sort_values("order_purchase_timestamp").reset_index(drop=True)

    return df, koord_state


def hitung_rasio_ongkir(ongkir_total, harga_total):
    return ongkir_total / np.clip(harga_total, 0.01, None)


# ---------------------------------------------------------------------------
# Pembagian data
# ---------------------------------------------------------------------------

def bagi_waktu(df, porsi_train=0.6, porsi_val=0.2):
    """Split kronologis 60/20/20 untuk data yang sudah urut waktu pembelian.

    Training hanya berisi pesanan yang sudah sampai sebelum validation dimulai.
    """
    batas_train = int(len(df) * porsi_train)
    batas_val = int(len(df) * (porsi_train + porsi_val))

    data_train = df.iloc[:batas_train]
    data_val = df.iloc[batas_train:batas_val]
    data_test = df.iloc[batas_val:]

    awal_val = data_val["order_purchase_timestamp"].iloc[0]
    data_train = data_train[data_train["order_delivered_customer_date"] < awal_val]

    return data_train, data_val, data_test


def bagi_acak(df, porsi_val=0.2, porsi_test=0.2, random_state=42):
    """Split acak berstratifikasi 60/20/20 (pembanding)."""
    data_train_val, data_test = train_test_split(
        df,
        test_size=porsi_test,
        random_state=random_state,
        stratify=df["terlambat"],
    )
    data_train, data_val = train_test_split(
        data_train_val,
        test_size=porsi_val / (1 - porsi_test),
        random_state=random_state,
        stratify=data_train_val["terlambat"],
    )

    return data_train, data_val, data_test


# ---------------------------------------------------------------------------
# Model (langkah 11, 12, dan 19)
# ---------------------------------------------------------------------------

def buat_preprocessor(fitur=FITUR):
    """Siapkan encoding kategori dan imputasi median untuk fitur yang dipilih."""
    kategori = [kolom for kolom in fitur if kolom in FITUR_KATEGORI]
    numerik = [kolom for kolom in fitur if kolom in FITUR_NUMERIK]

    return ColumnTransformer(
        [
            (
                "kategori",
                OneHotEncoder(
                    handle_unknown="infrequent_if_exist",
                    min_frequency=100,
                    sparse_output=False,
                ),
                kategori,
            ),
            ("numerik", SimpleImputer(strategy="median"), numerik),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def buat_model_final(nama_model, *, min_samples_leaf=1, max_depth=6, bobot_positif=1):
    """Pipeline 10 fitur dengan konfigurasi model dari notebook utama."""
    if nama_model == "Random Forest":
        model = RandomForestClassifier(
            n_estimators=200,
            min_samples_leaf=min_samples_leaf,
            random_state=42,
            n_jobs=-1,
        )
    elif nama_model == "XGBoost":
        model = XGBClassifier(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=max_depth,
            subsample=0.8,
            colsample_bytree=0.8,
            scale_pos_weight=bobot_positif,
            n_jobs=-1,
            random_state=42,
        )
    else:
        raise ValueError(f"Model tidak dikenal: {nama_model}")

    return Pipeline([
        ("pre", buat_preprocessor(FITUR_FINAL)),
        ("model", model),
    ])


def undersampling(X, y, random_state=42):
    minoritas = y[y == 1]
    mayoritas = y[y == 0].sample(
        n=len(minoritas),
        random_state=random_state
    )

    y_baru = pd.concat([mayoritas, minoritas]).sample(frac=1, random_state=random_state)
    return X.loc[y_baru.index], y_baru


def cari_threshold(y_asli, probabilitas):
    """Threshold dengan F1-score tertinggi. Mengembalikan (threshold, f1)."""
    precision, recall, threshold = precision_recall_curve(y_asli, probabilitas)

    f1 = 2 * precision * recall / (precision + recall + 1e-12)

    # elemen terakhir precision/recall tidak punya threshold
    indeks = int(np.argmax(f1[:-1]))

    return threshold[indeks], f1[indeks]


# ---------------------------------------------------------------------------
# Pesanan baru (dipakai app.py)
# ---------------------------------------------------------------------------

def jarak_kode_pos(zip_penjual, state_penjual, zip_pembeli, state_pembeli, koord_zip, koord_state):
    """Jarak garis lurus memakai median prefix atau median negara bagian."""
    lokasi = pd.DataFrame({
        "prefix": [int(prefix) if prefix else None for prefix in (zip_penjual, zip_pembeli)],
        "state": [state_penjual, state_pembeli],
    })
    lokasi = tambah_koordinat(lokasi, "prefix", "state", "lokasi", koord_zip, koord_state)
    lat1, lat2 = lokasi["lokasi_lat"]
    lng1, lng2 = lokasi["lokasi_lng"]
    return float(haversine_km(lat1, lng1, lat2, lng2))


def susun_pesanan(
    *,
    negara_bagian_penjual,
    negara_bagian_pembeli,
    jarak_km,
    jumlah_barang,
    jumlah_penjual,
    ongkir_total,
    berat_total_kg,
    volume_total_liter,
    estimasi_hari,
    beda_negara_bagian=None,
):
    """Susun FITUR_FINAL. Untuk beberapa penjual, masukkan beda wilayah agregat."""
    if beda_negara_bagian is None:
        beda_negara_bagian = negara_bagian_penjual != negara_bagian_pembeli

    baris = {
        "jarak_km": jarak_km,
        "beda_negara_bagian": int(beda_negara_bagian),
        "jumlah_barang": jumlah_barang,
        "jumlah_penjual": jumlah_penjual,
        "ongkir_total": ongkir_total,
        "berat_total_kg": berat_total_kg,
        "volume_total_liter": volume_total_liter,
        "estimasi_hari": estimasi_hari,
        "negara_bagian_pembeli": negara_bagian_pembeli,
        "negara_bagian_penjual": negara_bagian_penjual,
    }

    return pd.DataFrame([baris], columns=FITUR_FINAL)
