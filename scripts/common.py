"""Shared settings and helpers."""
import re, sys, unicodedata
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
DATA, BOX, REPORTS = ROOT / "data", ROOT / "data" / "box", ROOT / "reports"
for p in (DATA, BOX, REPORTS): p.mkdir(parents=True, exist_ok=True)

SEASONS = [2022, 2023, 2024, 2025, 2026, 2027]          # 2027 = 2026-27
MARKETS = {"sog": "Shots on goal", "blk": "Blocked shots", "sav": "Goalie saves", "ast": "Assists",
           "pts": "Points", "ppp": "Power-play points", "goal": "Anytime goal"}
ESPNBET_LAST = "2025-12-02"     # ESPN showed ESPN BET props through Dec 1, 2025, DraftKings after

NICK = dict(ducks="ANA", bruins="BOS", sabres="BUF", hurricanes="CAR", jackets="CBJ", flames="CGY", blackhawks="CHI",
  avalanche="COL", stars="DAL", wings="DET", oilers="EDM", panthers="FLA", kings="LAK", wild="MIN", canadiens="MTL",
  devils="NJD", predators="NSH", islanders="NYI", rangers="NYR", senators="OTT", flyers="PHI", penguins="PIT",
  kraken="SEA", sharks="SJS", blues="STL", lightning="TBL", leafs="TOR", utah="UTA", mammoth="UTA", canucks="VAN",
  knights="VGK", jets="WPG", capitals="WSH", coyotes="ARI")

def stop(msg):
    print(f"::error::STOPPED: {msg}"); sys.exit(1)

def plain(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]", "", s.replace("-", " ")).strip()

def name_key(full):
    """'Elias N. Pettersson' / 'E. Pettersson' -> ('e', 'pettersson')"""
    t = str(full).split()
    if len(t) > 2: t = [t[0]] + [x for x in t[1:-1] if not re.fullmatch(r"[A-Z]\.", x)] + [t[-1]]
    return plain(t[0])[:1], plain(" ".join(t[1:]))

def american_to_dec(s):
    if s is None: return np.nan
    s = str(s).strip()
    if s.lower() in ("even", "ev"): return 2.0
    try: v = float(s)
    except ValueError: return np.nan
    if abs(v) < 100: return np.nan
    return 1 + v / 100 if v > 0 else 1 + 100 / -v

def dec_to_american(d):
    return f"+{round((d-1)*100)}" if d >= 2 else f"-{round(100/(d-1))}"

logit = lambda p: np.log(p / (1 - p))
sigmoid = lambda x: 1 / (1 + np.exp(-x))
