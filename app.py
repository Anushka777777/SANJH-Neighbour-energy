import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="SANJH | Neighbourhood Energy", page_icon="⚡", layout="wide")

st.title("⚡ SANJH — Neighbourhood Energy Flexibility")
st.caption("A simple simulation of solar generation, evening demand, shared battery storage and smart load management.")

with st.sidebar:
    st.header("Simulation controls")
    battery_capacity = st.slider("Battery capacity (kWh)", 20, 200, 120, 10)
    max_power = st.slider("Battery power limit (kW)", 5, 100, 50, 5)
    starting_soc = st.slider("Starting battery charge (%)", 0, 100, 50, 5)
    demand_scale = st.slider("Neighbourhood demand (%)", 60, 150, 100, 5)
    solar_scale = st.slider("Solar generation (%)", 0, 150, 100, 5)
    shiftable_share = st.slider("Flexible evening load (%)", 0, 30, 12, 1)
    participation = st.slider("Household participation (%)", 0, 100, 70, 5)
    run = st.button("▶ Run simulation", type="primary", use_container_width=True)

# Illustrative 24-hour profile (kW), not measured field data.
hours = np.arange(24)
base_demand = np.array([30,25,22,20,22,30,40,50,55,50,45,40,
                        38,40,45,50,60,75,90,95,100,85,65,45], dtype=float)
base_solar = np.array([0,0,0,0,0,5,15,30,45,55,65,70,
                       75,70,60,45,25,10,0,0,0,0,0,0], dtype=float)
demand = base_demand * demand_scale / 100
solar = base_solar * solar_scale / 100

# Flexible demand response: shift a participating share of load from 18:00–22:00
adjusted_demand = demand.copy()
flex_fraction = shiftable_share / 100 * participation / 100
for h in range(18, 22):
    shifted = demand[h] * flex_fraction
    adjusted_demand[h] -= shifted
    # Shift the energy to earlier solar hours, spread over 12:00–16:00.
    adjusted_demand[12:17] += shifted / 5

# Hourly battery model. 90% round-trip efficiency represented as sqrt(0.90)
# charge/discharge efficiency; 1-hour steps; power limit applies in kW.
eta = np.sqrt(0.90)
soc = battery_capacity * starting_soc / 100
soc_series, grid_without, grid_with, unserved = [], [], [], []
charge_series, discharge_series = [], []
for h in hours:
    net = adjusted_demand[h] - solar[h]
    charge = discharge = 0.0
    if net < 0:
        available_surplus = -net
        charge = min(available_surplus, max_power, (battery_capacity - soc) / eta)
        soc += charge * eta
        grid = 0.0
    else:
        discharge = min(net, max_power, soc * eta)
        soc -= discharge / eta
        grid = max(0.0, net - discharge)
    soc = float(np.clip(soc, 0, battery_capacity))
    soc_series.append(soc)
    grid_without.append(max(0.0, adjusted_demand[h] - solar[h]))
    grid_with.append(grid)
    unserved.append(max(0.0, grid - max_power * 2))  # illustrative residual shortage proxy
    charge_series.append(charge)
    discharge_series.append(discharge)

results = pd.DataFrame({
    "Hour": hours, "Demand after response (kW)": adjusted_demand,
    "Solar (kW)": solar, "Grid import without battery (kW)": grid_without,
    "Grid import with battery (kW)": grid_with,
    "Battery charge (kW)": charge_series,
    "Battery discharge (kW)": discharge_series,
    "Battery state (kWh)": soc_series
})

baseline_evening = sum(grid_without[18:23])
managed_evening = sum(grid_with[18:23])
reduction = 0 if baseline_evening == 0 else (baseline_evening-managed_evening)/baseline_evening*100
solar_energy = float(solar.sum())
shifted_energy = float((demand-adjusted_demand).clip(min=0).sum())

c1,c2,c3,c4 = st.columns(4)
c1.metric("Battery at end of day", f"{soc_series[-1]:.1f} kWh", f"{soc_series[-1]/battery_capacity*100:.0f}% of capacity")
c2.metric("Evening grid import", f"{managed_evening:.1f} kWh", f"{reduction:.1f}% lower vs no battery" if baseline_evening else "No evening import")
c3.metric("Solar generated", f"{solar_energy:.1f} kWh")
c4.metric("Load shifted", f"{shifted_energy:.1f} kWh")

st.subheader("24-hour energy profile")
fig, ax = plt.subplots(figsize=(11,4.5))
ax.plot(hours, demand, marker="o", label="Household demand")
ax.plot(hours, adjusted_demand, marker=".", label="Demand after response")
ax.plot(hours, solar, marker="o", label="Solar generation")
ax.plot(hours, grid_with, marker=".", label="Grid import with battery")
ax.set_xlabel("Hour of day")
ax.set_ylabel("Power (kW)")
ax.set_xticks(range(0,24,2))
ax.grid(alpha=.25)
ax.legend(ncol=2)
st.pyplot(fig)
plt.close(fig)

left, right = st.columns(2)
with left:
    st.subheader("Battery state of charge")
    fig2, ax2 = plt.subplots(figsize=(6,3.5))
    ax2.plot(hours, soc_series, marker="o")
    ax2.axhline(battery_capacity, linestyle="--", alpha=.6, label="Capacity")
    ax2.set_xlabel("Hour")
    ax2.set_ylabel("Stored energy (kWh)")
    ax2.set_xticks(range(0,24,3))
    ax2.grid(alpha=.25)
    ax2.legend()
    st.pyplot(fig2)
    plt.close(fig2)
with right:
    st.subheader("Evening import comparison")
    fig3, ax3 = plt.subplots(figsize=(6,3.5))
    ax3.bar(["Without battery", "With SANJH"], [baseline_evening, managed_evening])
    ax3.set_ylabel("Energy imported, 18:00–22:00 (kWh)")
    ax3.grid(axis="y", alpha=.25)
    st.pyplot(fig3)
    plt.close(fig3)

st.subheader("Hourly simulation data")
st.dataframe(results.round(2), use_container_width=True, hide_index=True)
csv = results.to_csv(index=False).encode("utf-8")
st.download_button("⬇ Download simulation data (CSV)", csv, "sanjh_simulation_results.csv", "text/csv")

st.info("Prototype note: this is an educational, synthetic 24-hour model. It does not connect to a real feeder, smart meter, relay or battery. Grid import is shown as the residual demand after solar and battery dispatch; a real deployment needs validated load data, battery constraints, protection logic and field testing.")
