import numpy as np
import pandas as pd
import os

# === KONFIGURASI ===
OUTPUT_DIR = "simulation_results"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# === FUNGSI SIMULASI ===
def run_financial_simulation(fuel_price_shock_ice, ev_tariff_change, base_data=None):
    """
    Melakukan simulasi finansial dengan skenario perubahan harga BBM dan tarif EV.

    Parameters:
    -----------
    fuel_price_shock_ice : float
        Persentase perubahan harga BBM untuk kendaraan ICE (contoh: 0.15 untuk +15%)
    ev_tariff_change : float
        Persentase perubahan tarif/revenue untuk kendaraan EV (contoh: -0.05 untuk -5%)
    base_data : dict atau None
        Data baseline dalam bentuk dictionary dengan keys: Vehicle_Type, Monthly_Revenue_Base,
        Monthly_Fuel_Base, Monthly_Maint_Base. Jika None, gunakan data default.

    Returns:
    --------
    pd.DataFrame
        DataFrame dengan kolom: Vehicle_Type, Projected_Revenue, Projected_Fuel_Cost,
        Projected_Maint_Cost, Projected_Total_Opex, Projected_Net_Profit, Projected_Margin_Pct
    """
    # Validasi input
    if fuel_price_shock_ice < -1.0:
        raise ValueError("fuel_price_shock_ice tidak boleh kurang dari -100% (-1.0)")
    if ev_tariff_change < -1.0:
        raise ValueError("ev_tariff_change tidak boleh kurang dari -100% (-1.0)")

    if base_data is None:
        base_data = {
            "Vehicle_Type": [
                "Toyota Avanza (ICE)",
                "BYD T3 (EV)",
                "Hyundai Ioniq 5 (EV)",
            ],
            "Monthly_Revenue_Base": [1100.0, 350.0, 280.0],
            "Monthly_Fuel_Base": [420.0, 42.0, 31.0],
            "Monthly_Maint_Base": [110.0, 14.0, 12.0],
        }

    df_model = pd.DataFrame(base_data)

    # 1. PROSES SENSITIVITAS (What-If Impact)
    df_model["Projected_Revenue"] = np.where(
        df_model["Vehicle_Type"].str.contains("EV"),
        df_model["Monthly_Revenue_Base"] * (1 + ev_tariff_change),
        df_model["Monthly_Revenue_Base"],
    )

    df_model["Projected_Fuel_Cost"] = np.where(
        df_model["Vehicle_Type"].str.contains("ICE"),
        df_model["Monthly_Fuel_Base"] * (1 + fuel_price_shock_ice),
        df_model["Monthly_Fuel_Base"],
    )

    df_model["Projected_Maint_Cost"] = df_model["Monthly_Maint_Base"]

    # 2. PEMODELAN LABA RUGI
    df_model["Projected_Total_Opex"] = (
        df_model["Projected_Fuel_Cost"] + df_model["Projected_Maint_Cost"]
    )
    df_model["Projected_Net_Profit"] = (
        df_model["Projected_Revenue"] - df_model["Projected_Total_Opex"]
    )
    # Hindari division by zero
    df_model["Projected_Margin_Pct"] = np.where(
        df_model["Projected_Revenue"] != 0,
        (df_model["Projected_Net_Profit"] / df_model["Projected_Revenue"]) * 100,
        0.0
    )

    return df_model


# =====================================================================
# CASE STUDY 1: PREDIKSI & FORECASTING 6 BULAN KE DEPAN (H2 2026)
# =====================================================================
print("=" * 71)
print("             6-MONTH FINANCIAL FORECASTING (H2 2026)                   ")
print("=" * 71)

months = [
    "July 2026",
    "Aug 2026",
    "Sep 2026",
    "Oct 2026",
    "Nov 2026",
    "Dec 2026",
]
organic_growth_rate = 0.02  # 2% bulanan

# Ambil baseline kondisi normal (0% shock)
df_normal = run_financial_simulation(fuel_price_shock_ice=0.0, ev_tariff_change=0.0)
base_total_profit = df_normal["Projected_Net_Profit"].sum()

forecast_results = []
current_profit = base_total_profit

for m in months:
    current_profit = current_profit * (1 + organic_growth_rate)
    forecast_results.append({
        "Month": m,
        "Projected_Net_Profit_Billion": round(current_profit, 2)
    })

df_forecast = pd.DataFrame(forecast_results)
df_forecast["Cumulative_Profit_Billion"] = df_forecast["Projected_Net_Profit_Billion"].cumsum().round(2)

print(df_forecast.to_string(index=False))
print("\n")

# Simpan hasil forecasting
df_forecast.to_csv(os.path.join(OUTPUT_DIR, "forecast_6months.csv"), index=False)
print(f"✅ Hasil forecasting disimpan di {OUTPUT_DIR}/forecast_6months.csv\n")


# =====================================================================
# CASE STUDY 2: SENSITIVITY MATRIX (WHAT-IF SCENARIO FOR CFO)
# =====================================================================
print("=" * 71)
print("             CFO STRATEGIC SENSITIVITY STRESS-TEST                     ")
print("=" * 71)

# Skenario A: Kondisi Normal
sim_normal = run_financial_simulation(fuel_price_shock_ice=0.0, ev_tariff_change=0.0)
# Skenario B: Krisis Energi (Bahan bakar bensin naik 20%)
sim_crisis = run_financial_simulation(fuel_price_shock_ice=0.20, ev_tariff_change=0.0)
# Skenario C: Perang Harga Kompetitor (Tarif taksi EV terpaksa turun 10%)
sim_price_war = run_financial_simulation(fuel_price_shock_ice=0.0, ev_tariff_change=-0.10)
# Skenario D: Kombinasi (Fuel +20% dan EV tariff -10%)
sim_combined = run_financial_simulation(fuel_price_shock_ice=0.20, ev_tariff_change=-0.10)

print(
    f"1. Total Profit Bulanan (Normal Scenario)        : IDR {sim_normal['Projected_Net_Profit'].sum():.2f} Miliar"
)
print(
    f"2. Total Profit Bulanan (ICE Fuel Price +20%)    : IDR {sim_crisis['Projected_Net_Profit'].sum():.2f} Miliar"
)
print(
    f"3. Total Profit Bulanan (EV Price War Tariff -10%): IDR {sim_price_war['Projected_Net_Profit'].sum():.2f} Miliar"
)
print(
    f"4. Total Profit Bulanan (Combined: Fuel+20% & EV-10%): IDR {sim_combined['Projected_Net_Profit'].sum():.2f} Miliar"
)

print("\n=== Perbandingan Dampak Margin Per Kendaraan (%) ===")
comparison_margin = pd.DataFrame(
    {
        "Vehicle_Type": sim_normal["Vehicle_Type"],
        "Margin_Normal_%": sim_normal["Projected_Margin_Pct"].round(2),
        "Margin_Fuel_Shock_%": sim_crisis["Projected_Margin_Pct"].round(2),
        "Margin_EV_Price_War_%": sim_price_war["Projected_Margin_Pct"].round(2),
        "Margin_Combined_%": sim_combined["Projected_Margin_Pct"].round(2),
    }
)
print(comparison_margin.to_string(index=False))

# Simpan hasil sensitivitas
comparison_margin.to_csv(os.path.join(OUTPUT_DIR, "sensitivity_margin_comparison.csv"), index=False)
print(f"\n✅ Hasil sensitivitas disimpan di {OUTPUT_DIR}/sensitivity_margin_comparison.csv")

# Juga simpan data simulasi lengkap untuk setiap skenario
sim_normal.to_csv(os.path.join(OUTPUT_DIR, "sim_normal.csv"), index=False)
sim_crisis.to_csv(os.path.join(OUTPUT_DIR, "sim_crisis.csv"), index=False)
sim_price_war.to_csv(os.path.join(OUTPUT_DIR, "sim_price_war.csv"), index=False)
sim_combined.to_csv(os.path.join(OUTPUT_DIR, "sim_combined.csv"), index=False)

print("\n=== SIMULASI SELESAI ===")