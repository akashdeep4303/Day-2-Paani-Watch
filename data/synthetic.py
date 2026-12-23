"""SYNTHETIC district-year panel for smoke tests and UI work. Not real data, never report results from it."""
import numpy as np, pandas as pd
from config import YEARS

DISTRICTS = ["Amritsar", "Bathinda", "Barnala", "Faridkot", "Fatehgarh Sahib", "Fazilka", "Ferozepur", "Gurdaspur", "Hoshiarpur", "Jalandhar",
             "Kapurthala", "Ludhiana", "Mansa", "Moga", "Muktsar", "Nawanshahr", "Pathankot", "Patiala", "Rupnagar", "Sangrur", "Tarn Taran"]

def make_panel(seed=0):
    rng = np.random.default_rng(seed); rows = []
    for d in DISTRICTS:
        depth = rng.uniform(6, 30); base_paddy = rng.uniform(80_000, 280_000); wet = rng.uniform(-.2, .2)
        for y in YEARS:
            paddy = base_paddy * (1 + rng.normal(0, .03)); rain = rng.normal(450, 90) * (1 + wet)
            rows.append(dict(district=d, year=y, depth_m=depth, paddy_ha=paddy, rain_mm=rain, n_wells=int(rng.integers(5, 30))))
            depth += 0.35 * paddy / 150_000 - 0.0009 * (rain - 450) + rng.normal(0, .12)    # the hidden rule the model should find
    return pd.DataFrame(rows)
