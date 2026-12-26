<div align="center">

# 🇵🇰 Exploratory Data Analysis: Pakistan's Energy, Electricity and CO₂

**CodeAlpha Data Analytics Internship · EDA task**

![Python](https://img.shields.io/badge/Python-3.10%2B-257de0) ![pandas](https://img.shields.io/badge/pandas-analysis-6a4ce2) ![SciPy](https://img.shields.io/badge/SciPy-hypothesis%20tests-f47230) ![Jupyter](https://img.shields.io/badge/Jupyter-notebook-00b894)

</div>

41 years (1985–2025) of national data for Pakistan. Full analysis with outputs:
**[notebooks/pakistan_eda.ipynb](notebooks/pakistan_eda.ipynb)**

## ❓ Questions and answers

| Question | Answer |
|---|---|
| How fast has demand grown? | 1990–2024: population ×2.2, primary energy ×2.9, CO₂ ×3.1, electricity ×3.8 |
| How has electricity changed? | Coal went from 0.4% (2000) to 14.8% (2025); solar reached 18.8%; oil fell from 40.5% to 9.2% |
| Any anomalies? | CO₂ jumped 22% in 2016 and fell 16% in 2022; solar additions broke sharply upward in 2024–25 |
| Does CO₂ follow GDP year to year? | Weakly, and not significantly in this sample |
| Data problems? | Uneven coverage, missing recent values, trended series, small sample |

## 🧪 Hypothesis tests (Holm-corrected, α = 0.05)

| Hypothesis | Effect | Adjusted p | Result |
|---|---|---|---|
| H1: GDP growth moves with CO₂ growth (Spearman) | ρ = 0.27 | 0.100 | Not supported |
| H2: Coal share higher in 2017–25 than 2000–16 (Mann-Whitney) | median 0.1% → 15.4% | < 0.001 | Supported, descriptive only (split chosen after viewing data) |
| H3: CO₂ growth differs, 1986–2004 vs 2005–24 (Mann-Whitney) | median 4.9% → 1.2% | 0.095 | Not supported |

"Not supported" means the data is not strong enough to show an effect, not that none exists.

## 📊 Charts

![Electricity mix](images/03_electricity_mix.png)
![Growth](images/02_growth_index.png)

| | |
|---|---|
| ![](images/01_missing_data.png) | ![](images/04_per_person.png) |
| ![](images/05_anomalies.png) | ![](images/06_distributions.png) |
| ![](images/07_correlations.png) | ![](images/08_hypotheses.png) |

## 🔍 Data checks

No duplicate years, gaps or negative values. Electricity sources add up to the reported total,
and CO₂ components add up to total CO₂.

**To handle before modelling:** GDP ends in 2022; source-level coal, gas, oil and biofuel data starts
in 2000; some 2025 values are missing; levels are strongly trended, so use annual changes or
time-series methods.

## 🚀 Run it

```bash
pip install -r requirements.txt
python eda.py                                # script version
jupyter notebook notebooks/pakistan_eda.ipynb  # notebook version
```

## ⚠️ Limitations

National annual totals only. Results show associations, not causes. CO₂ covers fossil fuels and industry.

## 📄 Data

[Our World in Data energy](https://github.com/owid/energy-data) and [CO₂](https://github.com/owid/co2-data)
datasets, CC BY 4.0, filtered to Pakistan and selected columns. Underlying sources are listed in those repositories.

## 👩‍💻 Author

**Zobia Riaz** · [GitHub](https://github.com/Zobia-Riaz)
