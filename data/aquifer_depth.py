"""Optional static layer: depth to the first aquifer (India-WRIS raster) summarised per district.
Run: python3 -m data.aquifer_depth PB_AQ_START.tif districts.geojson --name-col NAME_2
Use CURRENT district boundaries (23 districts), in any format geopandas can read (GeoJSON, shapefile).
Writes data_out/aquifer.csv with district, median, p10, p90 (metres) and the number of 100 m cells.
This is a single snapshot of geology, not a water-level time series. It can add context or a static model feature,
but it cannot replace the yearly well readings."""
import argparse, numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.mask import mask
from config import *

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("raster"); ap.add_argument("boundaries"); ap.add_argument("--name-col", default="NAME_2"); a = ap.parse_args()
    g = gpd.read_file(a.boundaries); rows = []
    with rasterio.open(a.raster) as r:
        g = g.to_crs(r.crs)
        for _, f in g.iterrows():
            try: arr, _ = mask(r, [f.geometry], crop=True, nodata=np.nan, filled=True)
            except ValueError: continue                      # polygon outside the raster
            v = arr[0][np.isfinite(arr[0])]
            if r.nodata is not None: v = v[v != r.nodata]
            if v.size: rows.append(dict(district=f[a.name_col], aquifer_median_m=round(float(np.median(v)), 1), p10=round(float(np.percentile(v, 10)), 1), p90=round(float(np.percentile(v, 90)), 1), cells=int(v.size)))
    out = pd.DataFrame(rows).sort_values("aquifer_median_m"); out.to_csv(OUT / "aquifer.csv", index=False); print(out.to_string(index=False))

if __name__ == "__main__":
    main()
