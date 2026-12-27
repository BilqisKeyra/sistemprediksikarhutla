import os
import numpy as np
import pandas as pd
from sklearn.metrics import classification_report
from xgboost import XGBRegressor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DIRS = [
    os.path.join(BASE_DIR, "raw"),
    DATA_DIR,
    BASE_DIR,
]
os.makedirs(DATA_DIR, exist_ok=True)


def cari_file(candidates):
    for base in RAW_DIRS:
        for name in candidates:
            path = os.path.join(base, name)
            if os.path.exists(path):
                return path
    return None


def norm_str(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.upper()


def label_risiko(val: float, q50: float, q80: float) -> str:
    if val < q50:
        return "Rendah"
    if val <= q80:
        return "Sedang"
    return "Tinggi"


# 1. HOTSPOT
hotspot_path = cari_file(["hotspot_all_clean.xlsx", "hotspot_master.xlsx"])
if hotspot_path is None:
    raise FileNotFoundError("File hotspot_all_clean.xlsx atau hotspot_master.xlsx tidak ditemukan.")

xls = pd.ExcelFile(hotspot_path)
sheet_hs = "Detail" if "Detail" in xls.sheet_names else xls.sheet_names[0]
df_hs = pd.read_excel(hotspot_path, sheet_name=sheet_hs)

kab_col = "Kab/Kota" if "Kab/Kota" in df_hs.columns else "Kab Kota"
df_hs["Provinsi"] = norm_str(df_hs["Provinsi"])
df_hs["Kab/Kota"] = norm_str(df_hs[kab_col])

if "Tanggal" in df_hs.columns:
    tgl = pd.to_datetime(df_hs["Tanggal"], dayfirst=True, errors="coerce")
    df_hs["Tahun"] = pd.to_numeric(df_hs.get("Tahun"), errors="coerce").fillna(tgl.dt.year)
    df_hs["Bulan"] = pd.to_numeric(df_hs.get("Bulan"), errors="coerce").fillna(tgl.dt.month)
else:
    df_hs["Tahun"] = pd.to_numeric(df_hs["Tahun"], errors="coerce")
    df_hs["Bulan"] = pd.to_numeric(df_hs["Bulan"], errors="coerce")

df_hs["Confidence"] = (
    df_hs["Confidence"].astype(str).str.strip().str.title()
    if "Confidence" in df_hs.columns
    else "Unknown"
)

df_hs = df_hs.dropna(subset=["Provinsi", "Kab/Kota", "Tahun", "Bulan"]).copy()
df_hs["Tahun"] = df_hs["Tahun"].astype(int)
df_hs["Bulan"] = df_hs["Bulan"].astype(int)

agg_hs = (
    df_hs.groupby(["Provinsi", "Kab/Kota", "Tahun", "Bulan"], as_index=False)
    .agg(
        hotspot_count=("Confidence", "size"),
        hotspot_high=("Confidence", lambda s: (s == "High").sum()),
        hotspot_medium=("Confidence", lambda s: (s == "Medium").sum()),
        hotspot_low=("Confidence", lambda s: (s == "Low").sum()),
    )
)

# 2. METEOROLOGI (BPS & BMKG terpisah)
meteo_path = cari_file(["meteorologi_final_FIX.xlsx"])
df_bps_agg = pd.DataFrame(columns=["Provinsi", "Kab/Kota", "Tahun", "Bulan", "Suhu_BPS"])
df_bmkg_prov = pd.DataFrame(
    columns=[
        "Provinsi", "Tahun", "Bulan",
        "Curah_Hujan", "Angin_Max", "Angin_Avg",
        "Kelembaban", "Suhu_Max", "Suhu_Min", "Suhu_BMKG",
    ]
)

if meteo_path is not None:
    m_xls = pd.ExcelFile(meteo_path)
    if "BPS_Suhu_MultiKab" in m_xls.sheet_names:
        df_bps = pd.read_excel(meteo_path, sheet_name="BPS_Suhu_MultiKab")
        bps_kab_col = "Kab/Kota" if "Kab/Kota" in df_bps.columns else "Kab Kota"
        df_bps["Provinsi"] = norm_str(df_bps["Provinsi"])
        df_bps["Kab/Kota"] = norm_str(df_bps[bps_kab_col])
        df_bps["Tahun"] = pd.to_numeric(df_bps["Tahun"], errors="coerce")
        df_bps["Bulan"] = pd.to_numeric(df_bps["Bulan"], errors="coerce")
        df_bps = df_bps.dropna(subset=["Provinsi", "Kab/Kota", "Tahun", "Bulan"])
        df_bps["Tahun"] = df_bps["Tahun"].astype(int)
        df_bps["Bulan"] = df_bps["Bulan"].astype(int)
        df_bps_agg = (
            df_bps.groupby(["Provinsi", "Kab/Kota", "Tahun", "Bulan"], as_index=False)
            .agg(Suhu_BPS=("Suhu_BPS", "mean"))
        )

    if "BMKG_Lengkap_2Stasiun" in m_xls.sheet_names:
        df_bmkg = pd.read_excel(meteo_path, sheet_name="BMKG_Lengkap_2Stasiun")
        df_bmkg["Provinsi"] = norm_str(df_bmkg["Provinsi"])
        df_bmkg["Tahun"] = pd.to_numeric(df_bmkg["Tahun"], errors="coerce")
        df_bmkg["Bulan"] = pd.to_numeric(df_bmkg["Bulan"], errors="coerce")
        df_bmkg = df_bmkg.dropna(subset=["Provinsi", "Tahun", "Bulan"])
        df_bmkg["Tahun"] = df_bmkg["Tahun"].astype(int)
        df_bmkg["Bulan"] = df_bmkg["Bulan"].astype(int)
        bmkg_cols = [
            c for c in [
                "Curah_Hujan", "Angin_Max", "Angin_Avg",
                "Kelembaban", "Suhu_Max", "Suhu_Min", "Suhu_BMKG",
            ]
            if c in df_bmkg.columns
        ]
        if bmkg_cols:
            df_bmkg_prov = (
                df_bmkg.groupby(["Provinsi", "Tahun", "Bulan"], as_index=False)[bmkg_cols].mean()
            )

# 3. GAMBUT
gambut_path = cari_file(["kerusakan_gambut_kalbar_kalteng.csv"])
df_gambut_clean = pd.DataFrame(
    columns=["Provinsi", "gambut_luas_total_ha", "persen_tidak_rusak", "persen_terdegradasi"]
)
if gambut_path is not None:
    df_g = pd.read_csv(gambut_path)
    prov_g = "provinsi" if "provinsi" in df_g.columns else "Provinsi"
    df_g["Provinsi"] = norm_str(df_g[prov_g])
    keep_g = [c for c in ["luas_total_ha", "persen_tidak_rusak", "persen_terdegradasi"] if c in df_g.columns]
    df_gambut_clean = df_g[["Provinsi"] + keep_g].rename(columns={"luas_total_ha": "gambut_luas_total_ha"})

# 4. TUTUPAN LAHAN
tutupan_path = cari_file([
    "penutupan_lahan_kalimantan_tengah_barat_2023_bersih (1).csv",
    "penutupan_lahan_kalimantan_tengah_barat_2023_bersih.csv",
])
df_tutupan_clean = pd.DataFrame(
    columns=[
        "Provinsi", "kawasan_hutan_ribu_ha",
        "luar_kawasan_hutan_apl_ribu_ha", "persen_kawasan_hutan", "persen_apl",
    ]
)
if tutupan_path is not None:
    df_t = pd.read_csv(tutupan_path)
    prov_t = "provinsi" if "provinsi" in df_t.columns else "Provinsi"
    df_t["Provinsi"] = norm_str(df_t[prov_t])
    keep_t = [
        c for c in [
            "kawasan_hutan_ribu_ha", "luar_kawasan_hutan_apl_ribu_ha",
            "persen_kawasan_hutan", "persen_apl",
        ]
        if c in df_t.columns
    ]
    df_tutupan_clean = df_t[["Provinsi"] + keep_t]

# 5. GABUNG -> data/feature.csv
kunci = ["Provinsi", "Kab/Kota", "Tahun", "Bulan"]
wilayah = agg_hs[["Provinsi", "Kab/Kota"]].drop_duplicates()
tahun_unik = sorted(agg_hs["Tahun"].unique())
waktu = pd.DataFrame(
    [(t, b) for t in tahun_unik for b in range(1, 13)],
    columns=["Tahun", "Bulan"],
)
df_feat = wilayah.merge(waktu, how="cross").merge(agg_hs, on=kunci, how="left")
kolom_hs = ["hotspot_count", "hotspot_high", "hotspot_medium", "hotspot_low"]
df_feat[kolom_hs] = df_feat[kolom_hs].fillna(0).astype(int)

df_feat = df_feat.merge(df_bps_agg, on=kunci, how="left")
df_feat = df_feat.merge(df_bmkg_prov, on=["Provinsi", "Tahun", "Bulan"], how="left")
df_feat = df_feat.merge(df_gambut_clean, on="Provinsi", how="left")
df_feat = df_feat.merge(df_tutupan_clean, on="Provinsi", how="left")

df_feat = df_feat.sort_values(kunci).reset_index(drop=True)
grup = df_feat.groupby(["Provinsi", "Kab/Kota"])["hotspot_count"]
df_feat["hotspot_lag1"] = grup.shift(1)
df_feat["hotspot_lag2"] = grup.shift(2)
df_feat["is_kemarau"] = df_feat["Bulan"].isin([7, 8, 9, 10]).astype(int)
df_feat["kab_code"] = df_feat["Kab/Kota"].astype("category").cat.codes

df_feat.to_csv(os.path.join(DATA_DIR, "feature.csv"), index=False)

# 6. PREDIKSI XGBOOST -> data/prediksi_risiko.csv
FITUR = [
    c for c in [
        "Bulan", "kab_code", "hotspot_lag1", "hotspot_lag2", "is_kemarau",
        "Suhu_BPS", "Curah_Hujan", "Angin_Max", "Angin_Avg",
        "Kelembaban", "Suhu_Max", "Suhu_Min", "Suhu_BMKG",
        "persen_terdegradasi", "persen_kawasan_hutan", "persen_apl",
    ]
    if c in df_feat.columns
]
X = df_feat[FITUR].apply(pd.to_numeric, errors="coerce")

df_feat["skor_resiko"] = "Rendah"
tahun_uji = max(tahun_unik)
eval_actual = None
eval_pred = None

for idx, tahun in enumerate(tahun_unik):
    uji_mask = df_feat["Tahun"] == tahun
    if idx == 0:
        # Tahun pertama: tidak ada histori tahun sebelumnya, pakai baseline kuantil tahun berjalan
        acuan = df_feat.loc[uji_mask, "hotspot_count"]
        q50, q80 = acuan.quantile(0.50), acuan.quantile(0.80)
        df_feat.loc[uji_mask, "skor_resiko"] = [
            label_risiko(v, q50, q80) for v in df_feat.loc[uji_mask, "hotspot_count"]
        ]
        continue

    latih_mask = df_feat["Tahun"] < tahun
    acuan = df_feat.loc[latih_mask, "hotspot_count"]
    q50, q80 = acuan.quantile(0.50), acuan.quantile(0.80)

    model = XGBRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=4,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=1.0,
        reg_lambda=2.0,
        random_state=42,
    )
    model.fit(X.loc[latih_mask], df_feat.loc[latih_mask, "hotspot_count"])
    pred_uji = np.clip(model.predict(X.loc[uji_mask]), 0, None)
    labels_pred = [label_risiko(v, q50, q80) for v in pred_uji]
    df_feat.loc[uji_mask, "skor_resiko"] = labels_pred

    if tahun == tahun_uji:
        eval_actual = [label_risiko(v, q50, q80) for v in df_feat.loc[uji_mask, "hotspot_count"]]
        eval_pred = labels_pred

if eval_actual is not None:
    print(f"Evaluasi data uji {tahun_uji}:")
    print(classification_report(eval_actual, eval_pred, zero_division=0))

df_feat[kunci + ["skor_resiko"]].to_csv(
    os.path.join(DATA_DIR, "prediksi_risiko.csv"), index=False
)
print("[OK] data/feature.csv dan data/prediksi_risiko.csv disimpan")