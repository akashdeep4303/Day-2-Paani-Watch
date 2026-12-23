"""Step 4. 'What if' scenarios: move a share of a district's paddy to direct seeding and roll the model forward.
IMPORTANT: this uses the paddy-area relationship the model learned from data (an association) plus an ASSUMED water
saving for direct-seeded paddy (config.DSR_SAVING). It is a scenario tool, not a causal proof. Say so wherever it is shown."""
import numpy as np, pandas as pd
from config import DSR_SAVING
from model.panel_model import FEATURES

def project(bundle, last_rows, years=10, shift=0.0, saving=DSR_SAVING):
    """last_rows: the district's two most recent panel rows (oldest first). Returns depth path and an 80% band."""
    m = bundle["model"]; a, b = last_rows.iloc[-2], last_rows.iloc[-1]
    depth, last_change = float(b.depth_m), float(b.depth_m - a.depth_m); paddy = float(b.paddy_ha) / 1e5 * (1 - shift * saving); rain = float(b.rain_mm)
    path, lo, hi = [depth], [depth], [depth]
    for k in range(1, years + 1):
        x = pd.DataFrame([[depth, paddy, rain, last_change]], columns=FEATURES); step = float(m.predict(x)[0])
        depth += step; last_change = step; path.append(depth); lo.append(path[0] + (depth - path[0]) + bundle["lo"] * k ** .5); hi.append(depth + bundle["hi"] * k ** .5)
    return dict(path=path, lo=lo, hi=hi)

def compare(bundle, rows, shift, years=10):
    base, alt = project(bundle, rows, years, 0.0), project(bundle, rows, years, shift)
    return dict(baseline=base["path"], scenario=alt["path"], band_low=alt["lo"], band_high=alt["hi"], saved_m=round(base["path"][-1] - alt["path"][-1], 2))

TEXT = {
 "en": "If {pct}% of paddy in {d} moved to direct seeding, the water table could be about {m} m higher by {y} than if nothing changes. This is a scenario estimate, not a guarantee.",
 "hi": "यदि {d} में {pct}% धान सीधी बुवाई पर चला जाए, तो {y} तक जल स्तर बिना बदलाव की तुलना में लगभग {m} मीटर ऊपर रह सकता है। यह एक परिदृश्य अनुमान है, गारंटी नहीं।",
 "pa": "ਜੇ {d} ਵਿੱਚ {pct}% ਝੋਨਾ ਸਿੱਧੀ ਬਿਜਾਈ ਨਾਲ ਬੀਜਿਆ ਜਾਵੇ, ਤਾਂ {y} ਤੱਕ ਪਾਣੀ ਦਾ ਪੱਧਰ ਬਿਨਾਂ ਬਦਲਾਅ ਦੇ ਮੁਕਾਬਲੇ ਲਗਭਗ {m} ਮੀਟਰ ਉੱਚਾ ਰਹਿ ਸਕਦਾ ਹੈ। ਇਹ ਇੱਕ ਦ੍ਰਿਸ਼ ਅਨੁਮਾਨ ਹੈ, ਗਾਰੰਟੀ ਨਹੀਂ।"}

def explain(res, district, shift, year, lang="en"):
    return TEXT.get(lang, TEXT["en"]).format(pct=round(shift * 100), d=district, m=abs(res["saved_m"]), y=year)
