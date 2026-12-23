"""Step 1a. Estimate paddy area per district and year from Sentinel-2 in Earth Engine (proxy, validate it!).
Setup: earthengine authenticate, then  python3 -m data.paddy_area_gee --project YOUR_PROJECT_ID
Rule of thumb used: cropland pixels (ESA WorldCover) that look flooded in the transplanting window (high NDWI in
mid June to mid July) and very green in August to September (NDVI > 0.6). This is a heuristic. Compare the result
with official paddy area statistics for a few districts and adjust thresholds before trusting it."""
import argparse, ee, pandas as pd
from config import *

def s2(y, a, b, region):
    return (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(region).filterDate(f"{y}-{a}", f"{y}-{b}")
            .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40)))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", default=None); a = ap.parse_args(); ee.Initialize(project=a.project)
    dist = ee.FeatureCollection("FAO/GAUL/2015/level2").filter(ee.Filter.eq("ADM0_NAME", "India")).filter(ee.Filter.eq("ADM1_NAME", STATE))
    crop = ee.ImageCollection("ESA/WorldCover/v200").first().select("Map").eq(40)
    rows = []
    for y in YEARS:
        flood = s2(y, "06-15", "07-15", dist).map(lambda i: i.normalizedDifference(["B3", "B8"]).rename("ndwi")).max()
        green = s2(y, "08-10", "09-20", dist).map(lambda i: i.normalizedDifference(["B8", "B4"]).rename("ndvi")).max()
        paddy = flood.gt(0.0).And(green.gt(0.6)).And(crop).rename("paddy")
        res = paddy.multiply(ee.Image.pixelArea()).reduceRegions(collection=dist, reducer=ee.Reducer.sum(), scale=30, tileScale=4).getInfo()
        for f in res["features"]:
            rows.append(dict(district=f["properties"]["ADM2_NAME"], year=y, paddy_ha=f["properties"].get("sum", 0) / 1e4))
        print(y, "done")
    pd.DataFrame(rows).to_csv(OUT / "paddy_area.csv", index=False)

if __name__ == "__main__":
    main()
