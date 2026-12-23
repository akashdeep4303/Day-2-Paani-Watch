"""Step 5. FastAPI service that also serves the web page.
Run: uvicorn api.app:app --reload     then open http://localhost:8000
GET /status  GET /districts  GET /metrics  POST /scenario  (everything else serves web/index.html)"""
import json
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from config import OUT, ROOT
from model import panel_model
from scenario import advisor

app = FastAPI(title="Paani Watch")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
_cache = {}

class In(BaseModel):
    district: str; shift: float = 0.3; years: int = 10; lang: str = "en"

def state():
    """Reloads automatically when you re-run the pipeline, so there is no need to restart the server."""
    p, m = OUT / "panel.csv", OUT / "models.joblib"
    if not (p.exists() and m.exists()): raise HTTPException(503, "run data.build_panel (or data.make_demo) and model.panel_model first")
    stamp = (p.stat().st_mtime, m.stat().st_mtime)
    if _cache.get("stamp") != stamp: _cache.update(stamp=stamp, panel=pd.read_csv(p), bundle=panel_model.load())
    return _cache["panel"], _cache["bundle"]

@app.get("/status")
def status():
    panel, _ = state()
    return dict(synthetic=(OUT / "SYNTHETIC").exists(), last_year=int(panel.year.max()), districts=int(panel.district.nunique()))

@app.get("/districts")
def districts():
    panel, _ = state(); out = []
    for d, g in panel.groupby("district"):
        g = g.sort_values("year")
        if len(g) >= 3: out.append(dict(district=d, last_year=int(g.year.max()), depth_m=round(float(g.depth_m.iloc[-1]), 2), history=g.depth_m.tail(11).round(2).tolist()))
    return sorted(out, key=lambda r: r["district"])

@app.get("/metrics")
def metrics():
    f = OUT / "metrics.json"
    if not f.exists(): raise HTTPException(404, "no metrics yet, run model.panel_model")
    return json.loads(f.read_text())

@app.post("/scenario")
def scenario(b: In):
    panel, bundle = state(); rows = panel[panel.district == b.district].sort_values("year")
    if len(rows) < 3: raise HTTPException(404, "not enough history for that district")
    if not 0 <= b.shift <= 1: raise HTTPException(422, "shift must be between 0 and 1")
    if not 1 <= b.years <= 15: raise HTTPException(422, "years must be between 1 and 15")
    r = advisor.compare(bundle, rows, b.shift, b.years); year = int(rows.year.max()) + b.years
    return dict(result=r, last_year=int(rows.year.max()), explanation=advisor.explain(r, b.district, b.shift, year, b.lang))

if (ROOT / "web").exists():
    app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="web")   # must stay last
