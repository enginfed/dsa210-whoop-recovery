# How Did School Affect My Body? A Personal WHOOP Data Study

DSA 210 Introduction to Data Science, Sabancı University, Fall 2026
Engin Veli Fedaioğlu

**Main finding: I found no clear change in my recovery when school started, but during the exam period it was about 11 points lower. My HRV was also lower and my resting heart rate higher, even though I slept about the same number of hours.**

![Periods](figures/08_hypothesis_tests.png)

| | Summer | Early semester | Exam period | Flu |
|---|---|---|---|---|
| Dates | 12 Aug - 27 Sep | 28 Sep - 31 Oct | 1 Nov - 14 Dec | 15 - 23 Dec |
| Mean recovery | 64% | 65% | 54% | 52% |
| Red days (recovery <= 33%) | 3 of 46 | 2 of 34 | 11 of 44 | 2 of 9 |

Report: [reports/report.pdf](reports/report.pdf) | Notebooks: [01_eda](notebooks/01_eda.ipynb), [02_hypothesis_tests](notebooks/02_hypothesis_tests.ipynb), [03_machine_learning](notebooks/03_machine_learning.ipynb), [04_causal_inference](notebooks/04_causal_inference.ipynb)

## Summary of results

1. **No clear change when school started.** Recovery in the first five weeks of the semester was similar to summer (65% vs 64%, p = 0.79). The confidence interval is wide (-7 to +9 points), so a small change is still possible.
2. **Worse numbers in the exam period.** Recovery was about 11 points lower (p = 0.047), HRV was 12.5 ms lower and resting heart rate was 4 bpm higher (both p < 0.001). I slept about the same number of hours, trained less and walked about the same (phone steps). Exam stress is a possible reason, but the season also changed, so I cannot say that exams caused it. The flu days are not included in this comparison.
3. **My habits changed too.** I fell asleep about 45 minutes later and filled the WHOOP journal on only 34% of days (81% in summer). When I got influenza on 15 Dec, recovery dropped to 1% for two days.
4. **Longer sleep goes with better recovery in every period.** After at least 7 hours of sleep my recovery was about 16 points higher on average, and the difference is there during exams and the flu too.
5. **A part of the sleep difference comes from other things.** When I compare similar nights with each other, the difference gets smaller: about 11-15 points, and 4-8 points if bedtime is also taken into account.

## About the data

I have been wearing a WHOOP band since August 2026. I wear it 24/7 and only take it off for about 5-10 minutes a day to clean and disinfect it. In this project I use 134 days of my own WHOOP data (12 Aug - 23 Dec 2026), together with the daily step counts from my iPhone (I changed phones on 25 Oct; on each day the larger total of the two phones is used, so steps are not counted twice). Classes started on 28 Sep, the first and second midterms were in Nov-Dec (the second midterms ended on 21 Dec), and I had influenza from 15 Dec. The flu days are kept as a separate period, so that the exam period is not mixed with being sick.

![Recovery over time](figures/01_recovery_timeline.png)

## Data files

All data is my own and was exported from the WHOOP app on 23 Dec 2026.

| File | Rows | Description |
|---|---|---|
| data/physiological_cycles.csv | 134 | one row per day: recovery, resting HR, HRV, skin temp, SpO2, strain, calories burned, sleep |
| data/sleeps.csv | 142 | one row per sleep or nap: sleep stages, efficiency, consistency |
| data/workouts.csv | 65 | one row per workout: activity, strain, HR zones |
| data/journal_entries.csv | 3194 | yes/no answers to daily journal questions |
| data/steps_daily.csv | 134 | daily step counts from my iPhone (Apple Health export) |
| data/processed/daily.csv | 134 | merged daily table made by src/prepare_data.py |

A WHOOP cycle starts when I fall asleep. Each day's behaviours (strain, calories, workouts, journal) are matched with the recovery of the next cycle (`next_recovery`). Some personal journal questions were removed before uploading. Because I wear the band 24/7 (only 5-10 minutes off per day for cleaning), the physiological data is almost complete: only 1 missing day.

## Exploratory data analysis

- Mean recovery is 60% (median 62%), left-skewed, with 3 outliers at 1% (4 Nov: very little sleep, 15-16 Dec: influenza), kept because they are real.
- I burn about 2300 kcal on a normal day (median 2297), up to almost 4000 kcal on days with long workouts.
- My phone counted about 4900 steps on a normal day (median), a bit more in summer (6200 on average) than during the semester (about 5000), but the summer vs early semester difference is not significant (p = 0.15). Steps are not related to next-morning recovery (rho = 0.09, p = 0.32).
- Spearman correlations with recovery: hours asleep 0.47, bedtime -0.33, REM sleep 0.28, respiratory rate -0.21. HRV and resting HR are part of how WHOOP calculates recovery, so their high correlation is expected.
- Training days and days with more calories burned are followed by lower next-morning recovery (rho about -0.2).

![Sleep vs recovery](figures/07_sleep_scatter.png)

## Hypothesis tests

All tests are two-sided with alpha = 0.05. The flu days are not used in H2, H3 and H4. The 95% confidence intervals are bootstrap intervals for the difference in means. Recovery is not normally distributed, so I used Mann-Whitney U as the main test (Welch's t-test as a check).

| | Question | Test | Result (difference, 95% CI) | Decision |
|---|---|---|---|---|
| H1 | Did my recovery change when school started? (summer vs early semester) | Mann-Whitney | 64.4 vs 65.4, diff +1.0 [-7.1, 9.0], p = 0.79 | fail to reject |
| H2 | Was my recovery different in the exam period? (early semester vs exam period) | Mann-Whitney | 65.4 vs 54.4, diff -11.0 [-20.0, -1.6], p = 0.047 | reject |
| H3 | Did HRV and resting HR change in the exam period? (Bonferroni, alpha/2) | Mann-Whitney | HRV -12.5 ms [-17.2, -7.5], RHR +4.0 bpm [2.4, 5.6], both p < 0.001 | reject |
| H4 | Is filling the journal independent of the period? | chi-square, df = 2 | chi2 = 22.0, p < 0.001 | reject |
| H5 | Is recovery the same after >= 7 h and < 7 h of sleep? | Mann-Whitney | 69.5 vs 53.0, diff +16.5 [10.1, 23.2], p < 0.001 | reject |

Robustness check: I chose 1 Nov as the start of the exam period after looking at the data, so I also tried 25 Oct, 8 Nov and 15 Nov (my DSA 210 midterm was on 15 Nov). For every start date recovery is 11-12 points lower (p between 0.012 and 0.047), HRV is 12-15 ms lower and resting HR is 4-5 bpm higher (p < 0.001), and hours asleep do not change. So the result does not depend on the exact date.

For H4, I filled the journal on 81% of days in summer, 44% in the early semester and 34% in the exam period. Because of this, the journal has almost no data from the exam period and is not used for the main conclusions.

![Journal by period](figures/13_journal_by_period.png)

For H5, the difference is there in every period:

| | < 7 h sleep | >= 7 h sleep |
|---|---|---|
| Summer | 58.7 | 71.1 |
| Early semester | 57.8 | 72.9 |
| Exam period | 45.9 | 66.7 |
| Flu | 45.4 | 59.2 |

Extra checks (in notebook 02): training days are followed by about 11 points lower recovery (p = 0.023), there is no significant difference between weekdays, and none of the 21 journal habits is significant after multiple testing correction.

## Machine learning

Target: next-morning recovery. I used 5-fold time-series cross-validation, so the model is always trained on earlier days and tested on later days.

- Feature set A: things known in the evening (today's recovery, HRV, RHR, sleep last night, strain, calories burned, phone steps, training, naps, weekend, exam period yes/no, flu yes/no)
- Feature set B: A + the sleep of the coming night

![Model comparison](figures/10_model_comparison.png)

| Features | Model | MAE | R2 | ROC AUC (green day) |
|---|---|---|---|---|
| baseline (mean) | - | 17.8 | -0.04 | 0.50 |
| A | ridge / logistic | 17.7 | 0.00 | 0.59 |
| B | random forest | 16.5 | 0.16 | 0.67 |

With only evening information the models are about as good as the mean. Adding the coming night's sleep helps a bit. The most important features were hours asleep, calories burned and respiratory rate. Knowing that it is the exam period or that I had the flu did not help much, because these are already visible in HRV, resting HR and respiratory rate.

![Feature importance](figures/11_feature_importance.png)

## Causal question: does sleeping at least 7 hours improve my recovery?

H5 shows only an association. Long and short nights may be different in other ways too, so in notebook 04 I compare similar nights with each other. The treatment T is sleeping at least 7 hours and the outcome Y is recovery the next morning. The confounders are things that were known before the night.

![Causal diagram](figures/14_causal_diagram.png)

After 8 of the 9 days with a nap I slept less than 7 hours, so these days have no similar nights to compare with and were left out (123 nights are used). Before long nights my recovery was already higher that morning (65 vs 57) and my strain was lower, so the simple comparison is not fair.

| Method | Difference in recovery | 95% CI |
|---|---|---|
| Naive difference | +16.2 | [9.8, 23.6] |
| Weighting with the propensity score (IPW) | +12.0 | [5.4, 18.9] |
| Outcome model (linear regression) | +11.3 | [4.8, 18.1] |
| Matching on the propensity score | +15.1 | [4.5, 20.6] |

![Causal effect](figures/15_causal_effect.png)

The difference gets smaller but it stays positive. Bedtime matters: my short nights are often also late nights, and when bedtime is added only 4-8 points are left, with confidence intervals that are close to 0 or include it. HRV was also about 5-7 ms higher after long nights, so the result is not only there because WHOOP uses sleep to calculate recovery. This fits the idea that longer sleep helps, but it is not proof: stress or starting to get sick could affect both sleep and recovery, and I did not measure them.

## Conclusion and limitations

When school started, there was no significant change in my recovery. However, during the exam period, my HRV decreased, my resting heart rate increased, and my recovery became worse, even though my sleep duration stayed the same and I exercised less. Since the days when I had the flu were excluded from this comparison, these changes may be related to exam stress. Getting the flu at the end of the period made my results even worse. One common finding across all periods was that sleeping at least 7 hours was associated with better recovery.

There are some limitations to this study. First, the data was collected from only one person over approximately four months. Since the study was based on observations, it is not possible to prove a cause-and-effect relationship. Also, the periods covered different seasons, with shorter and colder days in November and December. My skin temperature gradually increased from 33.4 °C in summer to 34.1 °C during the exam period. Therefore, seasonal changes may also explain some of the differences in HRV and resting heart rate. Another limitation is that the starting date of the exam period was selected after reviewing the data, although this was checked with a robustness test. The flu period lasted only 9 days and overlapped with the end of the second midterms. In addition, I rarely filled out my journal during exams. The step count was also limited because my phone only recorded steps when I carried it with me, and I changed my phone on October 25. Finally, the algorithm that WHOOP uses to calculate recovery is not publicly available.

## Repository structure

```
data/                 raw WHOOP export and processed/daily.csv
notebooks/            01_eda, 02_hypothesis_tests, 03_machine_learning, 04_causal_inference
figures/              plots
reports/report.pdf    report
src/                  prepare_data.py, style.py
requirements.txt
```

To run: `pip install -r requirements.txt`, then `python src/prepare_data.py`, then run the notebooks in order.
