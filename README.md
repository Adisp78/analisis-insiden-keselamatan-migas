# Analisis Insiden Keselamatan Migas

Analisis insiden pipa di Amerika Serikat menggunakan data publik PHMSA
(Pipeline and Hazardous Materials Safety Administration).

**Status:** dalam pengerjaan (model klasifikasi teks selesai, berikutnya prediksi keparahan opsional).

## Rencana

- [x] Kenali dan bersihkan data
- [x] Analisis tren, penyebab, dan lokasi insiden (lihat [TEMUAN.md](TEMUAN.md))
- [x] Dashboard interaktif (Streamlit, Plotly, Folium)
- [x] Klasifikasi penyebab insiden dari teks narasi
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

4. Buat dataset bersih (`data/insiden_bersih.csv`):

   ```powershell
   .\.venv\Scripts\python.exe 02_bersihkan_data.py
   ```

5. Jalankan analisis dan dashboard:

   ```powershell
   .\.venv\Scripts\python.exe 03_analisis.py
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

   Dashboard terbuka di http://localhost:8501.

6. Latih model klasifikasi penyebab dari narasi:

   ```powershell
   .\.venv\Scripts\python.exe 04_model_teks.py
   ```

## Catatan data

- Data tahun 2026 belum penuh (kejadian terakhir yang tercatat: 5 Oktober 2026).
- Biaya dalam dolar AS apa adanya, belum disesuaikan inflasi.
