"""Step 1c. Turn groundwater level downloads (India-WRIS or CGWB) into district-year depth.
Run: python3 -m data.load_wells wells/        (a folder of files)   or   python3 -m data.load_wells wells.csv
Accepts CSV and Excel files. If a file has no district column, the file name is used as the district
(so Ludhiana.csv, Sangrur.xlsx ... work when the portal gives one district at a time).
Needed columns, matched loosely: date, and depth to water in metres below ground (a column containing 'depth' or 'water level').
Uses the post-monsoon readings (October to December) averaged over wells, the yearly recovery level."""
import sys
from pathlib import Path
import pandas as pd
from config import *

def pick(cols, *options):
    """options: tuples of words that must all appear in the column name, tried in order."""
    for words in options:
        for c in cols:
            if all(w in str(c).lower() for w in words): return c
    raise KeyError(f"no column matching {options} in {list(cols)}")

def read_any(path):
    p = Path(path)
    return pd.read_excel(p) if p.suffix.lower() in (".xlsx", ".xls") else pd.read_csv(p, encoding_errors="replace")

def tidy(df, name):
    c = df.columns
    dist = df[pick(c, ("district",))] if any("district" in str(x).lower() for x in c) else name
    out = pd.DataFrame(dict(district=dist, date=pd.to_datetime(df[pick(c, ("date",), ("time",), ("month",))], dayfirst=True, errors="coerce"),
                            depth=pd.to_numeric(df[pick(c, ("depth",), ("water", "level"), ("dtw",), ("level",))], errors="coerce")))
    return out

def load(path):
    p = Path(path); files = sorted(f for f in p.iterdir() if f.suffix.lower() in (".csv", ".xlsx", ".xls")) if p.is_dir() else [p]
    if not files: raise SystemExit(f"no csv or excel files found in {p}")
    parts = []
    for f in files:
        try: parts.append(tidy(read_any(f), f.stem.replace("_", " ").strip()))
        except Exception as e: print(f"  skipped {f.name}: {e}")
    d = pd.concat(parts, ignore_index=True).dropna(); n0 = len(d)
    d = d[(d.depth > 0) & (d.depth < 100)]; print(f"{len(files)} files, {n0} readings, {n0 - len(d)} dropped as outside 0 to 100 m")
    d["district"] = d.district.astype(str).str.strip().str.title()
    post = d[d.date.dt.month.isin([10, 11, 12])].assign(year=lambda x: x.date.dt.year)
    return post.groupby(["district", "year"], as_index=False).agg(depth_m=("depth", "mean"), n_wells=("depth", "size"))

if __name__ == "__main__":
    out = load(sys.argv[1]); out.to_csv(OUT / "wells.csv", index=False)
    print(f"{out.district.nunique()} districts, years {out.year.min()} to {out.year.max()}. Years per district:"); print(out.groupby("district").year.nunique().sort_values().to_string())
