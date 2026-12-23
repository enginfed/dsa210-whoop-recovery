# How Did School Affect My Body? A Personal WHOOP Data Study

DSA 210 Introduction to Data Science, Sabancı University, Fall 2026
Engin Veli Fedaioğlu

I have been wearing a WHOOP band since August 2026. I wear it 24/7 and only take it off for about 5-10 minutes a day to clean and disinfect it. In this project I use 134 days of my own WHOOP data (12 Aug - 23 Dec 2026) to see how my body changed when school started and during the exam period, and which daily behaviours are related to my recovery score.

- Report: [reports/report.pdf](reports/report.pdf)
- Notebooks: [01_eda](notebooks/01_eda.ipynb), [02_hypothesis_tests](notebooks/02_hypothesis_tests.ipynb), [03_machine_learning](notebooks/03_machine_learning.ipynb)

## The four periods

| Period | Dates | Days |
|---|---|---|
| Summer | 12 Aug - 27 Sep | 47 |
| Early semester | 28 Sep - 31 Oct (classes started on 28 Sep) | 34 |
| Exam period | 1 Nov - 14 Dec (first and second midterms) | 44 |
| Flu | 15 Dec - 23 Dec (I had influenza; the second midterms ended on 21 Dec) | 9 |

The flu days are kept separate, so that the effect of exams is not mixed with the effect of being sick.

![Recovery over time](figures/01_recovery_timeline.png)

## Summary of results

- Starting school did not change my recovery. The first five weeks of the semester (65.4%) were the same as summer (64.4%).
- The exam period did. Recovery went down by about 11 points (65.4% -> 54.4%), and I had 11 red days compared to 2 before. This is without the flu days.
- My body showed signs of stress in the exam period: HRV went down by about 12.5 ms and resting heart rate went up by about 4 bpm. I slept the same number of hours and trained less, so this is not explained by sleeping less or exercising more.
- My habits changed: I fell asleep about 45 minutes later and filled the WHOOP journal on only 34% of days (81% in summer).
- When I got influenza on 15 Dec, my recovery dropped to 1% for two days and HRV and resting heart rate got even worse than in the exam period.
- Sleeping at least 7 hours was related to about 16 points higher recovery, in every period including exams and the flu.

![Periods](figures/08_hypothesis_tests.png)

## Data

All data is my own and was exported from the WHOOP app on 23 Dec 2026.

| File | Rows | Description |
|---|---|---|
| data/physiological_cycles.csv | 134 | one row per day: recovery, resting HR, HRV, skin temp, SpO2, strain, calories burned, sleep |
| data/sleeps.csv | 142 | one row per sleep or nap: sleep stages, efficiency, consistency |
| data/workouts.csv | 65 | one row per workout: activity, strain, HR zones |
| data/journal_entries.csv | 3194 | yes/no answers to daily journal questions |
| data/processed/daily.csv | 134 | merged daily table made by src/prepare_data.py |

A WHOOP cycle starts when I fall asleep. Each day's behaviours (strain, calories, workouts, journal) are matched with the recovery of the next cycle (`next_recovery`). Some personal journal questions were removed before uploading. Because I wear the band 24/7 (only 5-10 minutes off per day for cleaning), the physiological data is almost complete: only 1 missing day.

## Exploratory data analysis

- Mean recovery is 60% (median 62%), left-skewed, with 3 outliers at 1% (4 Nov: very little sleep, 15-16 Dec: influenza), kept because they are real.
- I burn about 2300 kcal on a normal day (median 2297), up to almost 4000 kcal on days with long workouts.
- Spearman correlations with recovery: hours asleep 0.47, bedtime -0.33, REM sleep 0.28, respiratory rate -0.21. HRV and resting HR are part of how WHOOP calculates recovery, so their high correlation is expected.
- Training days and days with more calories burned are followed by lower next-morning recovery (rho about -0.2).

![Sleep vs recovery](figures/07_sleep_scatter.png)

## Hypothesis tests

All tests are two-sided with alpha = 0.05. The flu days are not used in H2, H3 and H4. The 95% confidence intervals are bootstrap intervals for the difference in means. Recovery is not normally distributed, so I used Mann-Whitney U as the main test (Welch's t-test as a check).

| | Question | Test | Result (difference, 95% CI) | Decision |
|---|---|---|---|---|
| H1 | Did starting school lower my recovery? (summer vs early semester) | Mann-Whitney | 64.4 vs 65.4, diff +1.0 [-7.1, 9.0], p = 0.79 | fail to reject |
| H2 | Did the exam period lower my recovery? (early semester vs exam period) | Mann-Whitney | 65.4 vs 54.4, diff -11.0 [-20.0, -1.6], p = 0.047 | reject |
| H3 | Did HRV and resting HR change in the exam period? (Bonferroni, alpha/2) | Mann-Whitney | HRV -12.5 ms [-17.2, -7.5], RHR +4.0 bpm [2.4, 5.6], both p < 0.001 | reject |
| H4 | Is filling the journal independent of the period? | chi-square, df = 2 | chi2 = 22.0, p < 0.001 | reject |
| H5 | Is recovery the same after >= 7 h and < 7 h of sleep? | Mann-Whitney | 69.5 vs 53.0, diff +16.5 [10.1, 23.2], p < 0.001 | reject |

Robustness check: I chose 1 Nov as the start of the exam period after looking at the data, so I also tried 25 Oct, 8 Nov and 15 Nov (my DSA 210 midterm was on 15 Nov). For every start date recovery is 11-12 points lower (p between 0.012 and 0.047), HRV is 12-15 ms lower and resting HR is 4-5 bpm higher (p < 0.001), and hours asleep do not change. So the result does not depend on the exact date.

For H4, I filled the journal on 81% of days in summer, 44% in the early semester and 34% in the exam period. Because of this, the journal has almost no data from the exam period and is not used for the main conclusions.

![Journal by period](figures/13_journal_by_period.png)

For H5, the effect of sleep is there in every period:

| | < 7 h sleep | >= 7 h sleep |
|---|---|---|
| Summer | 58.7 | 71.1 |
| Early semester | 57.8 | 72.9 |
| Exam period | 45.9 | 66.7 |
| Flu | 45.4 | 59.2 |

Extra checks (in notebook 02): training days are followed by about 11 points lower recovery (p = 0.023), there is no difference between weekdays, and none of the 21 journal habits is significant after multiple testing correction.

## Machine learning

Target: next-morning recovery. I used 5-fold time-series cross-validation, so the model is always trained on earlier days and tested on later days.

- Feature set A: things known in the evening (today's recovery, HRV, RHR, sleep last night, strain, calories burned, training, naps, weekend, exam period yes/no, flu yes/no)
- Feature set B: A + the sleep of the coming night

![Model comparison](figures/10_model_comparison.png)

| Features | Model | MAE | R2 | ROC AUC (green day) |
|---|---|---|---|---|
| baseline (mean) | - | 17.8 | -0.04 | 0.50 |
| A | ridge / logistic | 17.7 | 0.00 | 0.59 |
| B | random forest | 16.5 | 0.16 | 0.67 |

With only evening information the models are about as good as the mean. Adding the coming night's sleep helps a bit. The most important features were hours asleep, calories burned and respiratory rate. Knowing that it is the exam period or that I had the flu did not help much, because these are already visible in HRV, resting HR and respiratory rate.

![Feature importance](figures/11_feature_importance.png)

## Conclusion and limitations

Starting school did not change my recovery, but the exam period did: my HRV went down, my resting heart rate went up and my recovery dropped, even though I slept the same amount and exercised less. The flu days were not included in this comparison, so this looks like stress from exams. The flu at the end made everything worse. The one thing that helped in every period was sleeping at least 7 hours.

Limitations: data from one person over about 4 months; observational data (no causal conclusions); the periods are also different seasons (shorter and colder days in Nov-Dec, and my skin temperature rose slowly from 33.4 °C in summer to 34.1 °C in the exam period), so part of the HRV and resting HR change could be seasonal and not only because of exams; the exam period start date was chosen after seeing the data (checked with the robustness test); the flu period is short (9 days) and overlaps with the end of the second midterms; the journal was mostly empty during exams; and the WHOOP recovery algorithm is not public.

## Repository structure

```
data/                 raw WHOOP export and processed/daily.csv
notebooks/            01_eda, 02_hypothesis_tests, 03_machine_learning
figures/              plots
reports/report.pdf    report
src/                  prepare_data.py, style.py
requirements.txt
```

To run: `pip install -r requirements.txt`, then `python src/prepare_data.py`, then run the notebooks in order.
