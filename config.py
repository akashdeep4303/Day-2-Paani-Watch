"""Shared settings."""
from pathlib import Path
ROOT = Path(__file__).parent
OUT = ROOT / "data_out"; OUT.mkdir(exist_ok=True)
STATE = "Punjab"
YEARS = list(range(2015, 2026))          # years of history to collect
MONSOON = ("06-15", "09-30")            # rainfall window, month-day
TEST_YEARS = 3                          # newest years held out, never shuffled
DSR_SAVING = 0.20                       # ASSUMED share of irrigation water saved on direct-seeded paddy; adjust with literature
