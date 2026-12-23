"""Step 1b. Monsoon rainfall per district and year from CHIRPS (free, Earth Engine).
Run: python3 -m data.rainfall_chirps --project YOUR_PROJECT_ID"""
import argparse, ee, pandas as pd
from config import *

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", default=None); a = ap.parse_args(); ee.Initialize(project=a.project)
    dist = ee.FeatureCollection("FAO/GAUL/2015/level2").filter(ee.Filter.eq("ADM0_NAME", "India")).filter(ee.Filter.eq("ADM1_NAME", STATE))
    rows = []
    for y in YEARS:
        total = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY").filterDate(f"{y}-{MONSOON[0]}", f"{y}-{MONSOON[1]}").sum()
        res = total.reduceRegions(collection=dist, reducer=ee.Reducer.mean(), scale=5000).getInfo()
        rows += [dict(district=f["properties"]["ADM2_NAME"], year=y, rain_mm=f["properties"].get("mean", 0)) for f in res["features"]]
    pd.DataFrame(rows).to_csv(OUT / "rain.csv", index=False)

if __name__ == "__main__":
    main()
