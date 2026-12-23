"""
Build one tidy daily table from the raw WHOOP export.

One row = one WHOOP "cycle" (≈ one day, starting when I fall asleep).
Key target: `next_recovery` = recovery score measured the NEXT morning,
i.e. after the behaviours recorded on this day.

Run from repo root:  python src/prepare_data.py
Output:              data/processed/daily.csv
(data/steps_daily.csv = daily phone step counts, merged by date)
"""
from pathlib import Path
import re

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data"
OUT = RAW / "processed"
OUT.mkdir(parents=True, exist_ok=True)


def snake(text: str) -> str:
    """'Consumed caffeine?' -> 'consumed_caffeine'"""
    text = re.sub(r"\(.*?\)", "", text.lower())
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    return text


# ---------------------------------------------------------------- cycles
cyc = pd.read_csv(RAW / "physiological_cycles.csv")
cyc = cyc.rename(columns={
    "Cycle start time": "cycle_start",
    "Recovery score %": "recovery",
    "Resting heart rate (bpm)": "rhr",
    "Heart rate variability (ms)": "hrv",
    "Skin temp (celsius)": "skin_temp",
    "Blood oxygen %": "spo2",
    "Day Strain": "strain",
    "Energy burned (cal)": "calories",
    "Max HR (bpm)": "max_hr",
    "Average HR (bpm)": "avg_hr",
    "Sleep onset": "sleep_onset",
    "Wake onset": "wake_onset",
    "Sleep performance %": "sleep_performance",
    "Respiratory rate (rpm)": "resp_rate",
    "Asleep duration (min)": "asleep_min",
    "In bed duration (min)": "in_bed_min",
    "Light sleep duration (min)": "light_min",
    "Deep (SWS) duration (min)": "deep_min",
    "REM duration (min)": "rem_min",
    "Awake duration (min)": "awake_min",
    "Sleep need (min)": "sleep_need_min",
    "Sleep debt (min)": "sleep_debt_min",
    "Sleep efficiency %": "sleep_efficiency",
    "Sleep consistency %": "sleep_consistency",
})
cyc = cyc.drop(columns=["Cycle end time", "Cycle timezone"])
for c in ["cycle_start", "sleep_onset", "wake_onset"]:
    cyc[c] = pd.to_datetime(cyc[c])
cyc = cyc.sort_values("cycle_start").reset_index(drop=True)

# calendar day of the cycle (a cycle starting at 23:59 belongs to the next day)
cyc["date"] = (cyc["cycle_start"] + pd.Timedelta(hours=4)).dt.normalize()
cyc["weekday"] = cyc["date"].dt.day_name()

# bedtime / wake time as "hours after 18:00 of the previous evening"
def hours_after_6pm(ts):
    h = ts.dt.hour + ts.dt.minute / 60
    return np.where(h < 18, h + 6, h - 18)

cyc["bedtime_h"] = hours_after_6pm(cyc["sleep_onset"])    # 6 = midnight, 9 = 03:00
cyc["wake_h"] = cyc["wake_onset"].dt.hour + cyc["wake_onset"].dt.minute / 60
cyc["deep_pct"] = cyc["deep_min"] / cyc["asleep_min"] * 100
cyc["rem_pct"] = cyc["rem_min"] / cyc["asleep_min"] * 100

# next-morning recovery (only if the next cycle really is the next day)
nxt_start = cyc["cycle_start"].shift(-1)
gap_h = (nxt_start - cyc["cycle_start"]).dt.total_seconds() / 3600
ok = gap_h <= 36
cyc["next_recovery"] = cyc["recovery"].shift(-1).where(ok)
cyc["next_hrv"] = cyc["hrv"].shift(-1).where(ok)
cyc["next_rhr"] = cyc["rhr"].shift(-1).where(ok)
# the night that follows this day (= the sleep that produces next_recovery)
for c in ["asleep_min", "deep_min", "rem_min", "awake_min", "sleep_efficiency",
          "sleep_consistency", "bedtime_h", "resp_rate", "skin_temp", "sleep_debt_min"]:
    cyc["next_" + c] = cyc[c].shift(-1).where(ok)
cyc["prev_recovery"] =cyc["recovery"].shift(1).where(
    (cyc["cycle_start"] - cyc["cycle_start"].shift(1)).dt.total_seconds() / 3600 <= 36)

# ---------------------------------------------------------------- naps
slp = pd.read_csv(RAW / "sleeps.csv", parse_dates=["Cycle start time"])
naps = (slp[slp["Nap"]]
        .groupby("Cycle start time")["Asleep duration (min)"].sum()
        .rename("nap_min"))
cyc = cyc.merge(naps, left_on="cycle_start", right_index=True, how="left")
cyc["nap_min"] = cyc["nap_min"].fillna(0)
cyc["napped"] = (cyc["nap_min"] > 0).astype(int)

# ---------------------------------------------------------------- workouts
wk = pd.read_csv(RAW / "workouts.csv", parse_dates=["Cycle start time"])
wk_day = wk.groupby("Cycle start time").agg(
    n_workouts=("Activity name", "size"),
    workout_min=("Duration (min)", "sum"),
    workout_strain=("Activity Strain", "sum"),
    gym=("Activity name", lambda s: int((s == "Bodybuilding").any() or (s == "Functional Fitness").any())),
    sport=("Activity name", lambda s: int(s.isin(["Padel", "Paddle Tennis", "Swimming", "Rowing"]).any())),
)
cyc = cyc.merge(wk_day, left_on="cycle_start", right_index=True, how="left")
for c in ["n_workouts", "workout_min", "workout_strain", "gym", "sport"]:
    cyc[c] = cyc[c].fillna(0)
# "trained" = a real training session (walking alone does not count)
trained = wk[~wk["Activity name"].isin(["Walking", "Race Walking"])]["Cycle start time"].unique()
cyc["trained"] = cyc["cycle_start"].isin(trained).astype(int)

# ---------------------------------------------------------------- journal
jr = pd.read_csv(RAW / "journal_entries.csv", parse_dates=["Cycle start time"])
counts = jr["Question text"].value_counts()
jr = jr[jr["Question text"].isin(counts[counts >= 20].index)]   # drop one-off questions
jr["q"] = "j_" + jr["Question text"].map(snake)
jr["yes"] = jr["Answered yes"].astype(int)
jw = jr.pivot_table(index="Cycle start time", columns="q", values="yes", aggfunc="max")
cyc = cyc.merge(jw, left_on="cycle_start", right_index=True, how="left")
cyc["journal_filled"] = cyc[[c for c in cyc if c.startswith("j_")]].notna().any(axis=1).astype(int)

# ---------------------------------------------------------------- phone steps
# daily step totals from my iPhone (Apple Health export, phone sensor only)
steps_file = RAW / "steps_daily.csv"
if steps_file.exists():
    steps = pd.read_csv(steps_file, parse_dates=["date"])
    cyc = cyc.merge(steps, on="date", how="left")

# ---------------------------------------------------------------- save
first = ["date", "weekday", "recovery", "next_recovery", "prev_recovery", "hrv", "rhr",
         "next_hrv", "next_rhr"]
cols = first + [c for c in cyc.columns if c not in first]
cyc = cyc[cols]
cyc.to_csv(OUT / "daily.csv", index=False)
print(f"Saved {len(cyc)} days x {cyc.shape[1]} columns -> {OUT/'daily.csv'}")
print(f"Days with next-day recovery: {cyc['next_recovery'].notna().sum()}")
print(f"Days with journal: {cyc['journal_filled'].sum()}")
