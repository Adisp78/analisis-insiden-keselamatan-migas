"""Langkah 4: dashboard interaktif insiden pipa cairan berbahaya (PHMSA).

Jalankan setelah 02_bersihkan_data.py:
    streamlit run app.py
"""
from pathlib import Path

import html

import folium
import pandas as pd
import plotly.express as px
import streamlit as st
from folium.plugins import FastMarkerCluster
from streamlit_folium import st_folium

FILE_DATA = Path(__file__).parent / "data" / "insiden_bersih.csv.gz"
WARNA = "#257de0"        # satu warna untuk semua grafik satu seri
WARNA_SAMAR = "#a9cbf2"  # tahun yang belum penuh

st.set_page_config(page_title="Insiden Pipa Migas AS", layout="wide")


@st.cache_data
def muat_data():
    df = pd.read_csv(FILE_DATA, parse_dates=["waktu_kejadian"])
    df["negara_bagian"] = df["negara_bagian"].fillna("LEPAS PANTAI")
    return df


def rapikan(fig, judul_x="", judul_y=""):
    """Gaya seragam: grid tipis, tanpa judul ganda, margin kecil."""
    fig.update_layout(margin=dict(l=0, r=10, t=10, b=0), height=360,
                      xaxis_title=judul_x, yaxis_title=judul_y, showlegend=False)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.2)")
    fig.update_xaxes(gridcolor="rgba(128,128,128,0.2)")
    return fig


def bar_horizontal(data, kolom_nilai, label_nilai, format_hover):
    data = data.sort_values(kolom_nilai)
    fig = px.bar(data, x=kolom_nilai, y=data.index, orientation="h",
                 color_discrete_sequence=[WARNA])
    fig.update_traces(hovertemplate="%{y}<br>" + label_nilai + ": %{x:" + format_hover + "}<extra></extra>")
    return rapikan(fig, label_nilai)


GAMBAR_TITIK = """
function (baris) {
    var titik = L.circleMarker(new L.LatLng(baris[0], baris[1]), {
        radius: 5, color: "%s", weight: 1, fillOpacity: 0.7
    });
    titik.bindPopup(baris[2], {maxWidth: 260});
    return titik;
}
""" % WARNA


def isi_popup(b):
    biaya = "tidak diketahui" if pd.isna(b.biaya_total_usd) else f"US${b.biaya_total_usd:,.0f}"
    return (f"<b>{b.waktu_kejadian:%d %b %Y}</b><br>{html.escape(str(b.operator))}<br>"
            f"{html.escape(b.penyebab)}<br>Tumpahan: {b.tumpahan_barel:,.1f} barel<br>"
            f"Biaya: {biaya}")


df = muat_data()

# ---------- Filter ----------
st.sidebar.header("Filter")
tahun_min, tahun_max = int(df["tahun"].min()), int(df["tahun"].max())
rentang = st.sidebar.slider("Tahun", tahun_min, tahun_max, (tahun_min, tahun_max))
pilih_penyebab = st.sidebar.multiselect("Penyebab", sorted(df["penyebab"].unique()),
                                        placeholder="Semua penyebab")
pilih_negara = st.sidebar.multiselect("Negara bagian", sorted(df["negara_bagian"].unique()),
                                      placeholder="Semua negara bagian")
pilih_lokasi = st.sidebar.radio("Lokasi", ["Semua", "ONSHORE", "OFFSHORE"],
                                format_func=lambda x: {"ONSHORE": "Darat",
                                                       "OFFSHORE": "Laut"}.get(x, x))

data = df[df["tahun"].between(*rentang)]
if pilih_penyebab:
    data = data[data["penyebab"].isin(pilih_penyebab)]
if pilih_negara:
    data = data[data["negara_bagian"].isin(pilih_negara)]
if pilih_lokasi != "Semua":
    data = data[data["darat_laut"] == pilih_lokasi]

st.sidebar.caption(
    "Sumber: PHMSA, laporan insiden pipa cairan berbahaya. "
    f"Data {tahun_max} belum penuh (sampai {df['waktu_kejadian'].max():%d %b %Y}). "
    "Biaya: perkiraan operator, dolar AS tanpa penyesuaian inflasi."
)

# ---------- Judul dan angka utama ----------
st.title("Insiden Pipa Cairan Berbahaya di Amerika Serikat")
st.caption(f"{rentang[0]}–{rentang[1]} · {len(data):,} insiden sesuai filter")

if data.empty:
    st.warning("Tidak ada insiden yang cocok dengan filter ini.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Jumlah insiden", f"{len(data):,}")
k2.metric("Tumpahan (barel)", f"{data['tumpahan_barel'].sum():,.0f}")
k3.metric("Median biaya per insiden", f"US${data['biaya_total_usd'].median():,.0f}")
k4.metric("Korban meninggal / cedera",
          f"{data['korban_meninggal'].sum():.0f} / {data['korban_cedera'].sum():.0f}")

# ---------- Tren ----------
st.subheader("Jumlah insiden per tahun")
tren = data.groupby("tahun").size().rename("jumlah").reset_index()
tren["status"] = tren["tahun"].map(lambda t: "Belum penuh" if t == tahun_max else "Penuh")
fig = px.bar(tren, x="tahun", y="jumlah", color="status",
             color_discrete_map={"Penuh": WARNA, "Belum penuh": WARNA_SAMAR})
fig.update_traces(hovertemplate="Tahun %{x}<br>%{y} insiden<extra></extra>")
st.plotly_chart(rapikan(fig, "", "Insiden"), width="stretch")
if tahun_max in tren["tahun"].values:
    st.caption(f"Batang lebih terang: tahun {tahun_max} belum penuh, jangan dibandingkan langsung.")

# ---------- Penyebab ----------
st.subheader("Penyebab: yang paling sering belum tentu yang paling mahal")
per_penyebab = data.groupby("penyebab").agg(
    jumlah=("nomor_laporan", "size"),
    median_biaya=("biaya_total_usd", "median"),
)
c1, c2 = st.columns(2)
with c1:
    st.markdown("**Jumlah insiden**")
    st.plotly_chart(bar_horizontal(per_penyebab, "jumlah", "Insiden", ",.0f"),
                    width="stretch")
with c2:
    st.markdown("**Median biaya per insiden (US$)**")
    st.plotly_chart(bar_horizontal(per_penyebab, "median_biaya", "US$", ",.0f"),
                    width="stretch")

# ---------- Lokasi ----------
st.subheader("Lokasi")
c1, c2 = st.columns([1, 2])
with c1:
    st.markdown("**10 negara bagian dengan insiden terbanyak**")
    teratas = data.groupby("negara_bagian").size().rename("jumlah").nlargest(10).to_frame()
    st.plotly_chart(bar_horizontal(teratas, "jumlah", "Insiden", ",.0f"),
                    width="stretch")
    st.caption("Jumlah belum dibagi panjang pipa, jadi bukan ukuran tingkat risiko.")
with c2:
    st.markdown("**Peta sebaran** (klik kelompok titik untuk memperbesar)")
    peta = folium.Map(location=[39, -98], zoom_start=4, tiles="OpenStreetMap")
    titik = [[b.latitude, b.longitude, isi_popup(b)] for b in data.itertuples()]
    # FastMarkerCluster menggambar titik di browser, jauh lebih cepat
    # daripada membuat ribuan marker satu per satu di Python.
    FastMarkerCluster(titik, callback=GAMBAR_TITIK).add_to(peta)
    st_folium(peta, height=400, use_container_width=True, returned_objects=[])

# ---------- Tabel ----------
st.subheader("Data insiden")
kolom_tabel = ["waktu_kejadian", "operator", "negara_bagian", "penyebab",
               "penyebab_rinci", "tumpahan_barel", "biaya_total_usd",
               "korban_meninggal", "korban_cedera"]
st.dataframe(data[kolom_tabel].sort_values("waktu_kejadian", ascending=False),
             width="stretch", hide_index=True)
st.download_button("Unduh data sesuai filter (CSV)",
                   data[kolom_tabel + ["narasi"]].to_csv(index=False).encode("utf-8"),
                   "insiden_terfilter.csv", "text/csv")
