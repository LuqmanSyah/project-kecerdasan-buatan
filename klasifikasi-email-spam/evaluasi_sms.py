"""Uji model email final pada SMS Indonesia asli tanpa melatih ulang.

Jalankan: python evaluasi_sms.py [path_atau_url]
"""

import argparse
import json
from pathlib import Path
from urllib.request import urlopen

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

from preprocessing import siapkan_teks

URL_SMS = (
    "https://raw.githubusercontent.com/nadyatyandra/"
    "IndonesianSMSSpamDetector/main/dataset/dataset_sms_spam_v1.csv"
)
JENIS_SMS = {0: "normal", 1: "penipuan", 2: "promo"}
FOLDER_MODEL = Path(__file__).parent / "models"


def muat_dataset(sumber=URL_SMS):
    opsi_csv = {"usecols": ["Teks", "label"], "dtype": {"Teks": str, "label": int}}
    if str(sumber).startswith(("https://", "http://")):
        with urlopen(sumber, timeout=10) as respons:
            df = pd.read_csv(respons, **opsi_csv)
    else:
        df = pd.read_csv(sumber, **opsi_csv)

    df = df.drop_duplicates(subset=["Teks"]).reset_index(drop=True)
    if df.empty or df["Teks"].isna().any() or not df["label"].isin(JENIS_SMS).all():
        raise ValueError("Dataset SMS harus berisi teks dan label 0, 1, atau 2.")

    return df.assign(jenis=df["label"].map(JENIS_SMS), spam=df["label"] > 0)


def evaluasi_model(pipeline, df, teks_siap):
    prediksi = pipeline.predict(teks_siap)
    precision, recall, f1, _ = precision_recall_fscore_support(
        df["spam"], prediksi, average="binary", zero_division=0
    )
    proporsi = df.assign(prediksi=prediksi).groupby("jenis")["prediksi"].mean()
    return {
        "accuracy": round(accuracy_score(df["spam"], prediksi), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1": round(float(f1), 4),
        "confusion_matrix": confusion_matrix(df["spam"], prediksi, labels=[0, 1]).tolist(),
        "ditandai_spam_per_jenis": proporsi.round(3).to_dict(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sumber", nargs="?", default=URL_SMS, help="Path atau URL dataset CSV")
    df = muat_dataset(parser.parse_args().sumber)
    teks_siap = df["Teks"].map(siapkan_teks)
    jumlah_spam = int(df["spam"].sum())
    per_jenis = df["jenis"].value_counts().reindex(JENIS_SMS.values(), fill_value=0)
    ringkasan = {
        "sumber": {
            "nama": "Dataset SMS Spam Bahasa Indonesia",
            "sitasi": "Rahmi & Wibisono (2016)",
            "url": URL_SMS,
        },
        "jumlah": {
            "total": len(df),
            "spam": jumlah_spam,
            "ham": len(df) - jumlah_spam,
            "per_jenis": per_jenis.to_dict(),
        },
    }

    for nama in ("naive_bayes", "svm"):
        pipeline = joblib.load(FOLDER_MODEL / f"{nama}.pkl")
        ringkasan[nama] = evaluasi_model(pipeline, df, teks_siap)

    hasil = json.dumps(ringkasan, ensure_ascii=False, indent=2)
    (FOLDER_MODEL / "metrik_sms.json").write_text(hasil + "\n", encoding="utf-8")
    print(hasil)


if __name__ == "__main__":
    main()
