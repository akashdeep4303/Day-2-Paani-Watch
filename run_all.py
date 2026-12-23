"""One command for the real-data pipeline, with a clear message if a step is missing its input.
Run: python3 run_all.py --project YOUR_GCP_PROJECT --wells wells.csv
Earth Engine steps need  earthengine authenticate  first. Re-run it monthly to refresh rainfall and paddy area."""
import argparse, subprocess, sys
from config import OUT

def run(*args):
    print("\n>>", " ".join(args)); r = subprocess.run([sys.executable, "-m", *args])
    if r.returncode: sys.exit(f"step failed: {' '.join(args)}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); ap.add_argument("--wells", help="groundwater level CSV (India-WRIS or CGWB)")
    ap.add_argument("--skip-gee", action="store_true", help="reuse paddy_area.csv and rain.csv from the last run"); a = ap.parse_args()
    if not a.skip_gee:
        run("data.paddy_area_gee", "--project", a.project); run("data.rainfall_chirps", "--project", a.project)
    if a.wells: run("data.load_wells", a.wells)
    elif not (OUT / "wells.csv").exists(): sys.exit("need --wells wells.csv the first time")
    run("data.build_panel"); run("model.panel_model")
    (OUT / "SYNTHETIC").unlink(missing_ok=True); print("\nDone. Start the app: uvicorn api.app:app --reload   then open http://localhost:8000")
