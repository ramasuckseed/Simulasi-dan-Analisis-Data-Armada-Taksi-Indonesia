# 🚖 Taxi Fleet Financial Dashboard – Simulasi & Analisis Data Armada

Proyek ini menyediakan rangkaian skrip Python untuk:
1. **Membangkitkan 500.000 data dummy** operasional armada taksi (anggaran dan realisasi).
2. **Menganalisis kinerja keuangan** secara agregat (per tipe kendaraan dan per pool).
3. **Melakukan simulasi skenario** (sensitivitas harga BBM, tarif EV, dan *forecasting* 6 bulan) untuk mendukung keputusan strategis CFO.

⚠️ Disclaimer: This dataset is entirely synthetic (generated via statistical distribution). It does not represent real operational data of any specific company. This project is strictly for academic portfolio demonstration.


---

## 📦 Struktur Proyek

| File / Folder            | Deskripsi |
|--------------------------|-----------|
| `generate_data.py`       | Menghasilkan 500.000 baris data budget & aktual dalam 2 file CSV. |
| `analyze_data.py`        | Membaca CSV, menggabungkan, menghitung metrik keuangan, dan mencetak laporan ringkasan. |
| `simulate.py`            | Menjalankan simulasi *what‑if* (harga BBM, tarif EV) dan *forecasting* 6 bulan. |
| `simulation_results/`    | Folder output untuk hasil simulasi (CSV). |
| `bluebird_fleet_budget.csv`  | Data anggaran (dihasilkan oleh `generate_data.py`). |
| `bluebird_fleet_actual.csv`  | Data realisasi (dihasilkan oleh `generate_data.py`). |
| `fleet_summary_report.csv`   | Ringkasan per tipe armada (dihasilkan `analyze_data.py`). |
| `pool_summary_report.csv`    | Ringkasan per pool (dihasilkan `analyze_data.py`). |

---

## 🔧 Persyaratan & Instalasi

- **Python 3.8+**
- Library: `numpy`, `pandas` (tidak ada dependency lain)

Instalasi:
```bash
pip install numpy pandas
