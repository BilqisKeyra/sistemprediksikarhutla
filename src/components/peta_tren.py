import pandas as pd
import plotly.express as px
import streamlit as st

HOTSPOT = "data/hotspot_all_clean.xlsx"
NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


@st.cache_data
def _baca_hotspot():
    df = pd.read_excel(HOTSPOT, sheet_name="Detail")
    for kolom in ["Provinsi", "Kab Kota"]:
        df[kolom] = df[kolom].astype(str).str.strip().str.upper()
    tanggal = pd.to_datetime(df["Tanggal"], dayfirst=True, errors="coerce")
    df["Tahun"] = tanggal.dt.year.astype("Int64")
    df["Bulan"] = tanggal.dt.month.astype("Int64")
    df["Confidence"] = df["Confidence"].astype(str).str.strip().str.title()
    return df


def _data(prov_filter):
    df = _baca_hotspot()
    return df[df["Provinsi"].isin(prov_filter)]


def render_peta(prov_filter):
    st.markdown("### Peta Sebaran Hotspot")
    df = _data(prov_filter)

    c1, c2, c3 = st.columns(3)
    tahun = c1.selectbox("Tahun", ["Semua"] + sorted(df["Tahun"].dropna().unique().tolist()), key="peta_tahun")
    bulan = c2.selectbox("Bulan", ["Semua"] + list(range(1, 13)), key="peta_bulan",
                         format_func=lambda b: b if b == "Semua" else NAMA_BULAN[b - 1])
    kab = c3.selectbox("Kabupaten/Kota", ["Semua"] + sorted(df["Kab Kota"].unique()), key="peta_kab")
    conf = st.multiselect("Confidence", ["High", "Medium", "Low"],
                          default=["High", "Medium", "Low"], key="peta_conf")

    if tahun != "Semua":
        df = df[df["Tahun"] == tahun]
    if bulan != "Semua":
        df = df[df["Bulan"] == bulan]
    if kab != "Semua":
        df = df[df["Kab Kota"] == kab]
    df = df[df["Confidence"].isin(conf)].dropna(subset=["Latitude", "Longitude"])

    if df.empty:
        st.info("Tidak ada hotspot untuk pilihan ini.")
        return

    total = len(df)
    if total > 4000:
        df = df.sample(4000, random_state=42)
    st.caption(f"Menampilkan {len(df):,} dari {total:,} titik (maksimal 4.000 agar peta tetap ringan).")

    fig = px.scatter_map(
        df, lat="Latitude", lon="Longitude", color="Confidence", hover_name="Kab Kota",
        color_discrete_map={"High": "#d62828", "Medium": "#f77f00", "Low": "#2a9d8f"},
        zoom=5.2, center={"lat": -1.0, "lon": 112.5}, height=480,
    )
    fig.update_layout(map_style="carto-positron", margin={"r": 0, "t": 0, "l": 0, "b": 0})
    st.plotly_chart(fig, use_container_width=True)


def render_tren(prov_filter):
    st.markdown("### Tren Hotspot per Kabupaten/Kota")
    df = _data(prov_filter)

    tahun = st.selectbox("Tahun", ["Semua"] + sorted(df["Tahun"].dropna().unique().tolist()), key="tren_tahun")
    df_rank = df if tahun == "Semua" else df[df["Tahun"] == tahun]

    jumlah = st.slider("Jumlah kabupaten/kota yang ditampilkan", 5, 20, 10, key="tren_top")
    rank = (df_rank.groupby(["Kab Kota", "Provinsi"]).size().reset_index(name="Hotspot")
            .nlargest(jumlah, "Hotspot"))
    fig = px.bar(rank, x="Hotspot", y="Kab Kota", color="Provinsi", orientation="h", height=480)
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Tren Bulanan")
    kab = st.selectbox("Kabupaten/Kota", ["Semua"] + sorted(df["Kab Kota"].unique()), key="tren_kab")
    if kab != "Semua":
        df = df[df["Kab Kota"] == kab]
    tren = df.groupby(["Tahun", "Bulan"]).size().reset_index(name="Hotspot")
    tren["Tahun"] = tren["Tahun"].astype(str)
    fig = px.line(tren, x="Bulan", y="Hotspot", color="Tahun", markers=True)
    fig.update_xaxes(tickvals=list(range(1, 13)), ticktext=NAMA_BULAN)
    st.plotly_chart(fig, use_container_width=True)