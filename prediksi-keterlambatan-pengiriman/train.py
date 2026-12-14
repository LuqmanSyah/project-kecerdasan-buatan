"""Melatih ulang model XGBoost final dari notebook dan menyimpannya ke folder models/.

Langkah dan parameter sama dengan notebook: label dan 23 fitur (langkah 5-7),
split 80:20 berstratifikasi dengan random_state=42 (langkah 10), XGBoost dengan
max_depth=6 (langkah 12 dan 18), dan threshold dengan F1-score tertinggi pada
prediksi out-of-fold 3-fold data training (langkah 19). Hasil evaluasinya
sama dengan baris "XGBoost (sesudah tuning)" di langkah 20, dengan sedikit
selisih yang mungkin muncul karena versi library berbeda.

Random Forest tidak dilatih ulang: kinerjanya setara, tetapi file modelnya
sekitar 119 MB.

Jalankan:  python train.py
"""

import json
import platform
from pathlib import Path

import joblib
import kagglehub
import numpy as np
import sklearn
import xgboost
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split

from fitur import FITUR, bangun_dataset, buat_xgb, cari_threshold, muat_tabel

MAX_DEPTH_TERBAIK = 6
FOLDER_MODEL = Path(__file__).parent / "models"


def hitung_metrik(y_asli, y_prediksi, probabilitas):
    return {
        "accuracy": accuracy_score(y_asli, y_prediksi),
        "precision": precision_score(y_asli, y_prediksi, pos_label=1, zero_division=0),
        "recall": recall_score(y_asli, y_prediksi, pos_label=1, zero_division=0),
        "f1": f1_score(y_asli, y_prediksi, pos_label=1, zero_division=0),
        "roc_auc": roc_auc_score(y_asli, probabilitas),
        "pr_auc": average_precision_score(y_asli, probabilitas),
    }


def bulatkan(metrik):
    return {k: round(float(v), 4) for k, v in metrik.items()}


def buat_referensi(df_train, koord_state):
    """Pilihan input dan nilai default untuk app.py, diambil dari data training."""
    median = df_train.median(numeric_only=True)

    return {
        "koordinat_negara_bagian": {
            state: [round(float(baris["geolocation_lat"]), 6), round(float(baris["geolocation_lng"]), 6)]
            for state, baris in koord_state.iterrows()
        },
        "negara_bagian_pembeli": sorted(df_train["negara_bagian_pembeli"].unique()),
        "negara_bagian_penjual": sorted(df_train["negara_bagian_penjual"].unique()),
        "kategori_produk": sorted(df_train["kategori_produk"].unique()),
        "metode_bayar": df_train["metode_bayar"].value_counts().index.tolist(),
        "nilai_default": {
            "harga_total": round(float(median["harga_total"]), 2),
            "ongkir_total": round(float(median["ongkir_total"]), 2),
            "berat_total_kg": round(float(median["berat_total_kg"]), 2),
            "volume_total_liter": round(float(median["volume_total_liter"]), 2),
            "estimasi_hari": int(median["estimasi_hari"]),
            "batas_kirim_hari": round(float(median["batas_kirim_hari"]), 2),
            "volume_pesanan_7_hari": int(median["volume_pesanan_7_hari"]),
        },
    }


def main():
    print("Memuat dataset...")
    path = kagglehub.dataset_download("olistbr/brazilian-ecommerce")
    df, koord_state = bangun_dataset(muat_tabel(path))

    X = df[FITUR]
    y = df["terlambat"]
    print(f"Jumlah pesanan: {len(df)} ({y.mean():.2%} terlambat)")

    # langkah 10: split acak 80:20
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    bobot_positif = (y_train == 0).sum() / (y_train == 1).sum()

    # langkah 19: threshold dari prediksi out-of-fold data training
    print("Mencari threshold (3-fold out-of-fold)...")
    skf3 = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    prob_oof = cross_val_predict(
        buat_xgb(bobot_positif, MAX_DEPTH_TERBAIK), X_train, y_train, cv=skf3, method="predict_proba"
    )[:, 1]
    threshold, f1_oof = cari_threshold(y_train, prob_oof)
    print(f"Threshold: {threshold:.3f} (F1 out-of-fold {f1_oof:.4f})")

    # langkah 20: model final
    print("Melatih model final...")
    model = buat_xgb(bobot_positif, MAX_DEPTH_TERBAIK).fit(X_train, y_train)
    prob_test = model.predict_proba(X_test)[:, 1]
    metrik_acak = hitung_metrik(y_test, (prob_test >= threshold).astype(int), prob_test)

    # langkah 22: split berdasarkan waktu (df sudah urut waktu beli)
    print("Menguji split berdasarkan waktu...")
    batas = int(len(df) * 0.8)
    model_waktu = buat_xgb(bobot_positif, MAX_DEPTH_TERBAIK).fit(X.iloc[:batas], y.iloc[:batas])
    prob_waktu = model_waktu.predict_proba(X.iloc[batas:])[:, 1]
    metrik_waktu = hitung_metrik(y.iloc[batas:], (prob_waktu >= threshold).astype(int), prob_waktu)

    FOLDER_MODEL.mkdir(exist_ok=True)

    # format sama dengan file .pkl dari notebook
    joblib.dump(
        {"pipeline": model, "threshold": float(threshold), "fitur": FITUR},
        FOLDER_MODEL / "model_xgb.pkl",
    )

    waktu = df["order_purchase_timestamp"]
    metrik = {
        "model": "XGBoost",
        "max_depth": MAX_DEPTH_TERBAIK,
        "threshold": round(float(threshold), 4),
        "f1_out_of_fold": round(float(f1_oof), 4),
        "jumlah_train": len(X_train),
        "jumlah_test": len(X_test),
        "persen_terlambat": round(float(y.mean()) * 100, 2),
        "split_acak": bulatkan(metrik_acak),
        "split_waktu": {
            **bulatkan(metrik_waktu),
            "periode_train": f"{waktu.iloc[0].date()} s/d {waktu.iloc[batas - 1].date()}",
            "periode_test": f"{waktu.iloc[batas].date()} s/d {waktu.iloc[-1].date()}",
            "persen_terlambat_test": round(float(y.iloc[batas:].mean()) * 100, 2),
        },
        "versi": {
            "python": platform.python_version(),
            "scikit-learn": sklearn.__version__,
            "xgboost": xgboost.__version__,
            "numpy": np.__version__,
        },
    }
    (FOLDER_MODEL / "metrik.json").write_text(json.dumps(metrik, indent=2) + "\n")

    referensi = buat_referensi(df.loc[X_train.index], koord_state)
    (FOLDER_MODEL / "referensi.json").write_text(json.dumps(referensi, indent=2, ensure_ascii=False) + "\n")

    print()
    print("Data testing split acak :", bulatkan(metrik_acak))
    print("Data testing split waktu:", bulatkan(metrik_waktu))
    print(f"Model tersimpan di folder {FOLDER_MODEL.name}/")


if __name__ == "__main__":
    main()
