"""Latih ulang konfigurasi terpilih di notebook utama dengan python train.py."""

import json
import platform
from pathlib import Path

import joblib
import kagglehub
import numpy as np
import pandas as pd
import sklearn
import xgboost
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    accuracy_score, average_precision_score, confusion_matrix,
    f1_score, precision_score, recall_score, roc_auc_score,
)

from fitur import (
    FITUR_FINAL, bagi_acak, bagi_waktu, bangun_dataset, buat_model_final,
    cari_threshold, koordinat_median, muat_tabel, undersampling,
)

MODEL_FINAL = "XGBoost"
PARAMETER_TUNING = {
    "Random Forest": {"min_samples_leaf": 20},
    "XGBoost": {"max_depth": 3},
}
BALANCING = {
    "Random Forest": "Random Undersampling 1:1",
    "XGBoost": "Class Weighting",
}
STRATEGI_DUMMY = {
    "Dummy most_frequent": "most_frequent",
    "Dummy stratified": "stratified",
}
FOLDER_MODEL = Path(__file__).parent / "models"


def hitung_metrik(y_asli, probabilitas, threshold):
    prediksi = (probabilitas >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_asli, prediksi, labels=[0, 1]).ravel()

    return {
        "threshold": float(threshold),
        "accuracy": accuracy_score(y_asli, prediksi),
        "precision": precision_score(y_asli, prediksi, zero_division=0),
        "recall": recall_score(y_asli, prediksi, zero_division=0),
        "f1": f1_score(y_asli, prediksi, zero_division=0),
        "roc_auc": roc_auc_score(y_asli, probabilitas),
        "ap": average_precision_score(y_asli, probabilitas),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }


def latih_model(data_train):
    X_train, y_train = data_train[FITUR_FINAL], data_train["terlambat"]
    X_under, y_under = undersampling(X_train, y_train)
    bobot_positif = (y_train == 0).sum() / (y_train == 1).sum()

    model = {
        "Random Forest": buat_model_final(
            "Random Forest", **PARAMETER_TUNING["Random Forest"]
        ).fit(X_under, y_under),
        "XGBoost": buat_model_final(
            "XGBoost", bobot_positif=bobot_positif, **PARAMETER_TUNING["XGBoost"]
        ).fit(X_train, y_train),
    }
    for nama, strategi in STRATEGI_DUMMY.items():
        model[nama] = DummyClassifier(strategy=strategi, random_state=42).fit(X_train, y_train)

    return model


def evaluasi_split(model, data_val, data_test):
    X_val, y_val = data_val[FITUR_FINAL], data_val["terlambat"]
    X_test, y_test = data_test[FITUR_FINAL], data_test["terlambat"]
    hasil_val, hasil_test = {}, {}

    for nama, pipeline in model.items():
        prob_val = pipeline.predict_proba(X_val)[:, 1]
        threshold = 0.5 if nama in STRATEGI_DUMMY else cari_threshold(y_val, prob_val)[0]
        hasil_val[nama] = hitung_metrik(y_val, prob_val, threshold)

        prob_test = pipeline.predict_proba(X_test)[:, 1]
        hasil_test[nama] = hitung_metrik(y_test, prob_test, threshold)

    return hasil_val, hasil_test


def ringkas_split(data_split):
    ringkasan = {}
    for nama, data in zip(["training", "validation", "testing"], data_split):
        waktu = data["order_purchase_timestamp"]
        ringkasan[nama] = {
            "tanggal_awal": str(waktu.min().date()),
            "tanggal_akhir": str(waktu.max().date()),
            "jumlah_pesanan": len(data),
            "persen_terlambat": float(data["terlambat"].mean() * 100),
        }
    return ringkasan


def buat_referensi(df_train, koord_state):
    """Pilihan kategori dan median numerik dari training split waktu."""
    median = df_train[FITUR_FINAL].median(numeric_only=True)
    return {
        "koordinat_negara_bagian": {
            state: [float(baris["geolocation_lat"]), float(baris["geolocation_lng"])]
            for state, baris in koord_state.iterrows()
        },
        "negara_bagian_pembeli": sorted(df_train["negara_bagian_pembeli"].dropna().unique()),
        "negara_bagian_penjual": sorted(df_train["negara_bagian_penjual"].dropna().unique()),
        "kategori_produk": sorted(df_train["kategori_produk"].dropna().unique()),
        "metode_bayar": df_train["metode_bayar"].value_counts().index.tolist(),
        "nilai_default": {kolom: float(nilai) for kolom, nilai in median.items()},
    }


def main():
    path = kagglehub.dataset_download("olistbr/brazilian-ecommerce/versions/2")
    tabel = muat_tabel(path)
    df, koord_state = bangun_dataset(tabel)
    print(f"Jumlah pesanan {len(df)} ({df['terlambat'].mean():.2%} terlambat)")

    split_waktu = bagi_waktu(df)
    train_waktu, val_waktu, test_waktu = split_waktu
    print("Melatih model split waktu")
    model_waktu = latih_model(train_waktu)
    hasil_val, hasil_waktu = evaluasi_split(model_waktu, val_waktu, test_waktu)
    threshold_final = hasil_val[MODEL_FINAL]["threshold"]

    split_acak = bagi_acak(df)
    train_acak, val_acak, test_acak = split_acak
    print("Melatih model pembanding split acak")
    model_acak = latih_model(train_acak)
    _, hasil_acak = evaluasi_split(model_acak, val_acak, test_acak)

    FOLDER_MODEL.mkdir(exist_ok=True)
    joblib.dump({
        "pipeline": model_waktu[MODEL_FINAL],
        "threshold": threshold_final,
        "fitur": FITUR_FINAL,
        "model": MODEL_FINAL,
    }, FOLDER_MODEL / "model_final.pkl")

    nama_model = list(PARAMETER_TUNING)
    parameter_model = {
        "Random Forest": ["n_estimators", "min_samples_leaf", "random_state", "n_jobs"],
        "XGBoost": [
            "n_estimators", "learning_rate", "max_depth", "subsample", "colsample_bytree",
            "scale_pos_weight", "random_state", "n_jobs",
        ],
    }
    metrik = {
        "model": MODEL_FINAL,
        "hyperparameter": {
            nama: {k: model_waktu[nama].named_steps["model"].get_params()[k] for k in parameter_model[nama]}
            for nama in nama_model
        },
        "balancing": BALANCING,
        "fitur": FITUR_FINAL,
        "threshold": threshold_final,
        "subset": {"waktu": ringkas_split(split_waktu), "acak": ringkas_split(split_acak)},
        "validation": {nama: hasil_val[nama] for nama in nama_model},
        "split_waktu": {nama: hasil_waktu[nama] for nama in nama_model},
        "split_acak": {nama: hasil_acak[nama] for nama in nama_model},
        "dummy": {
            "validation": {nama: hasil_val[nama] for nama in STRATEGI_DUMMY},
            "split_waktu": {nama: hasil_waktu[nama] for nama in STRATEGI_DUMMY},
            "split_acak": {nama: hasil_acak[nama] for nama in STRATEGI_DUMMY},
        },
        "versi": {
            "python": platform.python_version(),
            "scikit-learn": sklearn.__version__,
            "xgboost": xgboost.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "joblib": joblib.__version__,
        },
    }
    (FOLDER_MODEL / "metrik.json").write_text(json.dumps(metrik, indent=2) + "\n", encoding="utf-8")

    referensi = buat_referensi(train_waktu, koord_state)
    (FOLDER_MODEL / "referensi.json").write_text(json.dumps(referensi, indent=2) + "\n", encoding="utf-8")

    koord_zip, _ = koordinat_median(tabel["geolocation"])
    koord_zip = koord_zip.rename_axis("prefix").rename(columns={
        "geolocation_lat": "lat",
        "geolocation_lng": "lng",
    })
    koord_zip.index = koord_zip.index.map("{:05d}".format)
    koord_zip.to_csv(FOLDER_MODEL / "koordinat_kode_pos.csv")

    for judul, hasil in [
        ("Validation split waktu", hasil_val),
        ("Testing split waktu", hasil_waktu),
        ("Testing split acak", hasil_acak),
    ]:
        print(judul)
        print(pd.DataFrame(hasil).T.round(4).to_string())


if __name__ == "__main__":
    main()
