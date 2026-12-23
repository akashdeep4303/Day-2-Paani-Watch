"""Step 2b. Check the satellite paddy map against official district paddy area figures.
Make a CSV with columns district, year, paddy_ha from the Punjab Department of Agriculture or the Statistical Abstract of Punjab.
Run: python3 -m data.check_paddy official.csv
Look at the correlation (want above about 0.8) and the median ratio (satellite / official, want near 1).
If the ratio is far from 1 or the correlation is low, change the NDWI and NDVI thresholds in data/paddy_area_gee.py and re-run."""
import sys, pandas as pd
from config import *

def key(s): return s.astype(str).str.lower().str.replace(r"[^a-z]", "", regex=True)

if __name__ == "__main__":
    sat = pd.read_csv(OUT / "paddy_area.csv"); off = pd.read_csv(sys.argv[1])
    sat["k"], off["k"] = key(sat.district), key(off.district)
    m = sat.merge(off, on=["k", "year"], suffixes=("_sat", "_off"))
    if m.empty: sys.exit("no matching district names and years. Compare the spelling in both files.")
    r = m.paddy_ha_sat.corr(m.paddy_ha_off); ratio = (m.paddy_ha_sat / m.paddy_ha_off).median()
    print(f"{len(m)} district-years matched, {m.k.nunique()} districts\ncorrelation: {r:.2f}\nmedian satellite / official ratio: {ratio:.2f}")
    print("Verdict:", "usable" if r > .8 and .7 < ratio < 1.3 else "needs threshold tuning before you trust it")
    print(m.assign(ratio=m.paddy_ha_sat / m.paddy_ha_off).groupby("district_off").ratio.median().round(2).sort_values().to_string())
