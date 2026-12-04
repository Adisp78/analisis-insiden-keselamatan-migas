"""Langkah 3: analisis tren, penyebab, lokasi, dan dampak insiden.

Jalankan setelah 02_bersihkan_data.py:
    python 03_analisis.py
"""
from pathlib import Path

import pandas as pd

FILE_DATA = Path(__file__).parent / "data" / "insiden_bersih.csv.gz"


def judul(teks):
    print(f"\n=== {teks} ===")


def ringkas(df, kolom):
    """Jumlah, porsi, dan dampak per kelompok."""
    hasil = df.groupby(kolom).agg(
        jumlah=("nomor_laporan", "size"),
        median_biaya=("biaya_total_usd", "median"),
        total_biaya_juta=("biaya_total_usd", "sum"),
        total_barel=("tumpahan_barel", "sum"),
    )
    hasil["total_biaya_juta"] /= 1e6
    hasil["persen_jumlah"] = hasil["jumlah"] / len(df) * 100
    hasil["persen_biaya"] = hasil["total_biaya_juta"] / hasil["total_biaya_juta"].sum() * 100
    return hasil.sort_values("jumlah", ascending=False).round(1)


def main():
    df = pd.read_csv(FILE_DATA)
    # Tren antar tahun hanya memakai tahun yang sudah penuh.
    penuh = df[df["tahun_lengkap"]]

    judul("Jumlah insiden per tahun (tahun penuh)")
    print(penuh.groupby("tahun").size().to_string())

    judul("Penyebab")
    print(ringkas(df, "penyebab").to_string())

    judul("Penyebab per periode (rata-rata insiden per tahun)")
    periode = pd.cut(penuh["tahun"], [2009, 2014, 2019, 2025],
                     labels=["2010-2014", "2015-2019", "2020-2025"])
    lama = periode.map({"2010-2014": 5, "2015-2019": 5, "2020-2025": 6}).astype(int)
    per_tahun = (1 / lama).groupby([penuh["penyebab"], periode], observed=True).sum()
    print(per_tahun.unstack().round(1).to_string())

    judul("10 negara bagian dengan insiden terbanyak")
    print(ringkas(df, "negara_bagian").head(10).to_string())

    judul("Bagian sistem")
    print(ringkas(df, "bagian_sistem").to_string())

    judul("10 insiden termahal")
    mahal = df.nlargest(10, "biaya_total_usd")
    print(mahal[["tahun", "operator", "negara_bagian", "penyebab",
                 "biaya_total_usd"]].to_string(index=False))
    porsi = mahal["biaya_total_usd"].sum() / df["biaya_total_usd"].sum() * 100
    print(f"Porsi 10 insiden ini dari total biaya: {porsi:.1f}%")

    judul("Porsi biaya per penyebab TANPA 2 insiden termahal")
    tanpa = df.drop(df["biaya_total_usd"].nlargest(2).index)
    biaya = tanpa.groupby("penyebab")["biaya_total_usd"].sum()
    print((biaya / biaya.sum() * 100).sort_values(ascending=False).round(1).to_string())

    judul("Korban dan kebakaran per penyebab")
    korban = df.groupby("penyebab").agg(
        meninggal=("korban_meninggal", "sum"),
        cedera=("korban_cedera", "sum"),
        terbakar=("terbakar", lambda s: (s == "YES").sum()),
    )
    korban["persen_terbakar"] = korban["terbakar"] / df.groupby("penyebab").size() * 100
    print(korban.sort_values("persen_terbakar", ascending=False).round(1).to_string())


if __name__ == "__main__":
    main()
