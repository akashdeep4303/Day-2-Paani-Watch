"""Step 2. Join wells, paddy area and rain into one district-year table and report what is missing.
Run: python3 -m data.build_panel      Writes data_out/panel.csv"""
import pandas as pd
from config import *

def build(wells, paddy, rain):
    p = wells.merge(paddy, on=["district", "year"], how="inner").merge(rain, on=["district", "year"], how="inner")
    return p.sort_values(["district", "year"]).reset_index(drop=True)

if __name__ == "__main__":
    w, pa, r = (pd.read_csv(OUT / f) for f in ("wells.csv", "paddy_area.csv", "rain.csv")); p = build(w, pa, r)
    cover = p.groupby("district").year.nunique().sort_values()
    print(f"{len(p)} district-years, {p.district.nunique()} districts. Years per district:"); print(cover.describe())
    print("Districts with fewer than 8 years will be skipped by the model:", list(cover[cover < 8].index))
    p.to_csv(OUT / "panel.csv", index=False)
