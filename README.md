# Dashboard Informasi Penanganan & Prediksi Risiko Karhutla

Sistem informasi berbasis **Streamlit** dan **Machine Learning (XGBoost)** untuk memantau sebaran titik panas (*hotspot*), kondisi meteorologi, status kerusakan gambut, tutupan lahan, serta memprediksi risiko kebakaran hutan dan lahan di **Kalimantan Barat** dan **Kalimantan Tengah**.

---

## Tentang Proyek

Kebakaran hutan dan lahan (karhutla) merupakan bencana musiman yang berulang di Kalimantan Barat dan Kalimantan Tengah, terutama pada wilayah dengan ekosistem gambut yang rentan terdegradasi. Proyek ini membangun **dashboard monitoring interaktif** sekaligus **model prediksi risiko karhutla** tingkat kabupaten/kota per bulan sebagai alat bantu pemantauan dini dan penentuan prioritas penanganan lapangan.

Data yang diolah mencakup histori titik panas (*hotspot*) tahun 2023–2025, kondisi meteorologi, status kerusakan gambut, serta tutupan lahan (KLHK). Seluruh komponen diintegrasikan ke dalam aplikasi web berbasis **Streamlit** dengan dukungan prediksi berbasis **XGBoost Regressor**.

---

## Anggota Tim

| No | Nama Lengkap | NIM |
| :---: | :--- | :---: |
| 1 | **Bilqis Keyra Azahra** | 103132400043 | 
| 2 | **Cut Geubrina Dwi Maharani** | 103132400034 | 
| 3 | **Rimbhi Putri Aulia Azzahra** | 103132400018 |
| 4 | **Rebeca Grace Catlia Wahyudi** | 103132400015 | 
| 5 | **Enggar Tri Rahmahdani** | 103132400007 | 

---

## Fitur Utama

1. **Peta Sebaran Hotspot** — Visualisasi interaktif titik panas dengan filter provinsi, tahun, dan tingkat *confidence*.
2. **Tren Hotspot per Kabupaten** — Grafik peringkat kabupaten/kota dengan titik panas terbanyak dan tren bulanan.
3. **Meteorologi** — Data cuaca bulanan lengkap BMKG (2 stasiun utama, 2024–2026) dan suhu BPS per kabupaten (2022–2023, parsial).
4. **Gambut & Tutupan Lahan** — Ringkasan luasan status kerusakan gambut serta perbandingan kawasan hutan dan APL (2023).
5. **Prediksi Risiko** — Hasil prediksi jumlah hotspot dan kategori risiko (**Rendah**, **Sedang**, **Tinggi**) tingkat kabupaten/kota per bulan menggunakan model **XGBoost Regressor**.
6. **KPI & Insight Otomatis** — Kartu ringkasan total hotspot, kabupaten terdampak, persentase degradasi gambut, wilayah paling rawan, dan puncak musim karhutla.

---

## Struktur Proyek

```text
sistemprediksikarhutla/
├── app.py                        # Entry point utama dashboard Streamlit
├── train_ml.py                   # Pipeline ML (feature table, training XGBoost, evaluasi & export)
├── requirements.txt              # Daftar dependensi Python
├── evaluasi_model.csv            # Tabel perbandingan MAE, RMSE, dan R²
├── evaluasi_model.png            # Grafik perbandingan aktual vs prediksi bulanan (2025)
├── feature_importance.png        # Grafik Top 10 fitur paling berpengaruh (XGBoost)
├── src/
│   └── components/               # Modul komponen visualisasi dashboard
│       ├── peta_tren.py
│       └── meteo_gambut_prediksi.py
└── data/
    ├── hotspot_all_clean.xlsx
    ├── meteorologi_final_FIX.xlsx
    ├── kerusakan_gambut_kalbar_kalteng.csv
    ├── penutupan_lahan_kalimantan_tengah_barat_2023_bersih (1).csv
    ├── feature_table.csv         # Output ML: tabel fitur panel (28 kab/kota × 36 bulan)
    ├── prediksi_hotspot.csv      # Output ML: hasil prediksi risiko 2025
    └── prediksi_risiko.csv       # Output ML: salinan untuk fallback app.py
