# Model Utama: XGBoost Regressor (dengan baseline Naive Lag-1 & Seasonal Lag-12)

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

# konfigurasi
DATA_DIR = "data"
PATH_HOTSPOT = os.path.join(DATA_DIR, "hotspot_all_clean.xlsx")
PATH_METEO = os.path.join(DATA_DIR, "meteorologi_final_FIX.xlsx")
PATH_GAMBUT = os.path.join(DATA_DIR, "kerusakan_gambut_kalbar_kalteng.csv")
PATH_TUTUPAN = os.path.join(DATA_DIR, "penutupan_lahan_kalimantan_tengah_barat_2023_bersih (1).csv")
PATH_TUTUPAN_ALT = os.path.join(DATA_DIR, "penutupan_lahan_kalimantan_tengah_barat_2023_bersih.csv")

OUT_FEATURE = os.path.join(DATA_DIR, "feature_table.csv")
OUT_PREDIKSI = os.path.join(DATA_DIR, "prediksi_hotspot.csv")
OUT_PREDIKSI_RISIKO = os.path.join(DATA_DIR, "prediksi_risiko.csv")
OUT_EVALUASI = "evaluasi_model.csv"


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    # load data dan standarisasi data
    df_hot = pd.read_excel(PATH_HOTSPOT, sheet_name="Detail")
    df_hot["Provinsi"] = df_hot["Provinsi"].astype(str).str.strip().str.upper()
    df_hot["Kab Kota"] = df_hot["Kab Kota"].astype(str).str.strip().str.upper()
    df_hot["Confidence"] = df_hot["Confidence"].astype(str).str.strip().str.title()
    df_hot["Tahun"] = df_hot["Tahun"].astype(int)
    df_hot["Bulan"] = df_hot["Bulan"].astype(int)

    xls_met = pd.ExcelFile(PATH_METEO)
    df_gab = pd.read_excel(xls_met, sheet_name="Gabungan")
    df_gab["Provinsi"] = df_gab["Provinsi"].astype(str).str.strip().str.upper()
    df_gab["Kab Kota"] = df_gab["Kab Kota"].astype(str).str.strip().str.upper()

    df_gambut = pd.read_csv(PATH_GAMBUT)
    df_gambut["Provinsi"] = df_gambut["provinsi"].astype(str).str.strip().str.upper()

    tutupan_path = PATH_TUTUPAN if os.path.exists(PATH_TUTUPAN) else PATH_TUTUPAN_ALT
    df_tutupan = pd.read_csv(tutupan_path)
    df_tutupan["Provinsi"] = df_tutupan["provinsi"].astype(str).str.strip().str.upper()

    # agregasi dan pembentukan feature table
    hot_agg = df_hot.groupby(["Provinsi", "Kab Kota", "Tahun", "Bulan"]).agg(
        jumlah_hotspot=("Latitude", "size"),
        hotspot_high=("Confidence", lambda x: (x == "High").sum()),
        hotspot_medium=("Confidence", lambda x: (x == "Medium").sum()),
        hotspot_low=("Confidence", lambda x: (x == "Low").sum()),
    ).reset_index()

    kab_prov = df_hot[["Provinsi", "Kab Kota"]].drop_duplicates().sort_values(["Provinsi", "Kab Kota"])
    years = sorted(df_hot["Tahun"].unique())
    panel = pd.concat(
        [kab_prov.assign(Tahun=int(y), Bulan=int(m)) for y in years for m in range(1, 13)],
        ignore_index=True,
    )

    feat = panel.merge(hot_agg, on=["Provinsi", "Kab Kota", "Tahun", "Bulan"], how="left")
    for col in ["jumlah_hotspot", "hotspot_high", "hotspot_medium", "hotspot_low"]:
        feat[col] = feat[col].fillna(0).astype(int)

    # Gabung meteorologi (kabupaten-bulan + proksi provinsi-bulan)
    bmkg_cols = ["Curah_Hujan", "Angin_Max", "Angin_Avg", "Kelembaban", "Suhu_Max", "Suhu_Min", "Suhu_BMKG"]
    met_prov = df_gab.groupby(["Provinsi", "Tahun", "Bulan"])[["Suhu_BPS"] + bmkg_cols].mean().reset_index()
    met_prov.rename(columns={c: f"{c}_prov" for c in ["Suhu_BPS"] + bmkg_cols}, inplace=True)

    met_kab = df_gab.groupby(["Provinsi", "Kab Kota", "Tahun", "Bulan"])[["Suhu_BPS"] + bmkg_cols].mean().reset_index()
    feat = feat.merge(met_kab, on=["Provinsi", "Kab Kota", "Tahun", "Bulan"], how="left")
    feat = feat.merge(met_prov, on=["Provinsi", "Tahun", "Bulan"], how="left")

    feat["suhu_gabungan"] = (
        feat["Suhu_BMKG"]
        .combine_first(feat["Suhu_BPS"])
        .combine_first(feat["Suhu_BMKG_prov"])
        .combine_first(feat["Suhu_BPS_prov"])
    )
    feat["curah_hujan_proxy"] = feat["Curah_Hujan"].combine_first(feat["Curah_Hujan_prov"])
    feat["kelembaban_proxy"] = feat["Kelembaban"].combine_first(feat["Kelembaban_prov"])
    feat["angin_avg_proxy"] = feat["Angin_Avg"].combine_first(feat["Angin_Avg_prov"])
    feat["angin_max_proxy"] = feat["Angin_Max"].combine_first(feat["Angin_Max_prov"])

    # Gabung gambut & tutupan lahan (tingkat provinsi)
    feat = feat.merge(
        df_gambut[["Provinsi", "luas_total_ha", "persen_terdegradasi"]],
        on="Provinsi", how="left",
    )
    feat = feat.merge(
        df_tutupan[["Provinsi", "kawasan_hutan_ribu_ha", "luar_kawasan_hutan_apl_ribu_ha", "persen_kawasan_hutan", "persen_apl"]],
        on="Provinsi", how="left",
    )

    # Fitur musiman & lag historis
    feat = feat.sort_values(["Provinsi", "Kab Kota", "Tahun", "Bulan"]).reset_index(drop=True)
    feat["bulan_sin"] = np.sin(2 * np.pi * feat["Bulan"] / 12)
    feat["bulan_cos"] = np.cos(2 * np.pi * feat["Bulan"] / 12)
    feat["is_kemarau"] = feat["Bulan"].isin([7, 8, 9, 10]).astype(int)

    grp = feat.groupby(["Provinsi", "Kab Kota"])["jumlah_hotspot"]
    feat["lag_1"] = grp.shift(1)
    feat["lag_2"] = grp.shift(2)
    feat["lag_3"] = grp.shift(3)
    feat["lag_12"] = grp.shift(12)
    feat["roll_mean_3"] = grp.transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())

    feat["prov_code"] = (feat["Provinsi"] == "KALIMANTAN TENGAH").astype(int)
    feat["kab_code"] = feat["Kab Kota"].astype("category").cat.codes

    export_cols = [
        "Provinsi", "Kab Kota", "Tahun", "Bulan",
        "jumlah_hotspot", "hotspot_high", "hotspot_medium", "hotspot_low",
        "lag_1", "lag_2", "lag_3", "lag_12", "roll_mean_3",
        "bulan_sin", "bulan_cos", "is_kemarau",
        "suhu_gabungan", "curah_hujan_proxy", "kelembaban_proxy", "angin_avg_proxy", "angin_max_proxy",
        "luas_total_ha", "persen_terdegradasi",
        "kawasan_hutan_ribu_ha", "luar_kawasan_hutan_apl_ribu_ha", "persen_kawasan_hutan", "persen_apl",
        "prov_code", "kab_code",
    ]
    feat_clean = feat[export_cols].copy()
    feat_clean.to_csv(OUT_FEATURE, index=False)
    print(f"[OK] Disimpan: {OUT_FEATURE} ({feat_clean.shape})")

    # time based split (train 2023-2024) (test: 2025)
    train_df = feat_clean[(feat_clean["Tahun"] < 2025) & (feat_clean["lag_1"].notna())].copy()
    test_df = feat_clean[feat_clean["Tahun"] == 2025].copy()

    feature_cols = [
        "Bulan", "bulan_sin", "bulan_cos", "is_kemarau",
        "lag_1", "lag_2", "lag_3", "roll_mean_3",
        "suhu_gabungan", "curah_hujan_proxy", "kelembaban_proxy", "angin_avg_proxy", "angin_max_proxy",
        "persen_terdegradasi", "persen_kawasan_hutan", "persen_apl",
        "prov_code", "kab_code",
    ]

    medians = train_df[feature_cols].median()
    X_train = train_df[feature_cols].fillna(medians)
    y_train = train_df["jumlah_hotspot"]
    X_test = test_df[feature_cols].fillna(medians)
    y_test = test_df["jumlah_hotspot"]

    # training dan evaluasi baseline + xgboost
    results = []

    p_lag1 = test_df["lag_1"].fillna(0).values
    results.append({
        "Model": "Naive Baseline (Lag-1)",
        "MAE": mean_absolute_error(y_test, p_lag1),
        "RMSE": root_mean_squared_error(y_test, p_lag1),
        "R2": r2_score(y_test, p_lag1),
    })

    p_lag12 = test_df["lag_12"].fillna(0).values
    results.append({
        "Model": "Naive Seasonal (Lag-12)",
        "MAE": mean_absolute_error(y_test, p_lag12),
        "RMSE": root_mean_squared_error(y_test, p_lag12),
        "R2": r2_score(y_test, p_lag12),
    })

    # Model XGBoost Regressor
    xgb = XGBRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=4,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=1.0,
        reg_lambda=2.0,
        random_state=42,
    )
    xgb.fit(X_train, y_train)
    p_xgb = np.clip(xgb.predict(X_test), 0, None)
    results.append({
        "Model": "XGBoost Regressor",
        "MAE": mean_absolute_error(y_test, p_xgb),
        "RMSE": root_mean_squared_error(y_test, p_xgb),
        "R2": r2_score(y_test, p_xgb),
    })

    res_df = pd.DataFrame(results).sort_values("MAE")
    res_df.to_csv(OUT_EVALUASI, index=False)
    print(f"\n[OK] Disimpan: {OUT_EVALUASI}")
    print(res_df.to_string(index=False))

    # export
    q50 = train_df["jumlah_hotspot"].quantile(0.50)
    q80 = train_df["jumlah_hotspot"].quantile(0.80)

    def label_risiko(val):
        if val < q50:
            return "Rendah"
        if val <= q80:
            return "Sedang"
        return "Tinggi"

    df_out = pd.DataFrame({
        "provinsi": test_df["Provinsi"].astype(str).str.upper().values,
        "kabupaten": test_df["Kab Kota"].astype(str).str.upper().values,
        "tahun": test_df["Tahun"].astype(int).values,
        "bulan": test_df["Bulan"].astype(int).values,
        "aktual_hotspot": y_test.astype(int).values,
        "prediksi_hotspot": np.round(p_xgb, 0).astype(int),
    })
    df_out["risiko"] = df_out["prediksi_hotspot"].apply(label_risiko)

    df_out.to_csv(OUT_PREDIKSI, index=False)
    df_out.to_csv(OUT_PREDIKSI_RISIKO, index=False)
    print(f"\n[OK] Disimpan: {OUT_PREDIKSI} & {OUT_PREDIKSI_RISIKO} ({df_out.shape})")

    # visualisasi evaluasi dan feature importance xgboost
    monthly_comp = pd.DataFrame({
        "Bulan": test_df["Bulan"].values,
        "Aktual": y_test.values,
        "Naive (Lag-1)": p_lag1,
        "XGBoost": p_xgb,
    }).groupby("Bulan").sum().reset_index()

    plt.figure(figsize=(10, 5))
    plt.plot(monthly_comp["Bulan"], monthly_comp["Aktual"], marker="o", linewidth=2.5, color="#1f1b17", label="Aktual 2025")
    plt.plot(monthly_comp["Bulan"], monthly_comp["Naive (Lag-1)"], linestyle="--", marker="s", color="#8d99ae", label="Naive (Lag-1)")
    plt.plot(monthly_comp["Bulan"], monthly_comp["XGBoost"], marker="^", color="#d95d39", label="XGBoost Regressor")
    plt.title("Perbandingan Total Hotspot Aktual vs Prediksi Bulanan (2025)", fontsize=12, fontweight="bold")
    plt.xlabel("Bulan")
    plt.ylabel("Total Hotspot")
    plt.xticks(range(1, 13))
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("evaluasi_model.png", dpi=150)
    plt.close()

    fi_xgb = pd.Series(xgb.feature_importances_, index=feature_cols).sort_values(ascending=True).tail(10)
    plt.figure(figsize=(8, 5))
    fi_xgb.plot(kind="barh", color="#d95d39")
    plt.title("Top 10 Feature Importance — XGBoost Regressor", fontsize=12, fontweight="bold")
    plt.xlabel("Tingkat Kepentingan Fitur")
    plt.tight_layout()
    plt.savefig("feature_importance.png", dpi=150)
    plt.close()
    print("[OK] Grafik evaluasi_model.png & feature_importance.png tersimpan.")


if __name__ == "__main__":
    main()
