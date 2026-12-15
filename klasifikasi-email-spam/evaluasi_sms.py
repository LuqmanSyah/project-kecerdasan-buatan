"""Uji generalisasi model email pada SMS Indonesia asli dan analisis penyebabnya.

Jalankan: python evaluasi_sms.py [path_atau_url_sms] [--email-csv path_email]
"""

import argparse
import json
import os
from pathlib import Path
from urllib.request import urlopen

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC

from preprocessing import siapkan_teks

URL_SMS = (
    "https://raw.githubusercontent.com/nadyatyandra/"
    "IndonesianSMSSpamDetector/main/dataset/dataset_sms_spam_v1.csv"
)
JENIS_SMS = {0: "normal", 1: "penipuan", 2: "promo"}
PANJANG_EMAIL = (10, 15, 20, 50, None)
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


def muat_email(path_csv):
    if not path_csv:
        from train import muat_data

        return muat_data()

    df = pd.read_csv(path_csv)
    # Samakan seleksi baris dengan train.muat_data agar split testing tetap sama.
    df = df.dropna(subset=["Pesan", "Kategori"]).drop_duplicates(subset=["Pesan"])
    df["label"] = df["Kategori"].str.lower().str.strip().map({"ham": 0, "spam": 1})
    df["teks"] = df["Pesan"].apply(siapkan_teks)
    return df[df["teks"].str.len() > 0].reset_index(drop=True)


def evaluasi_pemotongan_email(model, df):
    _, email_test, _, label_test = train_test_split(
        df["Pesan"], df["label"], test_size=0.2, random_state=42, stratify=df["label"]
    )
    per_panjang = {}
    for n in PANJANG_EMAIL:
        pesan = email_test if n is None else email_test.map(lambda teks: " ".join(teks.split()[:n]))
        teks_siap = pesan.map(siapkan_teks)
        hasil_model = {}
        for nama, pipeline in model.items():
            prediksi = pipeline.predict(teks_siap)
            (tn, fp), (fn, tp) = confusion_matrix(label_test, prediksi, labels=[0, 1]).tolist()
            hasil_model[nama] = {
                "accuracy": round(accuracy_score(label_test, prediksi), 4),
                "f1": round(f1_score(label_test, prediksi, zero_division=0), 4),
                "ham_dikira_spam": fp,
                "jumlah_ham": tn + fp,
                "spam_lolos": fn,
                "jumlah_spam": fn + tp,
            }
        per_panjang["utuh" if n is None else str(n)] = hasil_model

    return {
        "median_kata_email_testing": float(email_test.str.split().str.len().median()),
        "per_panjang": per_panjang,
    }


def evaluasi_in_domain(teks_siap, label):
    from train import ALPHA_TERBAIK, C_TERBAIK, buat_tfidf

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    metrik = ("accuracy", "precision", "recall", "f1")
    model = {
        "naive_bayes": MultinomialNB(alpha=ALPHA_TERBAIK),
        "svm": SVC(kernel="linear", C=C_TERBAIK, random_state=42),
    }
    ringkasan = {}
    for nama, estimator in model.items():
        pipeline = Pipeline([("tfidf", buat_tfidf()), ("model", estimator)])
        hasil = cross_validate(pipeline, teks_siap, label, cv=cv, scoring=metrik, error_score="raise")
        ringkasan[nama] = {
            m: {
                "mean": round(float(hasil[f"test_{m}"].mean()), 4),
                "std": round(float(hasil[f"test_{m}"].std()), 4),
            }
            for m in metrik
        }
    return ringkasan


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sumber", nargs="?", default=URL_SMS, help="Path atau URL dataset SMS")
    parser.add_argument(
        "--email-csv", default=os.environ.get("EMAIL_DATASET_PATH"),
        help="Path CSV email (default: EMAIL_DATASET_PATH atau dataset Kaggle)",
    )
    args = parser.parse_args()
    df = muat_dataset(args.sumber)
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

    model = {
        nama: joblib.load(FOLDER_MODEL / f"{nama}.pkl")
        for nama in ("naive_bayes", "svm")
    }
    for nama, pipeline in model.items():
        ringkasan[nama] = evaluasi_model(pipeline, df, teks_siap)

    ringkasan["pemotongan_email"] = evaluasi_pemotongan_email(model, muat_email(args.email_csv))
    ringkasan["in_domain"] = evaluasi_in_domain(teks_siap, df["spam"])

    hasil = json.dumps(ringkasan, ensure_ascii=False, indent=2)
    (FOLDER_MODEL / "metrik_sms.json").write_text(hasil + "\n", encoding="utf-8")
    print(hasil)


if __name__ == "__main__":
    main()
