# Analisis Insiden Keselamatan Pipa Migas

Analisis 6.071 laporan insiden pipa cairan berbahaya (minyak mentah, BBM,
HVL, CO2) di Amerika Serikat tahun 2010–2026, memakai data publik
**PHMSA** (Pipeline and Hazardous Materials Safety Administration).

Proyek ini mencakup pembersihan data, analisis tren dan penyebab,
dashboard interaktif, serta dua model machine learning untuk mendukung
keputusan HSE (Health, Safety & Environment).

**Demo dashboard:** _(tautan Streamlit Cloud menyusul)_

![Dashboard: tren insiden per tahun](docs/dashboard_tren.jpg)
![Dashboard: penyebab dan peta sebaran](docs/dashboard_penyebab_peta.jpg)

## Temuan utama

- **Insiden turun sekitar 42%** dari puncaknya, 460 (2015) menjadi 269 (2025).
  Namun insiden akibat **korosi hampir tidak membaik** (sekitar 80 per tahun).
- **Yang paling sering bukan yang paling mahal.** Kegagalan peralatan mencakup
  45,5% insiden tetapi hanya 9,2% biaya.
- **Biaya sangat terpusat:** 10 insiden termahal menyumbang 46,3% total biaya.
- **Kerusakan akibat penggalian** hanya 3,3% insiden, tetapi median biayanya
  tertinggi dan terkait dengan 8 dari 16 korban meninggal.
- **Jalur pipa darat** mencakup 30,7% insiden tetapi 81,5% biaya.

Rincian dan batasan analisis ada di [TEMUAN.md](TEMUAN.md).

## Model machine learning

Kedua model dilatih dengan laporan 2010–2021 dan diuji pada laporan
2022–2026, meniru pemakaian nyata (belajar dari masa lalu, dipakai untuk
laporan baru).

| Model | Tugas | Hasil pada data uji |
|---|---|---|
| TF-IDF + Logistic Regression | Menebak kategori penyebab dari teks narasi (8 kelas) | Akurasi 78,7% (pembanding 44,8%), macro F1 0,59 |
| Logistic Regression / Gradient Boosting | Memprediksi apakah insiden akan signifikan, hanya dari informasi saat kejadian | ROC AUC 0,73 (tebakan acak 0,50) |

Model keparahan sengaja **tidak memakai** biaya, tumpahan, korban, api, dan
narasi, karena kolom-kolom itu membentuk target (mencegah kebocoran data).

## Teknologi

Python · pandas · Plotly · Folium · Streamlit · scikit-learn

## Struktur proyek

| File | Isi |
|---|---|
| `01_cek_data.py` | Memeriksa data mentah: periode, duplikat, nilai kosong |
| `02_bersihkan_data.py` | Membuat `data/insiden_bersih.csv.gz` (22 kolom) |
| `03_analisis.py` | Analisis tren, penyebab, lokasi, dan biaya |
| `04_model_teks.py` | Model klasifikasi penyebab dari narasi |
| `05_model_keparahan.py` | Model prediksi insiden signifikan |
| `app.py` | Dashboard Streamlit |
| `TEMUAN.md` | Temuan, hasil model, dan batasan |

## Cara menjalankan

Perintah untuk Windows PowerShell, dengan Python 3.13.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Dashboard, `03_analisis.py`, dan `04_model_teks.py` langsung bisa dijalankan
karena data bersih sudah tersedia di repository.

Untuk `01_cek_data.py`, `02_bersihkan_data.py`, dan `05_model_keparahan.py`,
unduh dulu ZIP **Hazardous Liquid, January 2010 to present** dari
[halaman data insiden PHMSA](https://www.phmsa.dot.gov/data-and-statistics/pipeline/distribution-transmission-gathering-lng-and-liquid-accident-and-incident-data),
lalu taruh di folder `data/` tanpa diekstrak.

## Batasan

- Data tahun 2026 belum penuh (kejadian terakhir: 5 Oktober 2026).
- Jumlah insiden belum dibagi panjang pipa, jadi bukan ukuran tingkat risiko.
- Biaya berupa perkiraan operator, dalam dolar AS tanpa penyesuaian inflasi.
- Definisi "insiden signifikan" disederhanakan dari kriteria PHMSA.

## Sumber data

U.S. Department of Transportation, PHMSA — Hazardous Liquid Accident Data,
January 2010 to present. Data publik pemerintah AS.
