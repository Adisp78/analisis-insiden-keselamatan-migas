"""Langkah 2: buat satu dataset bersih dari data mentah PHMSA.

Jalankan:
    python 02_bersihkan_data.py

Hasil: data/insiden_bersih.csv.gz. Data mentah tidak diubah.
"""
import io
import zipfile
from pathlib import Path

import pandas as pd

FOLDER_DATA = Path(__file__).parent / "data"
FILE_ZIP = FOLDER_DATA / "accident_hazardous_liquid_jan2010_present.zip"
FILE_TXT = "accident_hazardous_liquid_jan2010_present.txt"
FILE_HASIL = FOLDER_DATA / "insiden_bersih.csv.gz"  # dikompres, ikut di-commit untuk deploy

# Kolom yang dipakai: nama asli PHMSA -> nama baru.
KOLOM = {
    "REPORT_NUMBER": "nomor_laporan",
    "IYEAR": "tahun",
    "LOCAL_DATETIME": "waktu_kejadian",
    "NAME": "operator",
    "ON_OFF_SHORE": "darat_laut",
    "ONSHORE_STATE_ABBREVIATION": "negara_bagian",
    "LOCATION_LATITUDE": "latitude",
    "LOCATION_LONGITUDE": "longitude",
    "SYSTEM_PART_INVOLVED": "bagian_sistem",
    "COMMODITY_RELEASED_TYPE": "komoditas",
    "UNINTENTIONAL_RELEASE_BBLS": "tumpahan_barel",
    "CAUSE": "penyebab",
    "CAUSE_DETAILS": "penyebab_rinci",
    "FATAL": "korban_meninggal",
    "INJURE": "korban_cedera",
    "IGNITE_IND": "terbakar",
    "EXPLODE_IND": "meledak",
    "INSTALLATION_YEAR": "tahun_pemasangan",
    "NARRATIVE": "narasi",
}

KOLOM_BIAYA = [
    "EST_COST_OPER_PAID",
    "EST_COST_GAS_RELEASED",
    "EST_COST_PROP_DAMAGE",
    "EST_COST_EMERGENCY",
    "EST_COST_ENVIRONMENTAL",
    "EST_COST_OTHER",
]


def baca_mentah():
    with zipfile.ZipFile(FILE_ZIP) as arsip:
        isi = io.BytesIO(arsip.read(FILE_TXT))
    return pd.read_csv(isi, sep="\t", encoding="latin-1", low_memory=False)


def bersihkan(mentah):
    df = mentah[list(KOLOM)].rename(columns=KOLOM)

    df["waktu_kejadian"] = pd.to_datetime(df["waktu_kejadian"], format="mixed")
    df["bulan"] = df["waktu_kejadian"].dt.month
    # Tahun terakhir di data belum penuh, jadi ditandai.
    df["tahun_lengkap"] = df["tahun"] < df["tahun"].max()

    # Biaya total dibiarkan kosong kalau ada komponen yang kosong,
    # supaya tidak terlihat lebih kecil dari sebenarnya.
    # Nilainya dolar apa adanya (belum disesuaikan inflasi).
    df["biaya_total_usd"] = mentah[KOLOM_BIAYA].sum(axis=1, min_count=len(KOLOM_BIAYA))

    # Tahun pemasangan terbaca sebagai teks; isi yang bukan angka jadi kosong.
    pasang = pd.to_numeric(df["tahun_pemasangan"], errors="coerce")
    wajar = pasang.between(1850, df["tahun"])
    df["tahun_pemasangan"] = pasang.where(wajar).astype("Int64")

    # Rapikan spasi, lalu kosongkan narasi yang isinya hanya alamat email.
    narasi = df["narasi"].str.replace(r"\s+", " ", regex=True).str.strip()
    hanya_email = narasi.str.fullmatch(r"\S+@\S+\.\S+", na=False)
    df["narasi"] = narasi.mask(hanya_email | (narasi == ""))

    for kolom in ("terbakar", "meledak"):
        df[kolom] = df[kolom].fillna("TIDAK DIKETAHUI")

    return df.sort_values("waktu_kejadian").reset_index(drop=True)


def main():
    mentah = baca_mentah()
    df = bersihkan(mentah)

    # Pembersihan ini tidak boleh membuang atau menggandakan laporan.
    assert len(df) == len(mentah), "jumlah baris berubah"
    assert df["nomor_laporan"].is_unique, "nomor laporan ganda"

    df.to_csv(FILE_HASIL, index=False, encoding="utf-8")

    print(f"Disimpan: {FILE_HASIL.name} ({len(df)} baris, {len(df.columns)} kolom)")
    print("\nJumlah nilai kosong per kolom:")
    kosong = df.isna().sum()
    print(kosong[kosong > 0].to_string())


if __name__ == "__main__":
    main()
