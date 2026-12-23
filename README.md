# Paani Watch

**Groundwater early warning and a “what if” water advisor for Punjab**

Paani Watch combines district-level paddy area, monsoon rainfall, and post-monsoon groundwater observations to help people explore how a shift toward direct-seeded paddy could affect water-table depth.

The interface is available in English, Hindi, and Punjabi, and presents both an intuitive district view and a transparent view of model uncertainty.

> [!IMPORTANT]
> This is a portfolio prototype. The website currently uses synthetic or illustrative data unless a real-data pipeline has been run. Paani Watch does not provide hydrological advice or guaranteed outcomes.

---

## Demo

### Video

<video src="docs/media/paani-watch-demo.webm" controls width="100%">
  Your browser does not support the video tag.
</video>

The recording shows the local prototype moving through the well descent, district explorer, model-honesty checks, and project status screens.

### Screenshots

| Desktop hero | District explorer |
|---|---|
| [![Paani Watch desktop hero](docs/media/paani-watch-hero.png)](docs/media/paani-watch-hero.png) | [![Paani Watch district explorer](docs/media/paani-watch-district-explorer.png)](docs/media/paani-watch-district-explorer.png) |

| Mobile view | Punjab aquifer depth reference |
|---|---|
| [![Paani Watch mobile view](docs/media/paani-watch-mobile.png)](docs/media/paani-watch-mobile.png) | [![Punjab first aquifer depth](punjab-first-aquifer-depth.png)](punjab-first-aquifer-depth.png) |

The aquifer image is an optional reference visualization. It does not feed the current demo forecast.

---

## What the project does

Paani Watch answers a practical planning question:

> If part of a district’s paddy area moves to direct seeding, where could the groundwater level be in ten years?

The product separates three concepts:

1. **Observed or synthetic history** — water depth, paddy area, and rainfall by district and year.
2. **Forecast** — the next annual change in post-monsoon groundwater depth.
3. **Scenario** — an alternative future built by reducing paddy area according to an assumed direct-seeded-rice (DSR) water-saving factor.

For a 40% DSR shift in the synthetic Ludhiana scenario, the demo’s estimated water-table benefit is approximately **0.34 m by 2035**. This is an association-based scenario, not a causal prediction.

### Main features

- Scroll-based animated groundwater descent.
- Interactive schematic map of Punjab districts.
- Ten-year district projections.
- 30%, 40%, and 60% paddy-shift exploration.
- Explanations in English, Hindi, and Punjabi.
- Held-out model scores and 80% interval coverage.
- Interactive explanations of baselines, uncertainty, and scenario assumptions.
- Automatic API reload when panel or model files change.
- FastAPI endpoints for status, districts, metrics, and scenarios.

---

## System flowchart

```mermaid
flowchart TD
    A[Monitoring-well groundwater data] --> D[District-year well loader]
    B[Sentinel-2 paddy imagery] --> E[Paddy area estimator]
    C[CHIRPS rainfall data] --> F[Rainfall extractor]

    D --> G[Build district-year panel]
    E --> G
    F --> G

    G --> H{Enough history?}
    H -->|Yes| I[Build forecasting features]
    H -->|No| J[Report skipped district]
    I --> K[Ridge regression model]
    K --> L[Held-out evaluation]
    K --> M[Save model and intervals]

    M --> N[FastAPI service]
    L --> N
    G --> N

    N --> O[District history API]
    N --> P[Model metrics API]
    N --> Q[What-if scenario API]

    O --> R[Interactive web interface]
    P --> R
    Q --> R

    R --> S[English / Hindi / Punjabi output]
```

### One-command architecture

```text
Browser
  |
  |  /status  /districts  /metrics  /scenario
  v
FastAPI (api/app.py)
  |
  +-- Static web app (web/index.html)
  +-- Panel and model loader
  +-- Scenario engine (scenario/advisor.py)
  |
  v
data_out/panel.csv + data_out/models.joblib + data_out/metrics.json
```

---

## Data pipeline

| Step | Module | Input | Output |
|---|---|---|---|
| 1 | `data/paddy_area_gee.py` | Sentinel-2 through Google Earth Engine | District-year paddy area |
| 2 | `data/rainfall_chirps.py` | CHIRPS rainfall | Monsoon rainfall by district |
| 3 | `data/load_wells.py` | India-WRIS or CGWB groundwater CSV | Post-monsoon depth values |
| 4 | `data/build_panel.py` | District data sources | `data_out/panel.csv` |
| 5 | `model/panel_model.py` | Panel | Ridge model and held-out metrics |
| 6 | `scenario/advisor.py` | Model, district history, DSR shift | Baseline and scenario paths |
| 7 | `api/app.py` | Panel and model | REST API and web interface |

The panel uses four principal features:

```text
depth_m       Depth to groundwater
paddy_ha      Paddy area for the district-year
rain_mm       Monsoon rainfall
last_change   Previous annual change in groundwater depth
```

The target is `next_change`: the change in depth from the current year to the next year.

---

## How the forecast works

The model is deliberately simple because the district-year dataset is small.

1. Sort observations by district and year.
2. Calculate the annual change in groundwater depth.
3. Use an expanding-time holdout: the newest three years are never shuffled into training.
4. Fit a standardized ridge-regression pipeline.
5. Compare error with:
   - No-change baseline: next change is zero.
   - Persistence baseline: next change is the previous observed change.
6. Calculate residual-based 80% interval bounds.
7. Refit the model on all available rows for final scenario projections.

The scenario engine rolls the model forward year by year. For direct-seeded paddy, it reduces the paddy-area input using:

```text
Adjusted paddy area =
  Current paddy area × (1 - DSR share × DSR water saving)
```

The default DSR saving assumption is 20%, configured as `DSR_SAVING = 0.20` in [`config.py`](config.py). It is adjustable, but should be replaced or reviewed using field evidence and local literature before real-world use.

---

## Synthetic demo results

The demo generated by `data.make_demo` currently reports:

| Metric | Synthetic result |
|---|---|
| Test years | 2022–2025 |
| Training rows | 105 |
| Test rows | 63 |
| Districts | 21 |
| Model MAE | 0.102 m/year |
| No-change MAE | 0.407 m/year |
| Persistence MAE | 0.159 m/year |
| Skill vs. best baseline | 0.358 |
| 80% interval coverage | 0.683 |

Interpretation:

- The model has a positive synthetic skill score of approximately **36%** relative to the best naive baseline.
- The 80% interval covers only about **68%** of synthetic outcomes rather than the target 80%.
- These values prove the mechanics of the pipeline; they do not establish real hydrological performance.

---

## Quick start

### 1. Install dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 2. Generate and run the synthetic demo

```bash
python3 -m data.make_demo
python3 -m uvicorn api.app:app --reload
```

Open:

```text
http://localhost:8000
```

The header should show **Live API, synthetic data**.

### 3. Run the smoke test

The project module can be run directly:

```bash
PYTHONPATH=. python3 tests/smoke.py
```

The smoke test checks model creation, district retrieval, scenario output, multilingual text, metrics, and web-page serving.

---

## Run with real data

Authenticate with Google Earth Engine:

```bash
earthengine authenticate
```

Download groundwater-level exports from India-WRIS or CGWB, and make sure they expose district, year, and post-monsoon depth consistently.

### Download satellite and rainfall data

```bash
python3 -m data.paddy_area_gee --project YOUR_GCP_PROJECT
python3 -m data.rainfall_chirps --project YOUR_GCP_PROJECT
```

### Load groundwater data

```bash
python3 -m data.load_wells wells.csv
```

### Build panel and forecast

```bash
python3 -m data.build_panel
python3 -m model.panel_model
python3 -m uvicorn api.app:app --reload
```

### Complete real-data pipeline

```bash
python3 run_all.py --project YOUR_GCP_PROJECT --wells wells.csv
```

Reuse downloaded paddy and rainfall files:

```bash
python3 run_all.py --project YOUR_GCP_PROJECT --skip-gee
```

Before a real-data run, delete the synthetic marker:

```bash
rm -f data_out/SYNTHETIC
```

The FastAPI process reloads changed panel and model files automatically.

---

## API

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/status` | Synthetic/live status, last year, and district count |
| `GET` | `/districts` | Districts with latest depth and recent history |
| `GET` | `/metrics` | Held-out model metrics |
| `POST` | `/scenario` | Generate a ten-year baseline/scenario projection |

Example scenario request:

```bash
curl -X POST http://localhost:8000/scenario \
  -H "Content-Type: application/json" \
  -d '{"district":"Ludhiana","shift":0.4,"years":10,"lang":"en"}'
```

Example response fields:

```json
{
  "result": {
    "baseline": [],
    "scenario": [],
    "band_low": [],
    "band_high": [],
    "saved_m": 0.34
  },
  "last_year": 2025,
  "explanation": "..."
}
```

---

## Docker

```bash
docker build -t paani-watch .
docker run --rm -p 8000:8000 paani-watch
```

The Docker image starts Uvicorn on port 8000 and serves the web app at `/`.

---

## Project structure

```text
paani-watch/
├── api/
│   └── app.py                  # FastAPI routes and static web server
├── data/
│   ├── paddy_area_gee.py       # Sentinel-2 paddy-area heuristic
│   ├── rainfall_chirps.py      # CHIRPS monsoon rainfall
│   ├── load_wells.py           # Groundwater CSV loader
│   ├── build_panel.py          # District-year panel join
│   └── synthetic.py            # Illustrative demo data
├── model/
│   └── panel_model.py          # Ridge forecast and evaluation
├── scenario/
│   └── advisor.py              # What-if projection and explanations
├── web/
│   └── index.html              # Interactive visual experience
├── docs/media/
│   ├── paani-watch-demo.webm
│   ├── paani-watch-hero.png
│   ├── paani-watch-district-explorer.png
│   └── paani-watch-mobile.png
├── tests/
│   └── smoke.py
├── config.py
├── run_all.py
└── requirements.txt
```

---

## Evaluation and honesty

The README does not treat the demo scores as real-world validation.

- Holdout years are not shuffled.
- Training targets are purged before they reach into the test period.
- Naive baselines provide a meaningful lower bar.
- Interval coverage is reported rather than assumed to be calibrated.
- Districts with insufficient history are skipped.
- The DSR relationship is a scenario assumption, not a causal result.
- `skill_vs_best_baseline` should be clearly positive before trusting the model.
- `interval_coverage_80` should be near 0.80 for a useful 80% interval.

---

## Limits

- A district-year panel is relatively small, so the ridge model is intentionally simple.
- Residual intervals are approximate and may be poorly calibrated.
- Sentinel-2 paddy mapping is a threshold heuristic.
- Paddy-area estimates should be validated against official district statistics.
- Groundwater CSV formats and district names can vary across agencies.
- Missing well observations may remove districts or years.
- Rainfall is not a complete substitute for irrigation withdrawal, soil type, recharge, or pumping behavior.
- DSR water savings vary by season, soil, irrigation method, and field management.
- The what-if result does not prove that direct seeding will produce that groundwater benefit.

---

## Refresh strategy

| Data source | Suggested refresh |
|---|---|
| Groundwater readings | Seasonal or after a new post-monsoon observation |
| CHIRPS rainfall | Monthly during the monsoon |
| Sentinel-2 paddy mapping | After transplanting and after end-of-season image coverage |
| Model | After enough new district-year observations accumulate |
| District paddy validation | Annually against official figures |

Hourly updates are unlikely to improve the forecast because groundwater and district-season effects change slowly.

---

## Status

Verified locally:

- Synthetic panel generation
- Ridge-model training
- Scenario projection
- District API
- Metrics API
- Web page serving
- English, Hindi, and Punjabi explanations
- End-to-end smoke test

Not yet verified:

- Real Punjab groundwater data
- Real Sentinel-2 paddy mapping
- Real CHIRPS integration in this environment
- Real-world model skill
- Causal DSR water-saving estimates

---

## Roadmap

- Connect real CGWB/India-WRIS readings.
- Validate paddy extraction against official Punjab paddy statistics.
- Add district-level uncertainty and missing-data indicators.
- Add unit tests for every groundwater CSV format.
- Add calibration plots and residual diagnostics.
- Compare ridge regression with baselines more deeply.
- Add source timestamps and data provenance to the web interface.
- Replace the fixed DSR assumption with cited district-level evidence.
- Add downloadable scenario reports.

---

## Academic and ethical use

Paani Watch should be used as an exploratory research and planning interface, not as an operating-water-allocation system. Any real deployment should involve groundwater specialists, district agencies, farmers, and local institutions before decisions are made.
