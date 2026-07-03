import numpy as np
import pandas as pd

# --- KONFIGURASI ---
n_rows = 500000  # 500.000 data perjalanan/operasional bulanan armada

pools = [
    "Pool Mampang",
    "Pool Ciputat",
    "Pool Bekasi",
    "Pool Tangerang",
    "Pool Kelapa Gading",
]
vehicle_types = ["Toyota Avanza (ICE)", "BYD T3 (EV)", "Hyundai Ioniq 5 (EV)"]

np.random.seed(42)

# --- GENERATE ID & ATRIBUT ---
fleet_ids = [f"BB-2026-{i:05d}" for i in range(1, n_rows + 1)]
selected_pools = np.random.choice(pools, n_rows)
selected_vehicles = np.random.choice(
    vehicle_types, n_rows, p=[0.6, 0.25, 0.15]
)  # 60% ICE, 40% EV

# --- 1. DATA BUDGET (Target Bulanan) ---
# Perbaikan: gunakan np.round, bukan np.random.round
budget_revenue = np.round(np.random.uniform(1500, 3500, n_rows), -1)  # dalam ribuan IDR

# Vektorisasi biaya bahan bakar & perawatan berdasarkan tipe kendaraan
is_ice = np.array(["ICE" in v for v in selected_vehicles])
budget_fuel = np.empty(n_rows)
budget_maintenance = np.empty(n_rows)

# ICE
budget_fuel[is_ice] = budget_revenue[is_ice] * np.random.uniform(0.35, 0.40, size=np.sum(is_ice))
budget_maintenance[is_ice] = budget_revenue[is_ice] * np.random.uniform(0.08, 0.12, size=np.sum(is_ice))

# EV
budget_fuel[~is_ice] = budget_revenue[~is_ice] * np.random.uniform(0.10, 0.15, size=np.sum(~is_ice))
budget_maintenance[~is_ice] = budget_revenue[~is_ice] * np.random.uniform(0.03, 0.05, size=np.sum(~is_ice))

df_budget = pd.DataFrame({
    "Fleet_ID": fleet_ids,
    "Pool_Location": selected_pools,
    "Vehicle_Type": selected_vehicles,
    "Budget_Revenue": budget_revenue,
    "Budget_Fuel_Cost": np.round(budget_fuel, -1),
    "Budget_Maintenance_Cost": np.round(budget_maintenance, -1),
})

# --- 2. DATA AKTUAL (Realisasi) ---
actual_revenue = np.round(budget_revenue * np.random.uniform(0.92, 1.02, size=n_rows), -1)

# Vektorisasi biaya aktual
actual_fuel = np.empty(n_rows)
actual_maintenance = np.empty(n_rows)

# ICE: BBM melonjak
actual_fuel[is_ice] = df_budget["Budget_Fuel_Cost"][is_ice] * np.random.uniform(1.05, 1.20, size=np.sum(is_ice))
actual_maintenance[is_ice] = df_budget["Budget_Maintenance_Cost"][is_ice] * np.random.uniform(0.95, 1.10, size=np.sum(is_ice))

# EV: biaya stabil/hemat
actual_fuel[~is_ice] = df_budget["Budget_Fuel_Cost"][~is_ice] * np.random.uniform(0.98, 1.02, size=np.sum(~is_ice))
actual_maintenance[~is_ice] = df_budget["Budget_Maintenance_Cost"][~is_ice] * np.random.uniform(0.90, 1.05, size=np.sum(~is_ice))

df_actual = pd.DataFrame({
    "Fleet_ID": fleet_ids,
    "Pool_Location": selected_pools,
    "Vehicle_Type": selected_vehicles,
    "Actual_Revenue": actual_revenue,
    "Actual_Fuel_Cost": np.round(actual_fuel, -1),
    "Actual_Maintenance_Cost": np.round(actual_maintenance, -1),
})

# --- SIMPAN KE CSV ---
df_budget.to_csv("bluebird_fleet_budget.csv", index=False)
df_actual.to_csv("bluebird_fleet_actual.csv", index=False)

print("Sukses! Data Dummy Operasional Blue Bird 500.000 baris berhasil dibuat.")
