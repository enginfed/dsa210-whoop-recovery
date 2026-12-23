# What Drives My Recovery? A Personal WHOOP Data Study

**DSA 210 – Introduction to Data Science · Sabancı University · Fall 2026**
Engin Veli Fedaioğlu

> 134 days of my own WHOOP data (12 Aug – 23 Dec 2026): sleep, heart-rate variability, training and a daily habit journal.
> **Question:** *which of my daily behaviours actually move my next-morning recovery score?*

📄 **[Read the 4-page report (PDF)](reports/report.pdf)** · 📓 [EDA](notebooks/01_eda.ipynb) · 📓 [Hypothesis tests](notebooks/02_hypothesis_tests.ipynb) · 📓 [Machine learning](notebooks/03_machine_learning.ipynb)

---

## TL;DR: 5 findings

| | Finding | Evidence |
|---|---|---|
| 😴 | **Sleeping ≥ 7 h is worth about +16 recovery points** | Mann–Whitney p < 0.001, Cohen's d = 0.83 |
| 🌙 | **Falling asleep after 03:00 costs about 14 points** | Mann–Whitney p < 0.001 |
| 🏋️ | **A training day lowers next-morning recovery by about 11 points** | Mann–Whitney p = 0.023 |
| 📉 | **Recovery dropped about 11 points in Nov–Dec** although sleep duration stayed the same; HRV fell about 13 ms and resting HR rose about 4 bpm | Mann–Whitney p = 0.018 |
| 🍳 | **No single journal habit has a reliable effect** once 21 tests are corrected for multiple testing | best BH q = 0.29 |

And for prediction: **tomorrow's recovery is mostly decided tonight**. Evening information alone cannot beat the average, but adding the coming night's sleep reduces the error (MAE 17.8 → 16.5) and lifts green-day classification to ROC AUC 0.68.

---

## 1. Data

All data is my own, exported from the WHOOP app on 23 Dec 2026.

| File | Rows | One row = |
|---|---|---|
| [`data/physiological_cycles.csv`](data/physiological_cycles.csv) | 134 | one day: recovery %, resting HR, HRV, skin temp, SpO₂, strain, sleep summary |
| [`data/sleeps.csv`](data/sleeps.csv) | 142 | one sleep or nap: light / deep / REM minutes, efficiency, consistency |
| [`data/workouts.csv`](data/workouts.csv) | 65 | one workout: activity, strain, HR zones (walking, gym, padel, swimming, rowing) |
| [`data/journal_entries.csv`](data/journal_entries.csv) | 3,194 | one yes/no answer to a daily journal question (caffeine, protein, screens in bed, …) |
| [`data/processed/daily.csv`](data/processed/daily.csv) | 134 | **one tidy row per day**, built by [`src/prepare_data.py`](src/prepare_data.py) |

**How the days are linked.** A WHOOP *cycle* starts when I fall asleep. Each day's behaviours (strain, workouts, journal) are paired with the **next** cycle's recovery (`next_recovery`), so cause comes before effect in time.

**Privacy.** A few personal journal questions were removed before upload and are not part of the analysis.

**Data quality.** Physiological data is complete (1 missing day). The journal was filled on only 70 of 134 days, so journal results rest on smaller samples and are not imputed.

## 2. Exploratory analysis

![Recovery timeline](figures/01_recovery_timeline.png)

* Mean recovery is 60 % (median 62 %). The distribution is left-skewed with 3 IQR outliers at 1 %, which are real sick or no-sleep days and were kept.
* The 7-day average **falls from about 65 % (Aug–Oct) to about 54 % (Nov–Dec)**.
* Strongest correlates (Spearman ρ): hours asleep **+0.47**, bedtime **−0.33**, REM minutes +0.28, respiratory rate −0.21. HRV (+0.85) and resting HR (−0.63) are inputs of the score itself.

![Sleep vs recovery](figures/07_sleep_scatter.png)

## 3. Hypothesis tests

All tests are two-sided at α = 0.05. Because recovery is skewed and bounded, the main test is **Mann–Whitney U**, with Welch's t as a check (both agree in every case).

![Hypothesis tests](figures/08_hypothesis_tests.png)

| # | H₀ | Test | Result | Decision |
|---|---|---|---|---|
| H1 | Recovery is the same after ≥ 7 h and < 7 h sleep | Mann–Whitney | 69.5 vs 53.0, p < 0.001 | **reject** |
| H2 | Recovery is the same whether I fall asleep before or after 03:00 | Mann–Whitney | 68.3 vs 54.0, p < 0.001 | **reject** |
| H3 | Next-morning recovery is the same after training and rest days | Mann–Whitney | 51.0 vs 62.1, p = 0.023 | **reject** |
| H4a | All 7 weekdays have the same recovery | Kruskal–Wallis | H = 8.65, p = 0.19 | fail to reject |
| H4b | Weekend = weekday | Mann–Whitney | 67.2 vs 57.8, p = 0.018 | reject (exploratory) |
| H5 | Aug–Oct = Nov–Dec | Mann–Whitney | 64.8 vs 53.9, p = 0.018 | **reject** |
| H6 | "≥ 7 h sleep" and "green recovery" are independent | χ², df = 1 | χ² = 10.8, p = 0.001 | **reject** |
| H7 | Each of 21 journal habits leaves next-morning recovery unchanged | Mann–Whitney + Bonferroni / BH | smallest q = 0.29 | fail to reject (all) |

**χ² in plain words:** after ≥ 7 h of sleep, 60 % of mornings were green; after < 7 h, only 32 %.

**Journal habits.** Protein and anti-inflammatory days look better before correction (p = 0.014, 0.033), but with 21 tests about one false positive is expected by chance (P = 0.66). They are **leads for future data collection, not findings**.

![Journal habits](figures/09_journal_habits.png)

## 4. Machine learning

Target: next-morning recovery. Validation: **5-fold expanding-window time-series CV** (always train on the past, test on the future).

![Model comparison](figures/10_model_comparison.png)

| Features | Best model | MAE | R² | Green-day ROC AUC |
|---|---|---|---|---|
| Baseline (training mean) | – | 17.8 | −0.04 | 0.50 |
| A · evening only | Ridge | 18.1 | −0.07 | 0.58 |
| **B · + tonight's sleep** | **Random forest** | **16.5** | **0.15** | **0.68** |

![Feature importance](figures/11_feature_importance.png)

The most important predictors are **hours asleep tonight**, **respiratory rate tonight** (which rises when I'm getting sick) and **day strain**.

## 5. Conclusions & limitations

**What I'll change:** aim for 7 h or more of sleep and fall asleep before 03:00. These are the two levers with large, significant effects that are under my control. On days after hard training, expect lower recovery instead of worrying about it.

**Limitations:** one person, about 4 months, observational data (association, not causation). The journal covers only half of the days. WHOOP's recovery algorithm is proprietary and partly built from HRV/RHR. The Nov–Dec drop coincides with exam season and an illness, but the data cannot separate these causes.

## Repository structure

```
├── data/
│   ├── *.csv                   # raw WHOOP export (privacy-filtered journal)
│   └── processed/daily.csv     # one row per day (built by src/prepare_data.py)
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_hypothesis_tests.ipynb
│   └── 03_machine_learning.ipynb
├── figures/                    # all plots used here
├── reports/report.pdf          # short written report
├── src/prepare_data.py, style.py
└── requirements.txt
```

**Reproduce:** `pip install -r requirements.txt` → `python src/prepare_data.py` → run the notebooks in order.

