"""Exploratory data analysis of Pakistan energy, electricity and CO2 data.

Run from the project folder:  python eda.py
Prints the results and saves the charts to images/.
"""
import matplotlib
matplotlib.use("Agg")


# Exploratory Data Analysis: Pakistan's Energy, Electricity and CO2 (1985-2025)
# 1. Questions asked before the analysis

from pathlib import Path
import numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
pd.set_option("display.width", 200); pd.set_option("display.max_columns", None)
from scipy import stats

ROOT = Path(__file__).resolve().parent
IMG = ROOT / "images"; IMG.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid")
BLUE, ORANGE, AQUA, YELLOW, PINK, GREEN, VIOLET, RED = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"

def save(name):
    plt.tight_layout(); plt.savefig(IMG / name, dpi=150, bbox_inches="tight"); plt.close("all")

df = pd.read_csv(ROOT / "data" / "pakistan_energy_co2.csv")

# 2. Data structure and types

print("Rows, columns:", df.shape, "| years:", df.year.min(), "-", df.year.max())
print(pd.DataFrame({"type": df.dtypes, "non_null": df.count(), "missing_%": (df.isna().mean()*100).round(1),
              "unique": df.nunique()}))

print(df.describe().T.round(2))

# 3. Data quality checks
# 3.1 Missing values

plt.figure(figsize=(12, 6))
sns.heatmap(df.set_index("year").isna().T, cmap=["#e8eef7", RED], cbar=False, linewidths=.3)
plt.title("Missing data by variable and year (red = missing)", loc="left", fontweight="bold")
plt.xlabel("")
save("01_missing_data.png")

# 3.2 Duplicates, impossible values and internal consistency

print("Duplicate years:", df.year.duplicated().sum())
print("Gaps in years:", sorted(set(range(df.year.min(), df.year.max()+1)) - set(df.year)))
print("Negative values:", int((df.drop(columns=['net_elec_imports']).select_dtypes('number') < 0).sum().sum()))

sources = ["coal", "gas", "oil", "hydro", "nuclear", "solar", "wind", "biofuel"]
full = df.dropna(subset=[f"{s}_electricity" for s in sources] + ["electricity_generation"])
gap = (full[[f"{s}_electricity" for s in sources]].sum(axis=1) - full.electricity_generation).abs()
print(f"Electricity sources vs reported total: {len(full)} years checked, largest gap {gap.max():.2f} TWh")

co2_parts = df[["coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2"]].sum(axis=1, min_count=1)
rel = ((co2_parts - df.co2).abs() / df.co2 * 100)
print(f"CO2 parts vs total: largest gap {rel.max():.2f}%")

# 4. Trends and patterns

base = df.set_index("year").loc[1990:2024]
cols = {"population": "Population", "primary_energy_consumption": "Primary energy",
        "electricity_generation": "Electricity", "co2": "CO2"}
idx = base[list(cols)] / base[list(cols)].iloc[0] * 100
ax = idx.rename(columns=cols).plot(figsize=(11, 5.5), lw=2.4, color=[BLUE, ORANGE, AQUA, VIOLET])
ax.set_title("Electricity has grown much faster than population", loc="left", fontweight="bold")
ax.set_ylabel("Index, 1990 = 100"); ax.set_xlabel("")
save("02_growth_index.png")
print(idx.iloc[-1].round(0))

mix = df[df.year >= 2000].set_index("year")[[f"{s}_electricity" for s in sources]]
mix.columns = [s.title() for s in sources]
ax = mix.plot.area(figsize=(11, 5.5), color=[BLUE, ORANGE, AQUA, YELLOW, PINK, GREEN, VIOLET, RED], lw=.5)
ax.set_title("Pakistan's electricity mix, 2000-2025", loc="left", fontweight="bold")
ax.set_ylabel("TWh"); ax.set_xlabel(""); ax.set_xlim(2000, 2025); ax.set_ylim(0, mix.sum(axis=1).max()*1.25)
ax.legend(ncols=4, loc="upper left", frameon=False)
save("03_electricity_mix.png")
shares = mix.div(mix.sum(axis=1), axis=0)*100
print(shares.loc[[2000, 2010, 2017, 2025]].round(1))

fig, axes = plt.subplots(1, 3, figsize=(13, 4))
for ax, (col, label, color) in zip(axes, [("co2_per_capita", "CO2 per person (t)", VIOLET),
        ("energy_per_capita", "Energy per person (kWh)", ORANGE), ("per_capita_electricity", "Electricity per person (kWh)", AQUA)]):
    s = df.dropna(subset=[col]); ax.plot(s.year, s[col], color=color, lw=2.2); ax.set_title(label, loc="left"); ax.set_ylim(0)
save("04_per_person.png")

# 5. Anomalies

def robust_z(s):
    mad = (s - s.median()).abs().median()
    return 0.6745 * (s - s.median()) / mad

levels = df.set_index("year")
change = levels[["primary_energy_consumption", "electricity_generation", "co2", "coal_co2", "oil_co2", "gas_co2", "solar_electricity"]]
change = change.where(change > 0).pct_change(fill_method=None) * 100
change = change.drop(columns="solar_electricity")
solar_added = levels.solar_electricity.diff().dropna()
z = change.apply(robust_z)
flags = (z.stack().rename("robust_z").to_frame().join(change.stack().rename("change")).query("abs(robust_z) > 3.5"))
flags.index.names = ["year", "variable"]
print(flags.round(1))

fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
s = change.co2.dropna()
axes[0].bar(s.index, s, color=np.where(z.co2.reindex(s.index).abs() > 3.5, RED, "#b8b8b8"))
axes[0].set_title("Annual change in CO2, %  (red = anomaly)", loc="left", fontweight="bold")
axes[0].axhline(0, color="black", lw=.8)
axes[1].bar(solar_added.index, solar_added, color=np.where(solar_added.index >= 2024, RED, "#b8b8b8"))
axes[1].set_title("Solar electricity added each year, TWh  (red = sharp break, 2024-25)", loc="left", fontweight="bold")
save("05_anomalies.png")

# 6. Distributions and relationships

growth = levels[["gdp", "population", "primary_energy_consumption", "electricity_generation", "co2"]].pct_change(fill_method=None)*100
growth.columns = ["GDP", "Population", "Energy", "Electricity", "CO2"]
fig, axes = plt.subplots(1, 4, figsize=(14, 3.6))
for ax, col in zip(axes, ["GDP", "Energy", "Electricity", "CO2"]):
    sns.histplot(growth[col].dropna(), kde=True, ax=ax, color=BLUE); ax.set_title(f"{col}: annual growth %"); ax.set_xlabel("")
save("06_distributions.png")

lv = levels[["gdp", "population", "primary_energy_consumption", "electricity_generation", "co2"]]
lv.columns = growth.columns
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, data, title in [(axes[0], lv, "Levels (inflated by trend)"), (axes[1], growth, "Annual changes")]:
    sns.heatmap(data.corr(), annot=True, fmt=".2f", vmin=-1, vmax=1, cmap="RdBu_r", ax=ax, square=True, cbar=False)
    ax.set_title(title, loc="left", fontweight="bold")
save("07_correlations.png")

# 7. Hypothesis tests

pair = growth[["GDP", "CO2"]].dropna()
for col in pair:
    print(f"Shapiro-Wilk {col}: p = {stats.shapiro(pair[col]).pvalue:.3f}")
print("Lag-1 autocorrelation:", {c: round(pair[c].autocorr(), 2) for c in pair})

h1 = stats.spearmanr(pair.GDP, pair.CO2)
coal = shares["Coal"]
h2 = stats.mannwhitneyu(coal.loc[2017:2025], coal.loc[2000:2016], alternative="greater")
early, late = growth.CO2.loc[1986:2004].dropna(), growth.CO2.loc[2005:2024].dropna()
h3 = stats.mannwhitneyu(early, late)

results = pd.DataFrame([
    ["H1 GDP vs CO2 growth", "Spearman", f"rho = {h1.statistic:.2f}", h1.pvalue],
    ["H2 coal share higher 2017-25", "Mann-Whitney U", f"median {coal.loc[2000:2016].median():.1f}% -> {coal.loc[2017:2025].median():.1f}%", h2.pvalue],
    ["H3 CO2 growth changed", "Mann-Whitney U", f"median {early.median():.1f}% -> {late.median():.1f}%", h3.pvalue],
], columns=["hypothesis", "test", "effect", "p_value"])
order = results.p_value.sort_values().index
adj = np.maximum.accumulate([min(1, results.p_value[i]*(len(order)-k)) for k, i in enumerate(order)])
results.loc[order, "p_holm"] = adj
results["supported"] = results.p_holm < 0.05
results.to_csv(ROOT / "data" / "hypothesis_results.csv", index=False)
print(results.round(5))

fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
sns.regplot(data=pair, x="GDP", y="CO2", ax=axes[0], color=BLUE); axes[0].set_title("H1: GDP vs CO2 growth (%)", loc="left")
sns.boxplot(data=pd.DataFrame({"period": np.where(coal.index < 2017, "2000-16", "2017-25"), "share": coal.values}), x="period", y="share", ax=axes[1], color=ORANGE)
axes[1].set_title("H2: coal share of electricity (%)", loc="left"); axes[1].set_xlabel("")
sns.boxplot(data=pd.DataFrame({"period": ["1986-2004"]*len(early) + ["2005-24"]*len(late), "g": pd.concat([early, late]).values}), x="period", y="g", ax=axes[2], color=AQUA)
axes[2].set_title("H3: annual CO2 growth (%)", loc="left"); axes[2].set_xlabel("")
save("08_hypotheses.png")

# 8. Issues to address in further analysis
