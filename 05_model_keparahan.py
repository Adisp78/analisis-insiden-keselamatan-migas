"""Langkah 6 (opsional): prediksi apakah sebuah insiden akan menjadi signifikan.

Jalankan setelah 02_bersihkan_data.py:
    python 05_model_keparahan.py

Target "signifikan" (disederhanakan dari kriteria PHMSA), terpenuhi salah satu:
  - ada korban meninggal atau cedera
  - terjadi kebakaran atau ledakan
  - tumpahan >= 50 barel (>= 5 barel untuk HVL, yang berbentuk gas)
  - total biaya >= US$150.000 (nominal, tanpa penyesuaian inflasi)

Fitur hanya memakai informasi yang diketahui saat insiden ditemukan, yaitu
tentang pipa dan lokasinya. Kolom dampak (biaya, tumpahan, korban, api) dan
narasi TIDAK dipakai, karena itulah yang membentuk target (kebocoran data).
"""
import io
import zipfile
from pathlib import Path

import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, classification_report, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

FOLDER_DATA = Path(__file__).parent / "data"
FILE_ZIP = FOLDER_DATA / "accident_hazardous_liquid_jan2010_present.zip"
FILE_TXT = "accident_hazardous_liquid_jan2010_present.txt"
TAHUN_BATAS = 2022

# Kolom mentah tambahan yang tidak ada di dataset bersih.
KOLOM_MENTAH = {
    "REPORT_NUMBER": "nomor_laporan",
    "ITEM_INVOLVED": "komponen",
    "INCIDENT_AREA_TYPE": "area",
    "PIPE_FACILITY_TYPE": "jenis_fasilitas",
    "MATERIAL_INVOLVED": "material",
    "CROSSING": "perlintasan",
    "ACCIDENT_PSIG": "tekanan_saat_kejadian",
    "MOP_PSIG": "tekanan_operasi_maks",
}

FITUR_KATEGORI = ["komoditas", "bagian_sistem", "darat_laut", "komponen", "area",
                  "jenis_fasilitas", "material", "perlintasan", "penyebab"]
FITUR_ANGKA = ["umur_pipa", "rasio_tekanan", "bulan"]


def siapkan_data():
    df = pd.read_csv(FOLDER_DATA / "insiden_bersih.csv.gz")
    with zipfile.ZipFile(FILE_ZIP) as arsip:
        mentah = pd.read_csv(io.BytesIO(arsip.read(FILE_TXT)), sep="\t",
                             encoding="latin-1", low_memory=False)
    df = df.merge(mentah[list(KOLOM_MENTAH)].rename(columns=KOLOM_MENTAH),
                  on="nomor_laporan", validate="one_to_one")

    df["umur_pipa"] = df["tahun"] - df["tahun_pemasangan"]
    # Tekanan saat kejadian dibanding batas operasi; 0 pada batas dianggap tidak diketahui.
    df["rasio_tekanan"] = (df["tekanan_saat_kejadian"]
                           / df["tekanan_operasi_maks"].where(df["tekanan_operasi_maks"] > 0))

    batas_barel = df["komoditas"].str.startswith("HVL").map({True: 5, False: 50})
    df["signifikan"] = (
        (df["korban_meninggal"] + df["korban_cedera"] > 0)
        | (df["terbakar"] == "YES")
        | (df["meledak"] == "YES")
        | (df["tumpahan_barel"] >= batas_barel)
        | (df["biaya_total_usd"] >= 150_000)
    ).astype(int)
    return df


def buat_pengolah(skala):
    angka = [SimpleImputer(strategy="median", add_indicator=True)]
    if skala:
        angka.append(StandardScaler())
    return make_column_transformer(
        (OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=10,
                       sparse_output=False),
         FITUR_KATEGORI),
        (make_pipeline(*angka), FITUR_ANGKA),
    )


def main():
    df = siapkan_data()
    X = df[FITUR_KATEGORI + FITUR_ANGKA].copy()
    X[FITUR_KATEGORI] = X[FITUR_KATEGORI].fillna("TIDAK DIKETAHUI")
    y = df["signifikan"]
    latih, uji = df["tahun"] < TAHUN_BATAS, df["tahun"] >= TAHUN_BATAS

    print(f"Insiden signifikan: {y.mean():.1%} dari {len(df)} laporan")
    print(f"Latih: {latih.sum()} (2010-{TAHUN_BATAS - 1}), "
          f"uji: {uji.sum()} ({TAHUN_BATAS}-{df['tahun'].max()})")

    model = {
        "Selalu tebak tidak signifikan": DummyClassifier(strategy="prior"),
        "Logistic Regression": make_pipeline(
            buat_pengolah(skala=True),
            LogisticRegression(max_iter=2000, class_weight="balanced")),
        "Gradient Boosting": make_pipeline(
            buat_pengolah(skala=False),
            HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05,
                                           max_iter=300, class_weight="balanced",
                                           random_state=42)),
    }

    print("\n=== Perbandingan (data uji) ===")
    print("  ROC AUC: 0,5 = tebakan acak, 1 = sempurna")
    print(f"  PR AUC : tebakan acak = {y[uji].mean():.2f} (porsi insiden signifikan)")
    for nama, m in model.items():
        m.fit(X[latih], y[latih])
        peluang = m.predict_proba(X[uji])[:, 1]
        print(f"  {nama:30} ROC AUC {roc_auc_score(y[uji], peluang):.3f}   "
              f"PR AUC {average_precision_score(y[uji], peluang):.3f}")

    terbaik = model["Gradient Boosting"]
    print("\n=== Rincian Gradient Boosting (ambang 0,5) ===")
    print(classification_report(y[uji], terbaik.predict(X[uji]),
                                target_names=["tidak signifikan", "signifikan"]))

    print("=== Fitur paling berpengaruh (penurunan ROC AUC jika diacak) ===")
    hasil = permutation_importance(terbaik, X[uji], y[uji], scoring="roc_auc",
                                   n_repeats=5, random_state=42)
    penting = pd.Series(hasil.importances_mean, index=X.columns).sort_values(ascending=False)
    print(penting.round(3).to_string())

    print("\n=== Porsi signifikan per bagian sistem (seluruh data) ===")
    print(df.groupby("bagian_sistem")["signifikan"].agg(["mean", "size"])
          .sort_values("mean", ascending=False).round(2).to_string())


if __name__ == "__main__":
    main()
