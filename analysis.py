import time
import pandas as pd
import numpy as np
import os

# ===================== KONFIGURASI =====================
BUDGET_FILE = "bluebird_fleet_budget.csv"
ACTUAL_FILE  = "bluebird_fleet_actual.csv"

# ===================== MULAI TIMER =====================
start_time = time.time()

print("📂 Membaca data dari CSV...")

# Cek keberadaan file
if not os.path.exists(BUDGET_FILE) or not os.path.exists(ACTUAL_FILE):
    raise FileNotFoundError("File CSV tidak ditemukan. Pastikan kedua file ada.")

# Baca data dengan tipe data yang efisien
df_b = pd.read_csv(BUDGET_FILE, low_memory=False)
df_a = pd.read_csv(ACTUAL_FILE, low_memory=False)

print(f"✅ Data budget: {len(df_b):,} baris")
print(f"✅ Data aktual: {len(df_a):,} baris")

# ===================== VALIDASI AWAL =====================
# Cek kolom yang diperlukan
required_cols_b = ["Fleet_ID", "Pool_Location", "Vehicle_Type", 
                   "Budget_Revenue", "Budget_Fuel_Cost", "Budget_Maintenance_Cost"]
required_cols_a = ["Fleet_ID", "Pool_Location", "Vehicle_Type",
                   "Actual_Revenue", "Actual_Fuel_Cost", "Actual_Maintenance_Cost"]

missing_b = set(required_cols_b) - set(df_b.columns)
missing_a = set(required_cols_a) - set(df_a.columns)
if missing_b or missing_a:
    raise ValueError(f"Kolom hilang: Budget {missing_b}, Actual {missing_a}")

# Konversi tipe data ke numerik (jika perlu)
for col in ["Budget_Revenue", "Budget_Fuel_Cost", "Budget_Maintenance_Cost"]:
    df_b[col] = pd.to_numeric(df_b[col], errors='coerce')
for col in ["Actual_Revenue", "Actual_Fuel_Cost", "Actual_Maintenance_Cost"]:
    df_a[col] = pd.to_numeric(df_a[col], errors='coerce')

# Hapus baris dengan nilai kosong pada kolom kunci
df_b.dropna(subset=["Fleet_ID", "Pool_Location", "Vehicle_Type"], inplace=True)
df_a.dropna(subset=["Fleet_ID", "Pool_Location", "Vehicle_Type"], inplace=True)

print(f"🧹 Setelah pembersihan: Budget {len(df_b):,}, Actual {len(df_a):,}")

# ===================== MERGE DATA =====================
print("🔄 Menggabungkan data...")
df_merged = pd.merge(df_b, df_a, on=["Fleet_ID", "Pool_Location", "Vehicle_Type"], 
                     how="inner", validate="one_to_one")
print(f"📊 Jumlah data tergabung: {len(df_merged):,} baris")

# Cek duplikasi Fleet_ID (seharusnya unik)
dups = df_merged["Fleet_ID"].duplicated().sum()
if dups > 0:
    print(f"⚠️ Terdapat {dups} Fleet_ID duplikat. Menghapus duplikat...")
    df_merged.drop_duplicates(subset=["Fleet_ID"], keep="first", inplace=True)
    print(f"📊 Setelah deduplikasi: {len(df_merged):,} baris")

# ===================== HITUNG METRIK KEUANGAN =====================
print("📈 Menghitung metrik keuangan...")

# Total biaya aktual
df_merged["Total_Actual_Cost"] = df_merged["Actual_Fuel_Cost"] + df_merged["Actual_Maintenance_Cost"]

# Laba aktual
df_merged["Actual_Profit"] = df_merged["Actual_Revenue"] - df_merged["Total_Actual_Cost"]

# Total biaya budget
df_merged["Total_Budget_Cost"] = df_merged["Budget_Fuel_Cost"] + df_merged["Budget_Maintenance_Cost"]

# Varians total OPEX (aktual - budget)
df_merged["Total_Opex_Variance"] = df_merged["Total_Actual_Cost"] - df_merged["Total_Budget_Cost"]

# Persentase kontribusi biaya (hindari division by zero)
eps = 1e-9  # epsilon untuk menghindari nol
df_merged["Fuel_Contribution_Pct"] = np.where(
    df_merged["Total_Actual_Cost"] > 0,
    (df_merged["Actual_Fuel_Cost"] / df_merged["Total_Actual_Cost"]) * 100,
    0.0
)
df_merged["Maintenance_Contribution_Pct"] = np.where(
    df_merged["Total_Actual_Cost"] > 0,
    (df_merged["Actual_Maintenance_Cost"] / df_merged["Total_Actual_Cost"]) * 100,
    0.0
)

# Net profit margin (hindari division by zero)
df_merged["Net_Profit_Margin_Pct"] = np.where(
    df_merged["Actual_Revenue"] > 0,
    (df_merged["Actual_Profit"] / df_merged["Actual_Revenue"]) * 100,
    0.0
)

# ===================== RINGKASAN STRATEGIS PER TIPE ARMADA =====================
fleet_summary = (
    df_merged.groupby("Vehicle_Type")[
        [
            "Fuel_Contribution_Pct",
            "Maintenance_Contribution_Pct",
            "Net_Profit_Margin_Pct",
        ]
    ]
    .mean()
    .round(2)
)

# ===================== AUDIT DEVIASI PER POOL =====================
pool_summary = df_merged.groupby("Pool_Location")[
    ["Total_Opex_Variance", "Actual_Profit"]
].sum()
pool_summary["Pool_Net_Profit_IDR_Billion"] = (pool_summary["Actual_Profit"] / 1_000_000).round(2)

# ===================== CETAK LAPORAN =====================
print("\n" + "=" * 70)
print("          BLUE BIRD GROUP - STRATEGIC FINANCIAL REPORT          ")
print("=" * 70)
print(fleet_summary)
print("\n" + "=" * 70)
print("               REGIONAL POOL COMPLIANCE AUDIT                   ")
print("=" * 70)
print(pool_summary[["Total_Opex_Variance", "Pool_Net_Profit_IDR_Billion"]])

# ===================== SIMPAN HASIL KE CSV =====================
fleet_summary.to_csv("fleet_summary_report.csv")
pool_summary.to_csv("pool_summary_report.csv")
print("\n💾 Ringkasan disimpan ke 'fleet_summary_report.csv' dan 'pool_summary_report.csv'.")

# ===================== INFO PERFORMANSI =====================
execution_time = time.time() - start_time
print(f"\n⚡ Pemrosesan {len(df_merged):,} data selesai dalam: {execution_time:.2f} detik.")
print(f"🧠 Memori terpakai (estimasi): {df_merged.memory_usage(deep=True).sum() / 1024**2:.2f} MB")