"""Langkah 1: kenali isi data PHMSA sebelum membuat apa pun.

Taruh file ZIP dari PHMSA di folder data/, lalu jalankan:
    python 01_cek_data.py
"""
import io
import zipfile
from pathlib import Path

import pandas as pd

FOLDER_DATA = Path(__file__).parent / "data"


def baca_tabel(arsip, nama):
    """Baca satu file di dalam ZIP tanpa mengekstraknya ke disk."""
    isi = io.BytesIO(arsip.read(nama))
    if nama.lower().endswith(".xlsx"):
        # File Excel bisa punya beberapa sheet; ambil sheet dengan baris terbanyak.
        sheets = pd.read_excel(isi, sheet_name=None)
        return max(sheets.values(), key=len)
    # File teks PHMSA diasumsikan dipisah tab.
    return pd.read_csv(isi, sep="\t", encoding="latin-1", low_memory=False)


def main():
    daftar_zip = sorted(FOLDER_DATA.glob("*.zip"))
    if not daftar_zip:
        print(f"Belum ada file ZIP di {FOLDER_DATA}")
        return

    for path_zip in daftar_zip:
        print(f"\n=== {path_zip.name} ===")
        with zipfile.ZipFile(path_zip) as arsip:
            for nama in arsip.namelist():
                if not nama.lower().endswith((".txt", ".csv", ".xlsx")):
                    print(f"-- {nama} (dilewati)")
                    continue
                try:
                    df = baca_tabel(arsip, nama)
                except Exception as error:
                    print(f"-- {nama}: gagal dibaca ({error})")
                    continue

                print(f"-- {nama}: {len(df)} baris, {len(df.columns)} kolom")
                # Tampilkan kolom yang kemungkinan dipakai di dashboard dan model.
                kata_kunci = ("YEAR", "DATE", "CAUSE", "STATE", "LATITUDE",
                              "LONGITUDE", "NARRATIVE", "COST", "FATAL",
                              "INJUR", "SERIOUS", "SIGNIFICANT")
                for kolom in df.columns:
                    if any(k in str(kolom).upper() for k in kata_kunci):
                        kosong = df[kolom].isna().mean() * 100
                        print(f"     {kolom}  (kosong {kosong:.0f}%)")

                cek_kualitas(df)


def cek_kualitas(df):
    """Periksa periode, duplikat, dan kewajaran nilai."""
    perlu = {"REPORT_NUMBER", "OPERATOR_ID", "LOCAL_DATETIME", "IYEAR",
             "LOCATION_LATITUDE", "LOCATION_LONGITUDE", "CAUSE", "NARRATIVE"}
    if not perlu <= set(df.columns):
        print(f"\n   Cek kualitas dilewati, kolom tidak ada: {perlu - set(df.columns)}")
        return

    tanggal = pd.to_datetime(df["LOCAL_DATETIME"], errors="coerce", format="mixed")
    print("\n   PERIODE")
    print(f"     Kejadian: {tanggal.min():%Y-%m-%d} s.d. {tanggal.max():%Y-%m-%d}")
    print(f"     Tanggal gagal dibaca: {tanggal.isna().sum()}")
    print(f"     IYEAR beda dengan tahun kejadian: {(tanggal.dt.year != df['IYEAR']).sum()}")
    print(df["IYEAR"].value_counts().sort_index().to_string())

    kunci = ["OPERATOR_ID", "LOCAL_DATETIME", "LOCATION_LATITUDE", "LOCATION_LONGITUDE"]
    print("\n   DUPLIKAT")
    print(f"     Baris identik: {df.duplicated().sum()}")
    print(f"     REPORT_NUMBER ganda: {df['REPORT_NUMBER'].duplicated().sum()}")
    print(f"     Baris dengan operator, waktu, dan lokasi sama: "
          f"{df.duplicated(kunci, keep=False).sum()}")

    lat, lon = df["LOCATION_LATITUDE"], df["LOCATION_LONGITUDE"]
    print("\n   KEWAJARAN NILAI")
    print(f"     Latitude: {lat.min():.2f} s.d. {lat.max():.2f}")
    print(f"     Longitude: {lon.min():.2f} s.d. {lon.max():.2f}")
    print(f"     Narasi kosong: {df['NARRATIVE'].isna().sum()}")
    for kolom in ("FATAL", "INJURE"):
        if kolom in df.columns:
            print(f"     {kolom}: total {df[kolom].sum():.0f}, "
                  f"pada {(df[kolom] > 0).sum()} laporan")
    print(df["CAUSE"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
