"""Replay real past nights through live.py with a fake ESPN and check it against the backtest, prop by prop. Writes only to a temp folder."""
import sys, os, json, shutil, tempfile, pathlib, datetime as dt; sys.path.insert(0, "scripts")
import numpy as np, pandas as pd
import common; real = common.DATA
def run(day, hour_utc, tmp, tweak=None, inj=()):
    """inj: [(team nickname, player, status, report date)] shown on the fake ESPN injury report"""
    os.environ["PROPS_NOW"] = f"{day}T{hour_utc}:00+00:00" if hour_utc >= "12:00" else f"{(dt.date.fromisoformat(day)+dt.timedelta(1))}T{hour_utc}:00+00:00"
    import importlib; importlib.reload(common); common.DATA = tmp
    import fetch_props as F, live as L
    for m in (F, L): importlib.reload(m); m.DATA = tmp
    L.LOG, L.ALERTS, L.SITE = tmp / "live_plays.json", tmp / "live_alerts.json", tmp / "site.json"; L.BOX = real / "box"
    P = pd.read_parquet(real / f"props_{common.CUR}.parquet"); P = P[(P.game_date == L.now_utc().astimezone(L.ET).date().isoformat())]
    if tweak is not None: P = tweak(P.copy())
    ids = {"sog": 42, "blk": 44, "sav": 45, "ast": 2, "pts": 1}; full = {v: k for k, v in {**common.NICK}.items()}
    def item(a, m, d, ln, u): return {"athlete": {"$ref": f"x/athletes/{a}?"}, "type": {"id": ids[m]}, "odds": {"american": {"value": common.dec_to_american(d)}}, "lastUpdated": u, "current": {"target": {"value": ln}}}
    def J(u):
        if u.endswith("/injuries"): return {"injuries": [{"displayName": "Nobody Bruins", "injuries": [{"athlete": {"displayName": "Test Nobody"}, "status": "Out"}]}] + [{"displayName": t, "injuries": [{"athlete": {"displayName": n}, "status": z, "date": d}]} for t, n, z, d in inj]}
        if "/events?" in u: return {"items": [{"$ref": f"x/events/{e}?"} for e in P.event_id.unique()]}
        e = u.split("/events/")[1].split("/")[0]; z = P[P.event_id == e]
        if "propBets" in u: return {"items": [i for r in z[z.market.isin(ids) & z.dec_under.notna() & (z.n_lines == 1)].itertuples() for i in (item(r.athlete_id, r.market, r.dec_over, r.line, r.updated), item(r.athlete_id, r.market, r.dec_under, r.line, r.updated))]}
        b = box[(box.game_date == z.game_date.iloc[0]) & (box.teams == z.teams.iloc[0])].iloc[0]
        return {"date": z.start.iloc[0], "name": f"{full[b.away_team_abbr]} at {full[b.home_team_abbr]}"}
    L.F.J = J; L.main(); return json.loads(L.SITE.read_text()), L
box = pd.read_parquet(real / "box" / "skaters.parquet").drop_duplicates("game_id"); box["game_date"] = box.game_date.astype(str).str[:10]
box["teams"] = ["|".join(sorted(x)) for x in zip(box.home_team_abbr, box.away_team_abbr)]
if __name__ == "__main__":
    bt = pd.read_csv("reports/props_bets.csv.gz"); bt = bt[(bt.side == "under") & bt.market.isin(["sav", "blk"]) & bt.ev_a.between(.05, .4)]
    tot = same = 0; worst = 0
    for day in ("2026-12-03", "2026-12-05", "2026-12-08", "2026-12-12", "2026-12-15", "2026-12-19"):
        tmp = pathlib.Path(tempfile.mkdtemp()); [shutil.copy(real / f, tmp) for f in ("athletes.json", "live_model.json")]
        S, L = run(day, "15:00", tmp); a = {(p["name"].split()[-1], p["market"]): (p["last"]["ev"], p["last"]["mu"]) for p in S["plays"]}
        b = {(r.player.split()[-1], r.market): (r.ev_a, r.mu) for r in bt[bt.game_date.str[:10] == day].itertuples()}
        tot += len(b); same += len(a.keys() & b.keys()); worst = max([worst] + [abs(a[k][0] - b[k][0]) for k in a.keys() & b.keys()])
        print(day, "backtest", len(b), "live", len(a), "only one side:", a.keys() ^ b.keys(), "| max mu gap", round(max([abs(a[k][1] - b[k][1]) for k in a.keys() & b.keys()] or [0]), 4))
    print(f"matched {same}/{tot}, biggest EV gap {worst:.4f}")
