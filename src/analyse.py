"""Runs the whole study: load data -> filter -> label -> count -> test -> save.

Usage:  python src/analyse.py      (all outputs go to results/)
"""
import hashlib, json, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from codebook import CODEBOOK, UNCLEAR, find_problems, main_problem

ROOT = Path(__file__).resolve().parents[1]
RAW, RES = ROOT / "data" / "dashboard_data.parquet", ROOT / "results"
RES.mkdir(exist_ok=True)

# The dataset is pinned to one exact version so results never change.
URL = ("https://raw.githubusercontent.com/manideepak1007/upi-complaint-analytics/"
       "b8ff61f8dcc7486cf496504892cd8507086ed134/dashboard/dashboard_data.parquet")
SHA = "97ad9010c2eb90ec9b7e0da63c91ec75f4e2a228fed3e19a2f091737bdeb0098"
if not RAW.exists():
    urllib.request.urlretrieve(URL, RAW)
assert hashlib.sha256(RAW.read_bytes()).hexdigest() == SHA, "Dataset file has changed"

APPS = ["BHIM", "Google Pay", "Paytm", "PhonePe"]
TECH = ["App crash or feature broken", "Fees, cashback or offers"]
UX = [p for p in CODEBOOK if p not in TECH]
ORDER = UX + TECH + [UNCLEAR]

# ---- Step 1: filter ------------------------------------------------------
df = pd.read_parquet(RAW)
funnel = {"All reviews in dataset": len(df)}
df = df[(df.review_date >= "2026-08-20") & (df.review_date < "2026-10-14")]
funnel["Posted 20 Aug to 13 Oct 2026"] = len(df)
star_mix = {"4 or 5 stars": float((df.rating >= 4).mean() * 100), "3 stars": float((df.rating == 3).mean() * 100),
            "1 or 2 stars": float((df.rating <= 2).mean() * 100)}  # before low-star filter
bands = pd.cut(df.rating, [0, 2, 3, 5], labels=["1-2 stars", "3 stars", "4-5 stars"])
ratings = pd.crosstab(df.app, bands, margins=True, margins_name="All four")
for band in ["1-2 stars", "3 stars", "4-5 stars"]:
    ratings[band + " %"] = (ratings[band] / ratings["All four"] * 100).round(1)
ratings = ratings.rename(columns={"All four": "all reviews"})
ratings.to_csv(RES / "ratings_by_app.csv")
df = df[df.rating <= 2]
funnel["Rated 1 or 2 stars"] = len(df)
df = df[df.review_text.fillna("").str.split().str.len() >= 5].copy()
funnel["Five words or longer"] = len(df)

# ---- Step 2: label -------------------------------------------------------
df["main_problem"] = df.review_text.map(main_problem)
mentions = df.review_text.map(find_problems)
for p in CODEBOOK:
    df[p] = mentions.map(lambda f: int(p in f))

# ---- Step 3: count -------------------------------------------------------
counts = pd.crosstab(df.main_problem, df.app).reindex(ORDER)[APPS]
share = counts / counts.sum() * 100
overall = pd.DataFrame({"count": counts.sum(axis=1)})
overall["percent"] = overall["count"] / len(df) * 100
overall["app_average_percent"] = share.mean(axis=1)      # every app counts equally
overall["mentioned_anywhere_percent"] = [df[p].mean() * 100 if p in df else np.nan for p in ORDER]
overall["heuristic"] = [CODEBOOK[p]["heuristic"] if p in CODEBOOK else "-" for p in ORDER]
ux_counts = counts.loc[UX]
ux_share = ux_counts / ux_counts.sum() * 100

# ---- Step 4: chi-square test (usability problems x app) ------------------
chi2, pval, dof, expected = chi2_contingency(ux_counts)
n = int(ux_counts.values.sum())
cramers_v = float(np.sqrt(chi2 / (n * (min(ux_counts.shape) - 1))))

# ---- Step 5: compare with the dataset's own machine-learned themes -------
THEME_MAP = {
    "Failed / pending payments": "Unclear payment status",
    "Registration, OTP & SIM verification": "Stuck at login or security check",
    "Security / device-integrity blocks": "Stuck at login or security check",
    "Login & account blocked": "Stuck at login or security check",
    "Customer support": "Poor help and support",
    "Slow performance": "Slow to use",
    "Ads, notifications & add-ons": "Ads and clutter",
    "Payment receipt / screenshot": "Missing or hidden information",
    "AutoPay / mandates": "No control or undo",
    "App not opening / crashes / updates": "App crash or feature broken",
    "Cashback & rewards": "Fees, cashback or offers",
    "Fees & charges": "Fees, cashback or offers",
}
both = df[(df.main_problem != UNCLEAR) & df.theme.isin(THEME_MAP)]
theirs = both.theme.map(THEME_MAP)
agree = float((both.main_problem == theirs).mean())
a, b = both.main_problem.value_counts(normalize=True), theirs.value_counts(normalize=True)
chance = float((a * b).sum())
anywhere = float(np.mean([row[t] for (_, row), t in zip(both.iterrows(), theirs)]))

# ---- Step 6: save --------------------------------------------------------
summary = {
    "funnel": funnel, "star_mix_percent": star_mix, "reviews_per_app": counts.sum().astype(int).to_dict(),
    "n_total": len(df), "n_usability": n, "n_technical": int(counts.loc[TECH[0]].sum()),
    "n_policy": int(counts.loc[TECH[1]].sum()), "n_unclear": int(counts.loc[UNCLEAR].sum()),
    "chi_square": {"chi2": float(chi2), "dof": int(dof), "p": float(pval),
                   "cramers_v": cramers_v, "min_expected": float(expected.min())},
    "theme_check": {"n": len(both), "agreement": agree, "by_chance": chance,
                    "their_theme_mentioned_anywhere": anywhere},
}
(RES / "summary.json").write_text(json.dumps(summary, indent=2))
overall.round(2).to_csv(RES / "problems_overall.csv", index_label="problem")
counts.to_csv(RES / "problems_by_app_counts.csv", index_label="problem")
share.round(2).to_csv(RES / "problems_by_app_percent_of_all.csv", index_label="problem")
ux_share.round(2).to_csv(RES / "usability_by_app_percent.csv", index_label="problem")
# Row-level labels WITHOUT review text; row_id is the row number in the source file.
out = df[["app", "review_date", "rating", "main_problem"]].copy()
out["review_date"] = out.review_date.dt.date
out.to_csv(RES / "labelled_reviews_no_text.csv", index_label="row_id")
# Cross-checks: does the picture change under a different counting rule?
any_mention = df.groupby("app")[UX].mean().T * 100
any_mention.round(2).to_csv(RES / "check_any_mention_percent.csv", index_label="problem")
one = df[df.rating == 1]
one_star = pd.crosstab(one.main_problem, one.app, normalize="columns").loc[UX] * 100
one_star.round(2).to_csv(RES / "check_one_star_only_percent.csv", index_label="problem")
if __name__ == "__main__":
    pd.set_option("display.width", 200); print(json.dumps(summary, indent=2)); print(overall.round(1).to_string())
    print(share.round(1).to_string()); print(ux_share.round(1).to_string())
