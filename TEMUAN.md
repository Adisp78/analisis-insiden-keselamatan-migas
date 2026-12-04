# Temuan awal: insiden pipa cairan berbahaya di AS

Sumber: data PHMSA, 6.071 laporan, 1 Januari 2010 s.d. 5 Oktober 2026.
Angka dihasilkan oleh `03_analisis.py`.

1. **Jumlah insiden turun dari puncaknya.** Dari 460 (2015) menjadi 269 (2025),
   turun sekitar 42%. Tahun 2026 tidak dibandingkan karena belum penuh.

2. **Korosi hampir tidak membaik.** Rata-rata per tahun: 82,4 (2010-2014),
   79,2 (2015-2019), 78,2 (2020-2025). Pada periode yang sama, kegagalan
   peralatan dan kesalahan operasi turun lebih jelas pada periode terakhir.

3. **Yang paling sering bukan yang paling mahal.** Kegagalan peralatan
   mencakup 45,5% insiden tetapi hanya 9,2% total biaya.

4. **Biaya sangat terpusat.** Sepuluh insiden termahal menyumbang 46,3% total
   biaya. Kegagalan material/las mencakup 48,1% biaya, tetapi tanpa 2 insiden
   termahal porsinya turun menjadi sekitar seperempat.

5. **Kerusakan akibat penggalian jarang tetapi berat.** Hanya 3,3% insiden,
   namun median biayanya tertinggi (sekitar US$303 ribu) dan terkait dengan
   8 dari 16 korban meninggal.

6. **Jalur pipa lebih mahal daripada fasilitas.** Jalur pipa darat (termasuk
   lokasi katup) mencakup 30,7% insiden tetapi 81,5% total biaya.

7. **Texas mencatat insiden terbanyak,** yaitu 41% dari seluruh laporan.

## Model klasifikasi penyebab dari narasi

TF-IDF + Logistic Regression (`04_model_teks.py`), dilatih pada laporan
2010-2021 dan diuji pada 1.389 laporan 2022-2026.

| Model | Akurasi | Macro F1 |
|---|---|---|
| Selalu menebak kategori terbanyak | 44,8% | 0,08 |
| TF-IDF + Logistic Regression | 78,7% | 0,59 |

- Paling baik untuk korosi (F1 0,89) dan kegagalan peralatan (F1 0,85).
- Kerusakan galian mudah dikenali (recall 94%) dari kata seperti
  "excavator" dan "backhoe".
- Paling buruk untuk kategori "lain-lain" (F1 0,04 dan 0,29). Wajar, karena
  kategori ini memang berisi kejadian yang tidak masuk kategori lain.
- Kegunaan: memeriksa ulang label penyebab atau memberi saran kategori untuk
  laporan baru, bukan menggantikan investigasi.

## Model prediksi insiden signifikan

`05_model_keparahan.py` menebak apakah insiden akan menjadi signifikan
(ada korban, api/ledakan, tumpahan besar, atau biaya >= US$150.000) hanya dari
informasi yang diketahui saat insiden ditemukan: komoditas, area, komponen,
umur pipa, rasio tekanan, dan penyebab. Kolom dampak dan narasi sengaja tidak
dipakai supaya tidak terjadi kebocoran data. Latih 2010-2021, uji 2022-2026.

| Model | ROC AUC | PR AUC |
|---|---|---|
| Tebakan dasar | 0,50 | 0,40 |
| Logistic Regression | 0,73 | 0,67 |
| Gradient Boosting | 0,74 | 0,65 |

- Model yang lebih rumit tidak lebih baik, jadi Logistic Regression yang
  sederhana sudah cukup.
- Faktor paling berpengaruh: jenis komoditas dan area kejadian (di atas tanah,
  bawah tanah, atau tangki).
- Insiden di jalur pipa darat 55% signifikan, sedangkan di stasiun pompa dan
  terminal hanya 22-25%.
- Daya prediksinya sedang. Cocok untuk membantu memprioritaskan respons, bukan
  untuk keputusan otomatis.
- Penyebab dipakai sebagai fitur, padahal pada laporan awal penyebab bisa
  belum pasti. Ini perlu diingat bila model dipakai sungguhan.

## Batasan

- Jumlah insiden belum dibagi panjang pipa atau volume yang dialirkan, jadi
  tidak menunjukkan negara bagian atau penyebab mana yang paling berisiko.
- Penurunan jumlah insiden tidak otomatis berarti pipa lebih aman. Penyebab
  penurunan belum diteliti.
- Biaya dalam dolar apa adanya (belum disesuaikan inflasi), berupa perkiraan
  operator.
- Korban meninggal dan cedera sangat sedikit, sehingga porsinya mudah berubah
  oleh satu kejadian.
