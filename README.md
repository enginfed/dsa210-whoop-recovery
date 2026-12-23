# What Drives My Recovery? A Personal WHOOP Data Study

**DSA 210 – Introduction to Data Science · Sabancı University · Fall 2026**
Author: Engin Veli Fedaioğlu

## Motivation

Since mid-August 2026 I have worn a WHOOP strap 24/7. Every morning it gives me a **Recovery score (0–100%)** built from heart rate variability (HRV), resting heart rate and sleep. This project asks a simple, personal question:

> **Which of my daily habits and behaviours actually move my next-day recovery?**

## Data

All data belongs to me and was exported from the WHOOP app on 23 December 2026.

| File | Rows | What one row is |
|---|---|---|
| `data/physiological_cycles.csv` | 134 | One day (cycle): recovery %, resting HR, HRV, skin temp, SpO₂, day strain, calories, sleep summary |
| `data/sleeps.csv` | 142 | One sleep or nap: stages (light / deep / REM), efficiency, consistency, sleep debt |
| `data/workouts.csv` | 65 | One workout: activity type, strain, HR zones, calories |
| `data/journal_entries.csv` | ~3,260 | One yes/no answer to a daily journal question (caffeine, screens in bed, protein, family time, …) |

**Period:** 12 Aug 2026 – 23 Dec 2026 (~130 days).

**Privacy:** a few personal journal questions were removed from `journal_entries.csv` before upload. They are not part of the analysis.

## Planned Analysis

1. **EDA** – distributions, outliers (IQR rule), missing days, weekly patterns of recovery, HRV and sleep.
2. **Correlations** – Pearson / Spearman between sleep metrics, strain and next-day recovery.
3. **Hypothesis tests** – e.g. *Is recovery lower after days with caffeine / screen time in bed?* (Welch t-test or Mann–Whitney U), *Does recovery differ across weekdays?* (ANOVA / Kruskal–Wallis), journal habits vs. "green" recovery days (chi-square).
4. **Modelling** – a simple model to predict next-day recovery from sleep, strain and habits.

## Repository Structure

```
├── data/          # WHOOP export (cleaned)
└── README.md
```

*Work in progress – notebooks and findings will be added as the analysis develops.*
