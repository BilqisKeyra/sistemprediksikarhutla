import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.io as pio

# =========================================================
# 1. KONFIGURASI HALAMAN & TEMA
# =========================================================
st.set_page_config(
    page_title="Dashboard Karhutla — Kalbar & Kalteng",
    layout="wide",
    initial_sidebar_state="expanded"
)

pio.templates["karhutla_natural"] = pio.templates["plotly_white"]
pio.templates["karhutla_natural"].layout.paper_bgcolor = "#ffffff"
pio.templates["karhutla_natural"].layout.plot_bgcolor = "#ffffff"
pio.templates["karhutla_natural"].layout.font.color = "#1c1917"
pio.templates["karhutla_natural"].layout.font.family = "Inter, system-ui, sans-serif"
pio.templates["karhutla_natural"].layout.colorway = [
    "#c2410c", "#d97706", "#0f766e", "#2563eb", "#9a3412"
]
pio.templates.default = "karhutla_natural"

st.markdown("""
<style>
    /* Latar utama sage/mint lembut */
    .stApp {
        background: linear-gradient(180deg, #eaf2ef 0%, #f4f7f6 220px, #f8faf9 100%) !important;
        color: #1c1917 !important;
    }
    [data-testid="stHeader"] { background-color: transparent !important; height: 1.8rem; }
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem;
        max-width: 1320px;
    }

    /* Sidebar hijau tua lembut */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1f5f52 0%, #14453b 100%) !important;
        border-right: 2px solid #0a2e27 !important;
    }
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] .stCaption {
        color: #eef7f4 !important;
    }
    [data-testid="stSidebar"] .stMarkdown hr {
        border-color: rgba(255, 255, 255, 0.2) !important;
    }

    /* Perbesar font di sidebar filter */
    [data-testid="stSidebar"] h3 {
        font-size: 1.35rem !important;
        font-weight: 800 !important;
        margin-bottom: 0.2rem !important;
    }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] small,
    [data-testid="stSidebar"] .stCaption {
        font-size: 0.95rem !important;
        color: #d1e7e0 !important;
    }
    [data-testid="stSidebar"] label[data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] .stSelectbox label {
        font-size: 0.98rem !important;
        font-weight: 600 !important;
        color: #eef7f4 !important;
    }
    [data-testid="stSidebar"] div[data-baseweb="select"] span {
        font-size: 1rem !important;
        font-weight: 600 !important;
        color: #0f172a !important;
    }
    [data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #f8faf9 !important;
        border: 1px solid #a7d4c8 !important;
        color: #0f172a !important;
        min-height: 46px !important;
        padding-top: 4px !important;
        padding-bottom: 4px !important;
    }

    /* Header bersih & natural */
    .header-clean {
        padding: 0.2rem 0 0.85rem 0;
        border-bottom: 2px solid #0f766e;
        margin-bottom: 1rem;
    }
    .main-title {
        font-size: 1.75rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em;
        color: #0f172a !important;
        margin: 0 0 0.25rem 0 !important;
    }
    .sub-title {
        color: #475569 !important;
        font-size: 0.92rem;
        margin: 0;
    }

    /* Baris metrik ringkas */
    .stat-row {
        display: flex;
        gap: 0.9rem;
        margin-top: 0.6rem;
        margin-bottom: 1.1rem;
        flex-wrap: wrap;
    }
    .stat-item {
        flex: 1;
        min-width: 170px;
        background: #ffffff;
        border: 1px solid #d7e3df;
        border-left: 4px solid #0f766e;
        border-radius: 10px;
        padding: 0.75rem 1rem;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .stat-item.warm { border-left-color: #c2410c; }
    .stat-item.amber { border-left-color: #d97706; }
    .stat-item.blue { border-left-color: #2563eb; }

    .stat-label {
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #64748b;
        margin-bottom: 0.15rem;
    }
    .stat-value {
        font-size: 1.5rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.1;
    }
    .stat-unit {
        font-size: 0.8rem;
        font-weight: 400;
        color: #64748b;
        margin-left: 3px;
    }

    /* Selectbox / dropdown utama */
    div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
        color: #0f172a !important;
    }
    div[data-baseweb="select"] span { color: #0f172a !important; }

    /* Tab navigasi */
    .stTabs [data-baseweb="tab-list"] {
        gap: 18px;
        border-bottom: 1px solid #cbd5e1 !important;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: #475569 !important;
        font-weight: 600;
        font-size: 0.9rem;
        padding: 0.45rem 0.15rem;
    }
    .stTabs [aria-selected="true"] {
        background: transparent !important;
        color: #0f766e !important;
        border-bottom: 3px solid #0f766e !important;
    }

    /* Micro-card di atas peta — diperbesar */
    .micro-row {
        display: flex;
        gap: 1rem;
        margin-top: 0.8rem;
        margin-bottom: 0.9rem;
        flex-wrap: wrap;
    }
    .micro-card {
        background: #ffffff;
        border: 1px solid #d7e3df;
        border-left: 4px solid #0f766e;
        border-radius: 10px;
        padding: 0.85rem 1.25rem;
        min-width: 230px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .micro-label {
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #64748b;
        margin-bottom: 0.2rem;
    }
    .micro-value {
        font-size: 1.3rem;
        font-weight: 800;
        color: #0f172a;
        margin-top: 2px;
        line-height: 1.15;
    }

    /* Panel info kanan peta */
    .map-side-panel {
        background: #ffffff;
        border: 1px solid #d7e3df;
        border-radius: 10px;
        padding: 0.9rem 1rem;
        font-size: 0.84rem;
        color: #334155;
        height: 100%;
    }
    .map-side-title {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #0f766e;
        margin-bottom: 0.45rem;
        font-weight: 700;
    }
    .legend-line { display: flex; align-items: center; gap: 8px; margin-bottom: 0.45rem; font-size: 0.83rem; }
    .legend-dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }

    .insight-list {
        background: #ffffff;
        border: 1px solid #d7e3df;
        border-left: 4px solid #0f766e;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-top: 0.75rem;
    }
    .insight-list li { margin-bottom: 0.55rem; color: #334155; font-size: 0.9rem; line-height: 1.5; }
    .insight-list b { color: #0f172a; }
    hr { border-color: #cbd5e1 !important; }
</style>
""", unsafe_allow_html=True)

# =========================================================
# 2. BACA DATA & FALLBACK KOMPONEN
# =========================================================
def baca_data(path_tanpa_ext, sheet_name=0):
    if os.path.exists(path_tanpa_ext + ".xlsx"):
        return pd.read_excel(path_tanpa_ext + ".xlsx", sheet_name=sheet_name)
    if os.path.exists(path_tanpa_ext + ".csv"):
        return pd.read_csv(path_tanpa_ext + ".csv")
    return pd.DataFrame()

try:
    from src.components.peta_tren import render_tren
except Exception:
    render_tren = None

# Paksa peta pakai versi baru dari app.py
render_peta = None

try:
    from src.components.meteo_gambut_prediksi import (
        render_meteorologi, render_gambut_tutupan, render_prediksi
    )
except Exception:
    render_meteorologi = None
    render_gambut_tutupan = None
    render_prediksi = None

@st.cache_data
def load_semua_data():
    df_hotspot = baca_data("data/hotspot_all_clean", sheet_name="Detail")
    if not df_hotspot.empty:
        df_hotspot["Provinsi"] = df_hotspot["Provinsi"].astype(str).str.strip().str.upper()
        df_hotspot["Kab Kota"] = df_hotspot["Kab Kota"].astype(str).str.strip().str.upper()
        if "Tanggal" in df_hotspot.columns:
            df_hotspot["Tanggal"] = pd.to_datetime(df_hotspot["Tanggal"], dayfirst=True, errors="coerce")
            df_hotspot["Tahun"] = df_hotspot["Tanggal"].dt.year
            df_hotspot["Bulan"] = df_hotspot["Tanggal"].dt.month

    df_gambut = baca_data("data/kerusakan_gambut_kalbar_kalteng")
    if not df_gambut.empty and "provinsi" in df_gambut.columns:
        df_gambut["Provinsi"] = df_gambut["provinsi"].astype(str).str.strip().str.upper()

    df_tutupan = baca_data("data/penutupan_lahan_kalimantan_tengah_barat_2023_bersih (1)")
    if df_tutupan.empty:
        df_tutupan = baca_data("data/penutupan_lahan_kalimantan_tengah_barat_2023_bersih")
    if not df_tutupan.empty and "provinsi" in df_tutupan.columns:
        df_tutupan["Provinsi"] = df_tutupan["provinsi"].astype(str).str.strip().str.upper()

    df_meteo = pd.DataFrame()
    if os.path.exists("data/meteorologi_final_FIX.xlsx"):
        try:
            df_meteo = pd.read_excel("data/meteorologi_final_FIX.xlsx", sheet_name="BPS_Suhu_MultiKab")
            df_meteo["Provinsi"] = df_meteo["Provinsi"].astype(str).str.strip().str.upper()
        except Exception:
            df_meteo = pd.DataFrame()

    # Prediksi risiko dari Geby
    df_pred = baca_data("data/prediksi_risiko")
    if not df_pred.empty:
        df_pred = df_pred.rename(columns={
            "Kab/Kota": "Kab Kota",
            "skor_resiko": "Risiko",
            "skor_risiko": "Risiko",
            "kelas_risiko": "Risiko"
        })
        if "Provinsi" in df_pred.columns:
            df_pred["Provinsi"] = df_pred["Provinsi"].astype(str).str.strip().str.upper()
        if "Kab Kota" in df_pred.columns:
            df_pred["Kab Kota"] = df_pred["Kab Kota"].astype(str).str.strip().str.upper()
        if "Tahun" in df_pred.columns:
            df_pred["Tahun"] = pd.to_numeric(df_pred["Tahun"], errors="coerce").astype("Int64")
        if "Bulan" in df_pred.columns:
            df_pred["Bulan"] = pd.to_numeric(df_pred["Bulan"], errors="coerce").astype("Int64")
        if "Risiko" in df_pred.columns:
            df_pred["Risiko"] = df_pred["Risiko"].astype(str).str.strip().str.title()

    return df_hotspot, df_gambut, df_tutupan, df_meteo, df_pred

df_hotspot, df_gambut, df_tutupan, df_meteo, df_pred = load_semua_data()

# =========================================================
# 3. SIDEBAR: SEMUA FILTER (DROPDOWN)
# =========================================================
with st.sidebar:
    st.markdown("### Filter Dashboard")
    st.caption("Saring data berdasarkan wilayah dan waktu")

    pilih_prov = st.selectbox(
        "Provinsi",
        ["Semua Provinsi", "Kalimantan Barat", "Kalimantan Tengah"],
        index=0,
        key="sb_prov"
    )

    prov_filter = ["KALIMANTAN BARAT", "KALIMANTAN TENGAH"] if pilih_prov == "Semua Provinsi" else [pilih_prov.upper()]
    df_hot_f = df_hotspot[df_hotspot["Provinsi"].isin(prov_filter)].copy() if not df_hotspot.empty else pd.DataFrame()

    # Tahun
    if not df_hot_f.empty and "Tahun" in df_hot_f.columns:
        tahun_opts = sorted(df_hot_f["Tahun"].dropna().unique().tolist())
        pilih_tahun = st.selectbox("Tahun", ["Semua Tahun"] + tahun_opts, index=0, key="sb_tahun")
    else:
        pilih_tahun = "Semua Tahun"

    # Bulan
    if not df_hot_f.empty and "Bulan" in df_hot_f.columns:
        bulan_opts = sorted(df_hot_f["Bulan"].dropna().unique().tolist())
        nama_bulan = {
            1: "Januari", 2: "Februari", 3: "Maret", 4: "April", 5: "Mei", 6: "Juni",
            7: "Juli", 8: "Agustus", 9: "September", 10: "Oktober", 11: "November", 12: "Desember"
        }
        opsi_bulan = ["Semua Bulan"] + [f"{nama_bulan[b]} ({b})" for b in bulan_opts]
        pilih_bulan_str = st.selectbox("Bulan", opsi_bulan, index=0, key="sb_bulan")
        pilih_bulan = None if pilih_bulan_str == "Semua Bulan" else int(pilih_bulan_str.split("(")[1].rstrip(")"))
    else:
        pilih_bulan = None

    # Kabupaten/Kota
    if not df_hot_f.empty and "Kab Kota" in df_hot_f.columns:
        kab_opts = sorted(df_hot_f["Kab Kota"].dropna().unique().tolist())
        pilih_kab = st.selectbox("Kabupaten/Kota", ["Semua"] + kab_opts, index=0, key="sb_kab")
    else:
        pilih_kab = "Semua"

    # Confidence
    if not df_hot_f.empty and "Confidence" in df_hot_f.columns:
        conf_raw = df_hot_f["Confidence"].dropna().unique().tolist()
        urutan = {"High": 1, "Medium": 2, "Low": 3}
        conf_opts = sorted(conf_raw, key=lambda x: urutan.get(str(x).title(), 99))
        pilih_conf = st.selectbox("Confidence", ["Semua"] + conf_opts, index=0, key="sb_conf")
    else:
        pilih_conf = "Semua"

    st.markdown("---")
    st.caption("Dashboard Karhutla · Kalbar & Kalteng")

# Terapkan filter sidebar ke hotspot
df_hot_filtered = df_hot_f.copy()
if pilih_tahun != "Semua Tahun" and "Tahun" in df_hot_filtered.columns:
    df_hot_filtered = df_hot_filtered[df_hot_filtered["Tahun"] == pilih_tahun]
if pilih_bulan is not None and "Bulan" in df_hot_filtered.columns:
    df_hot_filtered = df_hot_filtered[df_hot_filtered["Bulan"] == pilih_bulan]
if pilih_kab != "Semua" and "Kab Kota" in df_hot_filtered.columns:
    df_hot_filtered = df_hot_filtered[df_hot_filtered["Kab Kota"] == pilih_kab]
if pilih_conf != "Semua" and "Confidence" in df_hot_filtered.columns:
    df_hot_filtered = df_hot_filtered[df_hot_filtered["Confidence"] == pilih_conf]

# =========================================================
# 4. HEADER BERSIH
# =========================================================
st.markdown("""
<div class="header-clean">
    <div class="main-title">Sistem Prediksi Kebakaran Hutan dan Lahan </div>
    <div class="sub-title">Kalimantan Barat & Kalimantan Tengah · Sistem Prediksi Risiko Kebakaran Hutan dan Lahan</div>
</div>
""", unsafe_allow_html=True)

# =========================================================
# 5. BARIS METRIK RINGKAS
# =========================================================
total_hotspot = len(df_hot_filtered) if not df_hot_filtered.empty else 0
kab_terdampak = df_hot_filtered["Kab Kota"].nunique() if not df_hot_filtered.empty and "Kab Kota" in df_hot_filtered.columns else 0

if not df_gambut.empty and "persen_terdegradasi" in df_gambut.columns:
    df_gf = df_gambut[df_gambut["Provinsi"].isin(prov_filter)]
    persen_deg = df_gf["persen_terdegradasi"].mean() if not df_gf.empty else 0
else:
    persen_deg = 0

st.markdown(f"""
<div class="stat-row">
    <div class="stat-item warm">
        <div class="stat-label">Total Hotspot</div>
        <div class="stat-value">{total_hotspot:,.0f}<span class="stat-unit">titik</span></div>
    </div>
    <div class="stat-item blue">
        <div class="stat-label">Kabupaten Terdampak</div>
        <div class="stat-value">{kab_terdampak}<span class="stat-unit">wilayah</span></div>
    </div>
    <div class="stat-item amber">
        <div class="stat-label">Gambut Terdegradasi</div>
        <div class="stat-value">{persen_deg:.1f}<span class="stat-unit">%</span></div>
    </div>
    <div class="stat-item">
        <div class="stat-label">Periode Data</div>
        <div class="stat-value" style="font-size:1.15rem;">2023–2025</div>
    </div>
</div>
""", unsafe_allow_html=True)

# =========================================================
# 6. TAB NAVIGASI
# =========================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Peta Sebaran Hotspot",
    "Tren per Kabupaten",
    "Meteorologi",
    "Gambut & Tutupan Lahan",
    "Prediksi Risiko"
])

# ---- TAB 1: PETA + RINGKASAN TAB ----
with tab1:
    if not df_hot_filtered.empty and {"Latitude", "Longitude"}.issubset(df_hot_filtered.columns):
        total_titik = len(df_hot_filtered)
        df_p = df_hot_filtered.copy()
        if len(df_p) > 4000:
            df_p = df_p.sample(4000, random_state=42)

        top_kab_map = df_p["Kab Kota"].value_counts().index[0] if not df_p.empty and "Kab Kota" in df_p.columns else "-"
        top_kab_map_n = int(df_p["Kab Kota"].value_counts().iloc[0]) if not df_p.empty and "Kab Kota" in df_p.columns else 0

        st.markdown(f"""
        <div class="micro-row">
            <div class="micro-card">
                <div class="micro-label">Titik Ditampilkan</div>
                <div class="micro-value">{len(df_p):,} / {total_titik:,}</div>
            </div>
            <div class="micro-card">
                <div class="micro-label">Kabupaten Terbanyak (Filter)</div>
                <div class="micro-value">{top_kab_map} ({top_kab_map_n:,})</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        color_map = {"High": "#dc2626", "Medium": "#d97706", "Low": "#0f766e"}
        fig = px.scatter_map(
            df_p, lat="Latitude", lon="Longitude",
            color="Confidence" if "Confidence" in df_p.columns else None,
            color_discrete_map=color_map,
            hover_name="Kab Kota" if "Kab Kota" in df_p.columns else None,
            zoom=6.2, center={"lat": -1.2, "lon": 113.5}, height=560
        )
        fig.update_traces(marker=dict(size=6, opacity=0.8))
        fig.update_layout(
            map_style="white-bg",
            map_layers=[{
                "below": "traces",
                "sourcetype": "raster",
                "source": ["https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"]
            }],
            margin={"r": 0, "t": 0, "l": 0, "b": 0},
            showlegend=False
        )

        col_map, col_info = st.columns([3.2, 1])
        with col_map:
            st.plotly_chart(fig, use_container_width=True)
        with col_info:
            n_high = int((df_p["Confidence"].astype(str).str.title() == "High").sum()) if "Confidence" in df_p.columns else 0
            n_med = int((df_p["Confidence"].astype(str).str.title() == "Medium").sum()) if "Confidence" in df_p.columns else 0
            n_low = int((df_p["Confidence"].astype(str).str.title() == "Low").sum()) if "Confidence" in df_p.columns else 0
            st.markdown(f"""
            <div class="map-side-panel">
                <div class="map-side-title">Confidence Level</div>
                <div class="legend-line"><span class="legend-dot" style="background:#dc2626;"></span> High ({n_high:,})</div>
                <div class="legend-line"><span class="legend-dot" style="background:#d97706;"></span> Medium ({n_med:,})</div>
                <div class="legend-line"><span class="legend-dot" style="background:#0f766e;"></span> Low ({n_low:,})</div>
                <hr style="margin:0.7rem 0;">
                <div class="map-side-title">Keterangan</div>
                <div style="font-size:0.8rem; line-height:1.45; color:#475569;">
                    Peta difokuskan ke Kalimantan Barat dan Kalimantan Tengah dengan citra satelit.
                    Menampilkan sampel maks. 4.000 titik agar tetap responsif.
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Ringkasan khusus Tab 1
        st.markdown(f"""
        <ul class="insight-list">
            <li><b>Ringkasan Peta:</b> Menampilkan <b>{len(df_p):,}</b> dari <b>{total_titik:,}</b> titik panas.
            Kabupaten terbanyak pada filter ini: <b>{top_kab_map}</b> ({top_kab_map_n:,} titik).</li>
            <li>Komposisi confidence pada sampel peta: <b>High</b> {n_high:,} · <b>Medium</b> {n_med:,} · <b>Low</b> {n_low:,}.</li>
        </ul>
        """, unsafe_allow_html=True)
    else:
        st.info("Tidak ada titik panas untuk kombinasi filter saat ini.")

# ---- TAB 2: TREN + RINGKASAN TAB ----
with tab2:
    if render_tren is not None:
        render_tren(prov_filter)
    elif not df_hot_f.empty:
        total_kab = (
            df_hot_f.groupby(["Provinsi", "Kab Kota"]).size()
            .reset_index(name="Jumlah_Hotspot")
            .sort_values("Jumlah_Hotspot", ascending=False)
        )
        fig = px.bar(
            total_kab.head(15), x="Jumlah_Hotspot", y="Kab Kota",
            color="Provinsi", orientation="h",
            color_discrete_sequence=["#c2410c", "#d97706"],
            title="15 Kabupaten/Kota dengan Titik Panas Terbanyak"
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    # Ringkasan khusus Tab 2
    if not df_hot_filtered.empty:
        top3 = df_hot_filtered["Kab Kota"].value_counts().head(3) if "Kab Kota" in df_hot_filtered.columns else pd.Series()
        top3_txt = ", ".join([f"{k} ({v:,})" for k, v in top3.items()]) if not top3.empty else "-"
        puncak_bln = "-"
        if "Bulan" in df_hot_filtered.columns:
            b_counts = df_hot_filtered["Bulan"].value_counts()
            if not b_counts.empty:
                nama_b = {
                    1: "Januari", 2: "Februari", 3: "Maret", 4: "April", 5: "Mei", 6: "Juni",
                    7: "Juli", 8: "Agustus", 9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                }
                puncak_bln = nama_b.get(int(b_counts.index[0]), str(b_counts.index[0]))
        st.markdown(f"""
        <ul class="insight-list">
            <li><b>Ringkasan Tren:</b> Tiga kabupaten/kota dengan titik panas terbanyak pada filter aktif: <b>{top3_txt}</b>.</li>
            <li>Puncak kemunculan titik panas terjadi pada bulan <b>{puncak_bln}</b>, sejalan dengan periode musim kemarau.</li>
        </ul>
        """, unsafe_allow_html=True)

# ---- TAB 3: METEOROLOGI + RINGKASAN TAB ----
with tab3:
    if render_meteorologi is not None:
        render_meteorologi(prov_filter)
    elif not df_meteo.empty:
        df_mf = df_meteo[df_meteo["Provinsi"].isin(prov_filter)]
        if "Suhu_BPS" in df_mf.columns and not df_mf.empty:
            agg = df_mf.dropna(subset=["Suhu_BPS"]).groupby(["Tahun", "Bulan", "Kab Kota"])["Suhu_BPS"].mean().reset_index()
            fig = px.line(agg, x="Bulan", y="Suhu_BPS", color="Kab Kota", markers=True,
                          title="Suhu Rata-Rata Bulanan per Kabupaten (°C)")
            st.plotly_chart(fig, use_container_width=True)

    # Ringkasan khusus Tab 3
    if not df_meteo.empty and "Suhu_BPS" in df_meteo.columns:
        df_mf_all = df_meteo[df_meteo["Provinsi"].isin(prov_filter)].dropna(subset=["Suhu_BPS"])
        if not df_mf_all.empty:
            st.markdown(f"""
            <ul class="insight-list">
                <li><b>Ringkasan Meteorologi:</b> Rata-rata suhu historis BPS wilayah terpilih <b>{df_mf_all['Suhu_BPS'].mean():.1f}°C</b> (tertinggi {df_mf_all['Suhu_BPS'].max():.1f}°C).</li>
                <li>Data BMKG lengkap (curah hujan, angin, kelembapan) tersedia untuk 2 stasiun utama: Kubu Raya dan Kota Palangka Raya.</li>
            </ul>
            """, unsafe_allow_html=True)

# ---- TAB 4: GAMBUT & TUTUPAN LAHAN + RINGKASAN TAB ----
with tab4:
    if render_gambut_tutupan is not None:
        render_gambut_tutupan(prov_filter)
    else:
        c1, c2 = st.columns(2)
        with c1:
            if not df_gambut.empty:
                df_g = df_gambut[df_gambut["Provinsi"].isin(prov_filter)]
                g_cols = ["tidak_rusak_ha", "rusak_ringan_ha", "rusak_sedang_ha", "rusak_berat_ha", "rusak_sangat_berat_ha"]
                if all(c in df_g.columns for c in g_cols) and not df_g.empty:
                    fig = px.bar(df_g, x="Provinsi", y=g_cols, barmode="stack",
                                 color_discrete_sequence=px.colors.sequential.YlOrRd,
                                 title="Status Kerusakan Gambut (ha)")
                    st.plotly_chart(fig, use_container_width=True)
        with c2:
            if not df_tutupan.empty and "Provinsi" in df_tutupan.columns:
                df_t = df_tutupan[df_tutupan["Provinsi"].isin(prov_filter)]
                t_cols = ["kawasan_hutan_ribu_ha", "luar_kawasan_hutan_apl_ribu_ha"]
                if all(c in df_t.columns for c in t_cols) and not df_t.empty:
                    fig2 = px.bar(df_t, x="Provinsi", y=t_cols, barmode="group",
                                  color_discrete_sequence=["#0f766e", "#d97706"],
                                  title="Kawasan Hutan vs APL (Ribu Ha)")
                    st.plotly_chart(fig2, use_container_width=True)

    # Ringkasan khusus Tab 4
    if not df_gambut.empty and "persen_terdegradasi" in df_gambut.columns:
        df_gf = df_gambut[df_gambut["Provinsi"].isin(prov_filter)]
        if not df_gf.empty:
            st.markdown(f"""
            <ul class="insight-list">
                <li><b>Ringkasan Gambut:</b> Rata-rata degradasi gambut wilayah terpilih <b>{df_gf['persen_terdegradasi'].mean():.1f}%</b>.</li>
                <li>Tutupan lahan 2023 menunjukkan Kalimantan Barat didominasi APL, sedangkan Kalimantan Tengah relatif seimbang antara kawasan hutan dan APL.</li>
            </ul>
            """, unsafe_allow_html=True)

# ---- TAB 5: PREDIKSI RISIKO + RINGKASAN TAB ----
with tab5:
    if render_prediksi is not None:
        render_prediksi(prov_filter)
    elif not df_pred.empty:
        df_p_pred = df_pred[df_pred["Provinsi"].isin(prov_filter)].copy()

        if pilih_tahun != "Semua Tahun" and "Tahun" in df_p_pred.columns:
            df_p_pred = df_p_pred[df_p_pred["Tahun"] == pilih_tahun]
        if pilih_bulan is not None and "Bulan" in df_p_pred.columns:
            df_p_pred = df_p_pred[df_p_pred["Bulan"] == pilih_bulan]

        n_tinggi = int((df_p_pred["Risiko"] == "Tinggi").sum())
        n_sedang = int((df_p_pred["Risiko"] == "Sedang").sum())
        n_rendah = int((df_p_pred["Risiko"] == "Rendah").sum())

        st.markdown(f"""
        <div class="stat-row">
            <div class="stat-item warm">
                <div class="stat-label">Risiko Tinggi</div>
                <div class="stat-value">{n_tinggi:,}<span class="stat-unit">wilayah/bulan</span></div>
            </div>
            <div class="stat-item amber">
                <div class="stat-label">Risiko Sedang</div>
                <div class="stat-value">{n_sedang:,}<span class="stat-unit">wilayah/bulan</span></div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Risiko Rendah</div>
                <div class="stat-value">{n_rendah:,}<span class="stat-unit">wilayah/bulan</span></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        def warna_risiko(val):
            v = str(val).title()
            if v == "Tinggi":
                return "background-color: #fee2e2; color: #991b1b; font-weight: 700;"
            if v == "Sedang":
                return "background-color: #fef3c7; color: #92400e; font-weight: 600;"
            if v == "Rendah":
                return "background-color: #dcfce7; color: #166534;"
            return ""

        st.markdown("#### Rincian Prediksi Risiko per Kabupaten/Kota")
        cols_show = [c for c in ["Provinsi", "Kab Kota", "Tahun", "Bulan", "Risiko"] if c in df_p_pred.columns]
        styled = df_p_pred[cols_show].style.map(warna_risiko, subset=["Risiko"]) if "Risiko" in cols_show else df_p_pred[cols_show]
        st.dataframe(styled, use_container_width=True, height=420)

        if "Tahun" in df_pred.columns and "Bulan" in df_pred.columns and "Risiko" in df_pred.columns:
            df_tren_pred = df_pred[df_pred["Provinsi"].isin(prov_filter)]
            df_tinggi = df_tren_pred[df_tren_pred["Risiko"] == "Tinggi"]
            if not df_tinggi.empty:
                agg = df_tinggi.groupby(["Tahun", "Bulan"]).size().reset_index(name="Jumlah_Risiko_Tinggi")
                fig_pred = px.line(
                    agg, x="Bulan", y="Jumlah_Risiko_Tinggi", color="Tahun",
                    markers=True, title="Jumlah Kabupaten/Kota Berisiko Tinggi per Bulan"
                )
                st.plotly_chart(fig_pred, use_container_width=True)
    else:
        st.info("File `data/prediksi_risiko.csv` belum tersedia.")

    # Ringkasan khusus Tab 5
    if not df_pred.empty and "Risiko" in df_pred.columns:
        df_p_pred2 = df_pred[df_pred["Provinsi"].isin(prov_filter)]
        if pilih_tahun != "Semua Tahun" and "Tahun" in df_p_pred2.columns:
            df_p_pred2 = df_p_pred2[df_p_pred2["Tahun"] == pilih_tahun]
        if pilih_bulan is not None and "Bulan" in df_p_pred2.columns:
            df_p_pred2 = df_p_pred2[df_p_pred2["Bulan"] == pilih_bulan]

        if not df_p_pred2.empty:
            n_t2 = int((df_p_pred2["Risiko"] == "Tinggi").sum())
            n_s2 = int((df_p_pred2["Risiko"] == "Sedang").sum())
            n_r2 = int((df_p_pred2["Risiko"] == "Rendah").sum())
            st.markdown(f"""
            <ul class="insight-list">
                <li><b>Ringkasan Prediksi:</b> Pada filter aktif, terdapat <b>{n_t2}</b> wilayah berisiko Tinggi, <b>{n_s2}</b> Sedang, dan <b>{n_r2}</b> Rendah.</li>
                <li>Pola risiko tinggi meningkat pada pertengahan tahun (Juli–Oktober), sejalan dengan musim kemarau.</li>
            </ul>
            """, unsafe_allow_html=True)