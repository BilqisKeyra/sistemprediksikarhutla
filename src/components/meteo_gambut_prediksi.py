import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Akar proyek: .../sistemprediksikarhutla-main/
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"

METEO = DATA_DIR / "meteorologi_final_FIX.xlsx"
GAMBUT = DATA_DIR / "kerusakan_gambut_kalbar_kalteng.csv"
TUTUPAN = DATA_DIR / "penutupan_lahan_kalimantan_tengah_barat_2023_bersih (1).csv"
RISIKO = DATA_DIR / "prediksi_risiko.csv"
HOTSPOT_PRED = DATA_DIR / "prediksi_hotspot.csv"


def _cari_kolom(df: pd.DataFrame, kolom: str) -> str | None:
    """Cari nama kolom secara case-insensitive dan toleran terhadap alias umum."""
    col_map = {str(c).strip().lower(): c for c in df.columns}
    aliases = [kolom, "Provinsi", "provinsi", "nama_provinsi", "propinsi", "province"]
    for alias in aliases:
        key = str(alias).strip().lower()
        if key in col_map:
            return col_map[key]
    return None


def _saring(df: pd.DataFrame, kolom: str, prov_filter) -> pd.DataFrame:
    """Ambil baris sesuai provinsi yang dipilih di app.py secara defensif."""
    if df.empty:
        return df.copy()

    target_col = _cari_kolom(df, kolom)
    if target_col is None:
        st.warning(
            f"Kolom '{kolom}' tidak ditemukan pada data. Kolom tersedia: {list(df.columns)}"
        )
        return df.iloc[0:0].copy()

    if not prov_filter:
        return df.copy()

    allowed = {str(p).strip().upper() for p in prov_filter if str(p).strip()}
    if not allowed:
        return df.copy()

    mask = df[target_col].astype(str).str.strip().str.upper().isin(allowed)
    return df[mask].copy()


def _ada(path: Path) -> bool:
    if path.exists():
        return True
    st.info(f"File {path} belum tersedia.")
    return False


def render_meteorologi(prov_filter):
    st.markdown("### Kondisi Meteorologi")
    if not _ada(METEO):
        return

    bmkg_raw = pd.read_excel(METEO, sheet_name="BMKG_Lengkap_2Stasiun")
    bmkg = _saring(bmkg_raw, "Provinsi", prov_filter)
    if bmkg.empty:
        st.info("Tidak ada data BMKG untuk provinsi yang dipilih.")
        return

    bmkg = bmkg.copy()
    bmkg["Tanggal"] = pd.to_datetime(
        dict(
            year=pd.to_numeric(bmkg["Tahun"], errors="coerce"),
            month=pd.to_numeric(bmkg["Bulan"], errors="coerce"),
            day=1,
        ),
        errors="coerce",
    )
    bmkg = bmkg.dropna(subset=["Tanggal"]).sort_values("Tanggal")
    st.caption(
        "Data BMKG lengkap hanya dari 2 stasiun: Supadio (Kubu Raya) dan Tjilik Riwut (Palangka Raya)."
    )

    pilihan = {
        "Curah Hujan (mm)": "Curah_Hujan",
        "Suhu Rata-rata (°C)": "Suhu_BMKG",
        "Kelembaban (%)": "Kelembaban",
        "Kecepatan Angin Rata-rata": "Angin_Avg",
        "Kecepatan Angin Maksimum": "Angin_Max",
    }
    label = st.selectbox("Variabel cuaca", list(pilihan), key="meteo_var")
    col_y = pilihan[label]
    if col_y not in bmkg.columns:
        st.warning(f"Kolom '{col_y}' tidak ada di sheet BMKG.")
    else:
        color_col = "Kab Kota" if "Kab Kota" in bmkg.columns else ("Kab/Kota" if "Kab/Kota" in bmkg.columns else None)
        fig = px.line(
            bmkg,
            x="Tanggal",
            y=col_y,
            color=color_col,
            markers=True,
            labels={col_y: label},
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Suhu BPS per Kabupaten/Kota (2022–2023, parsial)")
    bps_raw = pd.read_excel(METEO, sheet_name="BPS_Suhu_MultiKab")
    bps = _saring(bps_raw, "Provinsi", prov_filter)
    if bps.empty:
        st.info("Tidak ada data untuk provinsi ini.")
        return

    tahun_list = sorted(pd.to_numeric(bps["Tahun"], errors="coerce").dropna().unique())
    tahun = st.selectbox("Tahun", tahun_list, key="meteo_tahun")
    kab_col = "Kab Kota" if "Kab Kota" in bps.columns else ("Kab/Kota" if "Kab/Kota" in bps.columns else None)
    if kab_col is None:
        st.warning("Kolom kabupaten/kota tidak ditemukan pada data BPS.")
        return

    pivot = bps[bps["Tahun"] == tahun].pivot_table(
        index=kab_col, columns="Bulan", values="Suhu_BPS", aggfunc="mean"
    )
    fig = px.imshow(
        pivot,
        aspect="auto",
        color_continuous_scale="OrRd",
        labels=dict(x="Bulan", y="", color="Suhu (°C)"),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Kotak kosong berarti data tidak tersedia.")


def render_gambut_tutupan(prov_filter):
    st.markdown("### Status Kerusakan Gambut")
    if _ada(GAMBUT):
        df = _saring(pd.read_csv(GAMBUT), "provinsi", prov_filter)
        prov_col = _cari_kolom(df, "provinsi")
        if df.empty or prov_col is None:
            st.info("Data kerusakan gambut kosong untuk filter ini.")
        else:
            cols = st.columns(max(len(df), 1))
            for kol, (_, row) in zip(cols, df.iterrows()):
                pct = pd.to_numeric(row.get("persen_terdegradasi"), errors="coerce")
                teks = f"{pct:.2f}%" if pd.notna(pct) else "N/A"
                kol.metric(f"{row[prov_col]} terdegradasi", teks)

            status = {
                "tidak_rusak_ha": "Tidak Rusak",
                "rusak_ringan_ha": "Rusak Ringan",
                "rusak_sedang_ha": "Rusak Sedang",
                "rusak_berat_ha": "Rusak Berat",
                "rusak_sangat_berat_ha": "Rusak Sangat Berat",
            }
            avail_status = [k for k in status if k in df.columns]
            if avail_status:
                panjang = df.melt(
                    id_vars=prov_col,
                    value_vars=avail_status,
                    var_name="Status",
                    value_name="Luas (ha)",
                )
                panjang["Status"] = panjang["Status"].map(status)
                fig = px.bar(
                    panjang,
                    x=prov_col,
                    y="Luas (ha)",
                    color="Status",
                    color_discrete_sequence=[
                        "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51", "#9d0208"
                    ],
                )
                st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Tutupan Lahan 2023")
    if _ada(TUTUPAN):
        df = _saring(pd.read_csv(TUTUPAN), "provinsi", prov_filter)
        prov_col = _cari_kolom(df, "provinsi")
        if df.empty or prov_col is None:
            st.info("Data tutupan lahan kosong untuk filter ini.")
        else:
            kategori = {
                "kawasan_hutan_ribu_ha": "Kawasan Hutan",
                "luar_kawasan_hutan_apl_ribu_ha": "APL",
            }
            avail_kat = [k for k in kategori if k in df.columns]
            if avail_kat:
                panjang = df.melt(
                    id_vars=prov_col,
                    value_vars=avail_kat,
                    var_name="Kategori",
                    value_name="Luas (ribu ha)",
                )
                panjang["Kategori"] = panjang["Kategori"].map(kategori)
                fig = px.bar(
                    panjang,
                    x=prov_col,
                    y="Luas (ribu ha)",
                    color="Kategori",
                    barmode="group",
                    color_discrete_sequence=["#2a9d8f", "#e9a23b"],
                )
                st.plotly_chart(fig, use_container_width=True)


def render_prediksi(prov_filter):
    st.markdown("### Prediksi Risiko Karhutla")
    if not _ada(RISIKO):
        return

    risiko_raw = pd.read_csv(RISIKO)
    semua = _saring(risiko_raw, "provinsi", prov_filter)
    if semua.empty:
        st.info("Data prediksi risiko kosong untuk provinsi yang dipilih.")
        return

    col_map = {str(c).strip().lower(): c for c in semua.columns}
    prov_col = col_map.get("provinsi")
    kab_col = col_map.get("kabupaten") or col_map.get("kab/kota") or col_map.get("kab kota")
    tahun_col = col_map.get("tahun")
    bulan_col = col_map.get("bulan")
    risiko_col = col_map.get("risiko") or col_map.get("skor_resiko")

    if not all([prov_col, kab_col, tahun_col, bulan_col, risiko_col]):
        st.warning(f"Skema {RISIKO.name} tidak sesuai. Kolom tersedia: {list(semua.columns)}")
        return

    semua = semua.copy()
    semua["Tahun"] = pd.to_numeric(semua[tahun_col], errors="coerce")
    semua["Bulan"] = pd.to_numeric(semua[bulan_col], errors="coerce")
    semua = semua.dropna(subset=["Tahun", "Bulan"])
    semua["Tahun"] = semua["Tahun"].astype(int)
    semua["Bulan"] = semua["Bulan"].astype(int)
    semua["Risiko"] = semua[risiko_col].astype(str).str.strip().str.title()

    c1, c2 = st.columns(2)
    tahun = c1.selectbox("Tahun", sorted(semua["Tahun"].unique(), reverse=True), key="risiko_tahun")
    df_tahun = semua[semua["Tahun"] == tahun]
    bulan = c2.selectbox("Bulan", sorted(df_tahun["Bulan"].unique()), key="risiko_bulan")
    df = df_tahun[df_tahun["Bulan"] == bulan]

    for kol, level in zip(st.columns(3), ["Tinggi", "Sedang", "Rendah"]):
        kol.metric(f"Risiko {level}", int((df["Risiko"] == level).sum()))

    warna = {"Tinggi": "#f8b4b4", "Sedang": "#fde2a7", "Rendah": "#c7ead9"}
    kol_tampil = [prov_col, kab_col, "Risiko"]
    rename_map = {prov_col: "Provinsi", kab_col: "Kab/Kota"}
    for extra in ("aktual_hotspot", "prediksi_hotspot"):
        if extra in col_map:
            kol_tampil.append(col_map[extra])

    tabel = df[kol_tampil].rename(columns=rename_map)
    st.dataframe(
        tabel.style.map(
            lambda v: f"background-color: {warna.get(v, '#f3f4f6')}", subset=["Risiko"]
        ),
        width="stretch",
        hide_index=True,
    )

    st.markdown("#### Jumlah Kabupaten/Kota Berisiko Tinggi per Bulan")
    tren_df = semua.assign(is_tinggi=semua["Risiko"] == "Tinggi")
    tren = tren_df.groupby(["Tahun", "Bulan"], as_index=False)["is_tinggi"].sum()
    tren["Tahun"] = tren["Tahun"].astype(str)
    fig = px.line(
        tren,
        x="Bulan",
        y="is_tinggi",
        color="Tahun",
        markers=True,
        labels={"is_tinggi": "Jumlah kabupaten/kota"},
    )
    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig, width="stretch")

    if HOTSPOT_PRED.exists():
        with st.expander("Aktual vs prediksi jumlah hotspot (2025)"):
            pred = _saring(pd.read_csv(HOTSPOT_PRED), "provinsi", prov_filter)
            if not pred.empty and {"bulan", "aktual_hotspot", "prediksi_hotspot"}.issubset(pred.columns):
                bulanan = pred.groupby("bulan", as_index=False)[
                    ["aktual_hotspot", "prediksi_hotspot"]
                ].sum()
                st.plotly_chart(
                    px.line(
                        bulanan,
                        x="bulan",
                        y=["aktual_hotspot", "prediksi_hotspot"],
                        markers=True,
                    ),
                    width="stretch",
                )