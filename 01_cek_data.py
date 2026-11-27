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


if __name__ == "__main__":
    main()
