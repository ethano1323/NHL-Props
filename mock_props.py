"""FAKE prices built from real box scores, to test the pipeline offline. mode: fair | edge (blocked-shot unders underpriced)"""
import sys, json; sys.path.insert(0, "scripts")
import numpy as np, pandas as pd
from scipy.stats import nbinom
from common import *
mode = sys.argv[1]; rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
P = pd.read_parquet(DATA / "projections.parquet"); d = P.game_date.astype("datetime64[ns]")
P = P[((d >= "2024-02-22") & (d <= "2025-12-01")) | (d >= "2026-04-16")]; d = P.game_date
P = P[(P.market == "sav") | (P.mu > P.market.map(dict(sog=1.4, blk=1.2, ast=.25, pts=.4, ppp=.12, goal=.12)))]
P = P[~((P.market == "sog") & (P.game_date > "2024-07-01") & (P.game_date < "2025-08-01"))].copy()
mu = P.mu * np.exp(rng.normal(0, .06, len(P))); P["line"] = np.where(P.market.isin(["ast", "pts", "ppp", "goal"]), .5, np.floor(mu) + .5)
a = P.alpha.fillna(.02); q = np.clip(nbinom.sf(np.floor(P.line), 1 / a, 1 / (1 + a * mu)), .04, .93)
# market is well calibrated: actual results are re-drawn from the market's own mean so nothing beats it (fair mode)
act = rng.negative_binomial(1 / a, 1 / (1 + a * mu * np.where((mode == "edge") & (P.market == "blk"), .88, 1)))
box = {k: pd.read_parquet(BOX / f"{k}.parquet") for k in ("skaters", "goalies")}
P["actual"] = act.astype(float); P["provider"] = np.where(P.game_date > "2026-01-01", 100, 58)
P["dec_over"], P["dec_under"] = 1 / (q * 1.068), 1 / ((1 - q) * 1.068); P.loc[(P.provider == 100) & P.market.isin(["goal", "ppp"]), "dec_under"] = np.nan
g = box["skaters"].drop_duplicates("game_id").set_index("game_id"); P["teams"] = ["|".join(sorted((g.home_team_abbr[i], g.away_team_abbr[i]))) for i in P.game_id]
P["event_id"] = P.game_id.astype(str); P["athlete_id"] = P.player_id.astype(str); P["start"] = P.game_date.astype(str).str[:10] + "T23:59Z"; P["updated"] = P.game_date.astype(str).str[:10] + "T20:00Z"; P["n_lines"] = 1
P["game_date"] = P.game_date.astype(str).str[:10]
for y, z in P.groupby("season"): z[["event_id", "game_date", "start", "teams", "provider", "athlete_id", "market", "line", "dec_over", "dec_under", "updated", "n_lines", "season"]].to_parquet(DATA / f"props_{y}.parquet", index=False)
(DATA / "athletes.json").write_text(json.dumps({str(i): [n, "D" if p == "D" else "G" if p == "G" else "C"] for i, n, p in zip(P.player_id, P.player, P.pos)}))
Q = pd.read_parquet(DATA / "projections.parquet").merge(P[["game_id", "player_id", "market", "actual"]].rename(columns={"actual": "act2"}), on=["game_id", "player_id", "market"], how="left"); Q["actual"] = Q.act2.fillna(Q.actual); Q.drop(columns="act2").to_parquet(DATA / "projections.parquet", index=False)
