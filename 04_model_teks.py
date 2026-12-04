"""Langkah 5: tebak kategori penyebab insiden dari teks narasi.

Jalankan setelah 02_bersihkan_data.py:
    python 04_model_teks.py

Model: TF-IDF + Logistic Regression.
Data latih: insiden 2010-2021. Data uji: insiden 2022 ke atas.
Pembagian berdasarkan waktu meniru pemakaian nyata: model dilatih dari
laporan lama, lalu dipakai untuk laporan baru.
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline

FOLDER = Path(__file__).parent
FILE_DATA = FOLDER / "data" / "insiden_bersih.csv.gz"
FILE_MODEL = FOLDER / "models" / "model_penyebab.joblib"
TAHUN_BATAS = 2022


def buat_model():
    return make_pipeline(
        TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),   # kata tunggal dan pasangan kata, mis. "internal corrosion"
            min_df=3,             # abaikan kata yang muncul di kurang dari 3 laporan
            sublinear_tf=True,
        ),
        LogisticRegression(
            max_iter=2000,
            class_weight="balanced",  # kategori kecil tidak tenggelam oleh kategori besar
        ),
    )


def kata_penting(model, jumlah=8):
    """Kata dengan bobot tertinggi untuk tiap kategori."""
    tfidf, logreg = model[0], model[1]
    kata = tfidf.get_feature_names_out()
    for label, bobot in zip(logreg.classes_, logreg.coef_):
        teratas = kata[bobot.argsort()[::-1][:jumlah]]
        print(f"  {label}: {', '.join(teratas)}")


def main():
    df = pd.read_csv(FILE_DATA).dropna(subset=["narasi"])
    latih = df[df["tahun"] < TAHUN_BATAS]
    uji = df[df["tahun"] >= TAHUN_BATAS]
    print(f"Data latih: {len(latih)} laporan (2010-{TAHUN_BATAS - 1})")
    print(f"Data uji  : {len(uji)} laporan ({TAHUN_BATAS}-{df['tahun'].max()})")

    # Pembanding: selalu menebak kategori terbanyak.
    dasar = DummyClassifier(strategy="most_frequent").fit(latih["narasi"], latih["penyebab"])
    tebak_dasar = dasar.predict(uji["narasi"])

    model = buat_model().fit(latih["narasi"], latih["penyebab"])
    tebak = model.predict(uji["narasi"])

    print("\n=== Perbandingan (data uji) ===")
    for nama, hasil in (("Selalu tebak terbanyak", tebak_dasar), ("TF-IDF + LogReg", tebak)):
        akurasi = (hasil == uji["penyebab"]).mean()
        f1 = f1_score(uji["penyebab"], hasil, average="macro")
        print(f"  {nama:24} akurasi {akurasi:.1%}   macro F1 {f1:.3f}")

    print("\n=== Rincian per kategori ===")
    print(classification_report(uji["penyebab"], tebak, digits=2, zero_division=0))

    print("=== Confusion matrix (baris = asli, kolom = tebakan) ===")
    label = sorted(df["penyebab"].unique())
    singkat = ["KOROSI", "PERALATAN", "GALIAN", "OPERASI", "MATERIAL",
               "ALAM", "LAIN", "LUAR_LAIN"]  # urutan sama dengan label
    cm = pd.DataFrame(confusion_matrix(uji["penyebab"], tebak, labels=label),
                      index=singkat, columns=singkat)
    print(cm.to_string())

    print("\n=== Kata paling menentukan per kategori ===")
    kata_penting(model)

    print("\n=== Contoh tebakan yang salah ===")
    salah = uji[tebak != uji["penyebab"]].assign(tebakan=tebak[tebak != uji["penyebab"]])
    for b in salah.sample(3, random_state=1).itertuples():
        print(f"- Asli: {b.penyebab} | Tebakan: {b.tebakan}\n  {b.narasi[:250]}...")

    FILE_MODEL.parent.mkdir(exist_ok=True)
    joblib.dump(model, FILE_MODEL)
    print(f"\nModel disimpan: {FILE_MODEL.relative_to(FOLDER)}")


if __name__ == "__main__":
    main()
