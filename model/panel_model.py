"""Step 3. Forecast next-year change in post-monsoon water depth per district, with an honest evaluation.
Run: python3 -m model.panel_model      Reads data_out/panel.csv, writes models.joblib and metrics.json.
Why ridge regression and not a big model: a district-year panel has a few hundred rows. A simple linear model with
residual-based intervals is stable at that size. The newest TEST_YEARS years are held out (never shuffled) and every
score is compared with two naive baselines: 'no change' and 'same change as last year'."""
import json, joblib, numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from config import *

FEATURES = ["depth_m", "paddy_ha", "rain_mm", "last_change"]

def make_rows(panel):
    p = panel.sort_values(["district", "year"]).copy()
    p["next_change"] = p.groupby("district").depth_m.shift(-1) - p.depth_m
    p["last_change"] = p.depth_m - p.groupby("district").depth_m.shift(1)
    p["paddy_ha"] = p.paddy_ha / 1e5   # scale for readability
    return p.dropna(subset=FEATURES + ["next_change"])

def interval_offsets(tr, min_years=4):
    """10% and 90% residual offsets measured OUT of sample: for each year, fit on earlier years and predict that year.
    In-sample residuals are too small, which makes intervals overconfident."""
    years = sorted(tr.year.unique()); res = []
    for i in range(min_years, len(years)):
        a, b = tr[tr.year < years[i]], tr[tr.year == years[i]]
        mm = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(a[FEATURES], a.next_change); res += list(b.next_change - mm.predict(b[FEATURES]))
    if len(res) < 20:                                    # too little history, fall back to in-sample residuals
        mm = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(tr[FEATURES], tr.next_change); res = list(tr.next_change - mm.predict(tr[FEATURES]))
    return tuple(float(v) for v in np.quantile(res, [.1, .9]))

def train(panel, seed=0):
    d = make_rows(panel); cut = d.year.max() - TEST_YEARS + 1
    tr, te = d[d.year + 1 < cut], d[d.year >= cut]     # purged: training targets never reach into the test years
    m = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(tr[FEATURES], tr.next_change)
    lo, hi = interval_offsets(tr)
    pred = m.predict(te[FEATURES]); y = te.next_change.values
    mae = lambda p: float(np.mean(np.abs(y - p)))
    metrics = dict(test_years=[int(cut), int(d.year.max() + 1)], n_train=len(tr), n_test=len(te), mae_model=round(mae(pred), 3),
        mae_no_change=round(mae(np.zeros_like(y)), 3), mae_same_as_last_year=round(mae(te.last_change.values), 3),
        interval_coverage_80=round(float(np.mean((y >= pred + lo) & (y <= pred + hi))), 3), districts=int(d.district.nunique()))
    metrics["skill_vs_best_baseline"] = round(1 - metrics["mae_model"] / min(metrics["mae_no_change"], metrics["mae_same_as_last_year"]), 3)
    m.fit(d[FEATURES], d.next_change)                    # final model on everything
    joblib.dump(dict(model=m, lo=float(lo), hi=float(hi)), OUT / "models.joblib"); (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics

def load(): return joblib.load(OUT / "models.joblib")

if __name__ == "__main__":
    print(train(pd.read_csv(OUT / "panel.csv")))
