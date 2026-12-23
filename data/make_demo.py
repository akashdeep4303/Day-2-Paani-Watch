"""Build a SYNTHETIC panel and model so the app runs immediately, no downloads needed.
Run: python3 -m data.make_demo      The API and the page show a "synthetic" label while data_out/SYNTHETIC exists."""
from config import OUT
from data.synthetic import make_panel
from model import panel_model

if __name__ == "__main__":
    make_panel().to_csv(OUT / "panel.csv", index=False); (OUT / "SYNTHETIC").write_text("synthetic data, delete this file when you use real data")
    print(panel_model.train(__import__("pandas").read_csv(OUT / "panel.csv"))); print("now run: uvicorn api.app:app --reload")
