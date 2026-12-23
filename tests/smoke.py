"""End-to-end check on SYNTHETIC data. Run: python3 -m tests.smoke   (the numbers say nothing about real Punjab)"""
from fastapi.testclient import TestClient
from config import OUT
from data.synthetic import make_panel
from model import panel_model
from scenario import advisor

def main():
    p = make_panel(); p.to_csv(OUT / "panel.csv", index=False); m = panel_model.train(p); print("metrics:", m)
    b = panel_model.load(); rows = p[p.district == "Ludhiana"].sort_values("year"); r = advisor.compare(b, rows, 0.4)
    print("saved by 2035 (m):", r["saved_m"]); assert r["saved_m"] > 0
    for lang in ("en", "hi", "pa"): print(lang, advisor.explain(r, "Ludhiana", .4, 2035, lang))
    t = TestClient(__import__("api.app", fromlist=["app"]).app); j = t.post("/scenario", json=dict(district="Ludhiana", shift=.4, lang="pa")).json()
    assert "result" in j
    d = t.get("/districts").json(); assert d and len(d[0]["history"]) >= 3, d[:1]; print("districts:", len(d), "| status:", t.get("/status").json())
    assert t.get("/metrics").json()["n_test"] > 0
    page = t.get("/"); assert page.status_code == 200 and "Paani Watch" in page.text; print("page served,", len(page.text) // 1024, "KB")
    print("smoke test passed")

if __name__ == "__main__":
    main()
