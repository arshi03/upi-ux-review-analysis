"""Puts the results into one self-contained web page: docs/index.html"""
import json
from pathlib import Path
import pandas as pd
from codebook import CODEBOOK, UNCLEAR, main_problem

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "results" / "labelled_reviews_no_text.csv", index_col=0, parse_dates=["review_date"])
order = list(CODEBOOK) + [UNCLEAR]
d["week"] = (d.review_date - pd.Timestamp("2026-08-20")).dt.days // 7
g = d.groupby(["app", "rating", "week", "main_problem"]).size().reset_index(name="n")
apps = sorted(d.app.unique())
rows = [[apps.index(r.app), int(r.rating), int(r.week), order.index(r.main_problem), int(r.n)] for r in g.itertuples()]
weeks = [(pd.Timestamp("2026-08-20") + pd.Timedelta(days=7 * w)).strftime("%-d %b") for w in range(d.week.max() + 1)]

# One real, anonymous example per problem, copied from the dataset.
raw = pd.read_parquet(ROOT / "data" / "dashboard_data.parquet").loc[d.index]
WANT = ["Amount debited, transaction failed, refund not received", "type my otp on my own", "No way to contact human support",
        "Too much slow when it starts opening", "too*many ads", "unable to send the receipt", "Autopay subscription which I cancelled",
        "interface is outdated", "cant able to scan QR codes", "always scam you with fake cashback"]
WANT[4] = "many ads pls remove"
ex = {}
for q in WANT:
    m = raw[raw.review_text.str.contains(q, case=False, regex=False)]
    if len(m):
        t = " ".join(m.review_text.iloc[0].split()); k = main_problem(t)
        ex.setdefault(k, [m.app.iloc[0], (t[:150].rsplit(" ", 1)[0] + "…") if len(t) > 150 else t])
data = {"apps": apps, "problems": order, "heur": [CODEBOOK.get(p, {}).get("heuristic", "") for p in order], "weeks": weeks, "rows": rows, "ex": ex,
        "summary": json.loads((ROOT / "results" / "summary.json").read_text())}
html = (ROOT / "src" / "dashboard_template.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
(ROOT / "docs" / "index.html").write_text(html)
print("examples for:", [p for p in order if p in ex], "| missing:", [p for p in order if p not in ex])
