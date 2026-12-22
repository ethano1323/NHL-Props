"""Step 1: NHL box scores + scoring plays (free, sportsdataverse-data) -> data/box/*.parquet"""
import re, time, os, shutil
import pandas as pd, requests
from common import *
BASE = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
FILES = dict(skater="nhl_skater_boxscores/skater_box", goalie="nhl_goalie_boxscores/goalie_box", scoring="nhl_scoring/scoring", info="nhl_game_info/game_info")
LOCAL = os.environ.get("BOX_LOCAL_DIR")

def get(kind, y):
    out = BOX / f"raw_{kind}_{y}.parquet"
    if LOCAL:
        shutil.copy(f"{LOCAL}/{FILES[kind].split('/')[1]}_{y}.parquet", out); return out
    if y < CUR and out.exists(): return out                 # finished seasons never change
    for k in range(4):
        try:
            r = requests.get(f"{BASE}/{FILES[kind]}_{y}.parquet", timeout=90)
            if r.ok and len(r.content) > 2000:
                out.write_bytes(r.content); return out
        except requests.RequestException: pass
        time.sleep(3 * (k + 1))
    stop(f"could not download {kind} box scores for {y}. Run the workflow again.")

mins = lambda s: s.fillna("0:00").astype(str).str.split(":").map(lambda t: int(t[0]) + int(t[1]) / 60 if len(t) == 2 else 0.0)
sk, gl, pp = [], [], []
for y in SEASONS:
    info = pd.read_parquet(get("info", y))[["game_id", "game_type", "game_date", "home_team_abbr", "away_team_abbr"]]
    info = info[info.game_type.isin(["R", "P"])].drop_duplicates("game_id")
    s = pd.read_parquet(get("skater", y)); g = pd.read_parquet(get("goalie", y)); sc = pd.read_parquet(get("scoring", y))
    for d in (s, g):
        d["toi"] = mins(d["toi"]); d.drop(columns=["game_date"], errors="ignore", inplace=True)
    s = s.merge(info, on="game_id"); g = g.merge(info, on="game_id")
    s["season"] = g["season"] = y
    sk.append(s[s.toi > 0]); gl.append(g[g.toi > 0])
    sc = sc[(sc.strength == "pp") & (sc.period_type != "SO")]
    for gid, scorer, a in zip(sc.game_id, sc.playerId, sc.assists.fillna("").astype(str)):
        for pid in [scorer] + [int(x) for x in re.findall(r"\{(\d{7}),", a)]: pp.append((gid, pid))
s = pd.concat(sk); g = pd.concat(gl)
ppp = pd.DataFrame(pp, columns=["game_id", "player_id"]).value_counts().rename("ppp").reset_index()
s = s.merge(ppp, on=["game_id", "player_id"], how="left"); s["ppp"] = s.ppp.fillna(0)
s = s.rename(columns=dict(shots_on_goal="sog", blocked_shots="blk", assists="ast", points="pts", goals="goal"))
keep = ["game_id", "season", "game_date", "game_type", "home_team_abbr", "away_team_abbr", "team_abbrev", "home_away", "player_id", "player_name", "position", "toi"]
s = s[keep + ["sog", "blk", "ast", "pts", "goal", "ppp"]].drop_duplicates(["game_id", "player_id"])
g = g.rename(columns=dict(saves="sav"))[keep[:-2] + ["toi", "starter", "sav", "shots_against"]].drop_duplicates(["game_id", "player_id"])
s.to_parquet(BOX / "skaters.parquet", index=False); g.to_parquet(BOX / "goalies.parquet", index=False)
print(f"skater games {len(s):,} | goalie games {len(g):,} | latest game {s.game_date.max()}")
print("power-play point check: PP points per game by season", (s.groupby("season").ppp.sum() / s.groupby("season").game_id.nunique()).round(2).to_dict())
