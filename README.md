# Analisis Insiden Keselamatan Migas

Analisis insiden pipa di Amerika Serikat menggunakan data publik PHMSA
(Pipeline and Hazardous Materials Safety Administration).

**Status:** dalam pengerjaan (tahap persiapan data).

## Rencana

- [ ] Kenali dan bersihkan data
- [ ] Analisis tren, penyebab, dan lokasi insiden
- [ ] Dashboard interaktif (Streamlit, Plotly, Folium)
- [ ] Klasifikasi penyebab insiden dari teks narasi
- [ ] (Opsional) Prediksi tingkat keparahan insiden

## Cara menjalankan

Perintah berikut untuk Windows PowerShell.

1. Buat lingkungan virtual dan pasang library:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Unduh ZIP **Hazardous Liquid, January 2010 to present** dari
   [halaman data insiden PHMSA](https://www.phmsa.dot.gov/data-and-statistics/pipeline/distribution-transmission-gathering-lng-and-liquid-accident-and-incident-data),
   lalu taruh di folder `data/` tanpa diekstrak.

3. Lihat isi data:

   ```powershell
   .\.venv\Scripts\python.exe 01_cek_data.py
   ```
