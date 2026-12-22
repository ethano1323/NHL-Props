"""Step 3: a pre-game projection for every player-game, using earlier games only -> data/projections.parquet

expected count = Poisson regression on: ice time (last ~20 and ~5 games), per-minute rate (long and short form, shrunk),
opponent's allowed rate to that position, scorer/rink effect, league level, home ice, back-to-backs.
Each season is projected by a model fitted on EARLIER seasons only.
"""
import json
import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar
from scipy.stats import nbinom
from common import *
ALL_SK = ["sog", "blk", "ast", "pts", "goal", "ppp"]

def decay_sum(df, by, cols, hl):
    """Exponentially decayed running sums BEFORE each row (rows must be date-sorted)."""
    d = 0.5 ** (1 / hl); out = np.zeros((len(df), len(cols))); X = df[cols].to_numpy(float)
    for ix in df.groupby(by, sort=False).indices.values():
        s = np.zeros(len(cols))
        for i in ix: out[i] = s; s = s * d + X[i]
    return out

def fit_poisson(X, y, ridge=1.0):
    mu_, sd_ = X.mean(0), X.std(0) + 1e-9; Z = np.c_[np.ones(len(X)), (X - mu_) / sd_]
    b = np.zeros(Z.shape[1]); b[0] = np.log(y.mean() + 1e-9); R = np.eye(len(b)) * ridge; R[0, 0] = 0
    for _ in range(40):
        m = np.exp(np.clip(Z @ b, -12, 6)); step = np.linalg.solve((Z * m[:, None]).T @ Z + R, Z.T @ (y - m) - R @ b); b += step
        if abs(step).max() < 1e-8: break
    return lambda Q: np.exp(np.clip(np.c_[np.ones(len(Q)), (Q - mu_) / sd_] @ b, -12, 6)), b

def nb_alpha(y, mu):
    f = lambda la: -nbinom.logpmf(y, np.exp(-la), 1 / (1 + mu * np.exp(la))).sum()
    return float(np.exp(minimize_scalar(f, bounds=(-9, 1), method="bounded").x))

def project(s, g, markets=ALL_SK + ["sav"], years=SEASONS[2:], cutoff=None):
    """s, g = skater and goalie box scores. Rows dated on/after `cutoff` are tonight's games (stats unknown, set to 0)."""
    SK = [c for c in ALL_SK if c in markets or c == "sog"]
    cutoff = pd.Timestamp(cutoff or "2100-01-01"); s, g = s.copy(), g.copy()
    for d in (s, g):
        d["game_date"] = pd.to_datetime(d.game_date)
        d["home"] = (d.team_abbrev == d.home_team_abbr).astype(int)
        d["opp"] = np.where(d.home == 1, d.away_team_abbr, d.home_team_abbr)
    s["pos"] = np.where(s.position == "D", "D", "F")
    s = s.sort_values(["game_date", "game_id", "player_id"]).reset_index(drop=True)

    # ---- team-game table
    tg = s.groupby(["game_id", "game_date", "season", "team_abbrev", "opp", "home"])[SK].sum().reset_index().sort_values(["game_date", "game_id"]).reset_index(drop=True)
    tg["b2b"] = (tg.groupby("team_abbrev").game_date.diff().dt.days == 1).astype(int)
    gm = tg.groupby(["game_id", "game_date"])[SK].sum().reset_index().sort_values(["game_date", "game_id"]).reset_index(drop=True)
    gm["n0"] = gm.groupby("game_date").cumcount()                  # league level = games before today only
    for c in SK:
        e = gm[c].ewm(halflife=250, min_periods=50).mean().shift(1) / 2
        gm["lg_" + c] = e.where(gm.n0 == 0).ffill()
    tg = tg.merge(gm[["game_id"] + ["lg_" + c for c in SK]], on="game_id")
    # rink effect: totals (both teams) in a team's home games vs. its road games
    tot = tg.merge(gm[["game_id"] + SK].rename(columns={c: "t_" + c for c in SK}), on="game_id")
    for c in ("sog", "blk"):
        h = decay_sum(tot.assign(hx=tot["t_" + c] / (2 * tot["lg_" + c].fillna(tot["t_" + c].mean() / 2)) * tot.home, hn=tot.home,
                                 ax=tot["t_" + c] / (2 * tot["lg_" + c].fillna(tot["t_" + c].mean() / 2)) * (1 - tot.home), an=1 - tot.home), "team_abbrev", ["hx", "hn", "ax", "an"], 60)
        tot["rink_" + c] = np.log((h[:, 0] + 25) / (h[:, 1] + 25)) - np.log((h[:, 2] + 25) / (h[:, 3] + 25))
    rink = tot[tot.home == 1][["game_id", "rink_sog", "rink_blk"]]
    # team offence / allowed (sog) for goalies
    own = tg[["game_id", "team_abbrev", "sog"]].rename(columns={"team_abbrev": "opp", "sog": "sa"})
    tg = tg.merge(own, on=["game_id", "opp"])
    q = decay_sum(tg.assign(n=1, f=tg.sog / tg.lg_sog.fillna(30), a=tg.sa / tg.lg_sog.fillna(30)), "team_abbrev", ["f", "a", "n"], 20)
    tg["t_for"], tg["t_against"] = (q[:, 0] + 8) / (q[:, 2] + 8), (q[:, 1] + 8) / (q[:, 2] + 8)

    # ---- opponent allowed, by position group
    al = s.groupby(["game_id", "game_date", "opp", "pos"])[SK].sum().reset_index().sort_values(["game_date", "game_id"]).reset_index(drop=True)
    lgp = al.pos.map(lambda p: p).to_frame("pos").join(al[al.game_date < cutoff].groupby("pos")[SK].mean(), on="pos")[SK]
    r = al[SK] / lgp; r["n"] = 1; r["k"] = al.opp + al.pos
    q = decay_sum(r, "k", SK + ["n"], 25)
    for i, c in enumerate(SK): al["opp_" + c] = np.log((q[:, i] + 15) / (q[:, -1] + 15))

    s = s.merge(al[["game_id", "opp", "pos"] + ["opp_" + c for c in SK]], on=["game_id", "opp", "pos"], how="left")
    s = s.merge(tg[["game_id", "team_abbrev", "b2b"] + ["lg_" + c for c in SK]], on=["game_id", "team_abbrev"], how="left").merge(
        tg[["game_id", "team_abbrev", "b2b"]].rename(columns={"team_abbrev": "opp", "b2b": "opp_b2b"}), on=["game_id", "opp"], how="left").merge(rink, on="game_id", how="left")
    s["n"] = 1
    L = decay_sum(s, "player_id", SK + ["toi", "n"], 50); S = decay_sum(s, "player_id", SK + ["toi", "n"], 10); T = decay_sum(s, "player_id", ["toi", "n"], 4)
    s["gp"] = s.groupby("player_id").cumcount()
    pm = s[s.game_date < cutoff].groupby("pos")[SK + ["toi"]].mean(); base = {c: s.pos.map(pm[c] / pm.toi) for c in SK}
    toiL = (S[:, -2] + 2 * s.pos.map(pm.toi)) / (S[:, -1] + 2); toi4 = (T[:, 0] + toiL) / (T[:, 1] + 1)
    s["x_toi"], s["x_toi4"] = np.log(toiL), np.log(toi4 / toiL)
    K = dict(sog=150, blk=150, ast=500, pts=400, goal=900, ppp=600)          # minutes of league average mixed in
    for i, c in enumerate(SK):
        lr = (L[:, i] + K[c] * base[c]) / (L[:, -2] + K[c]); sr = (S[:, i] + K[c] * lr) / (S[:, -2] + K[c])
        s["x_r_" + c], s["x_f_" + c] = np.log(lr), np.log(sr / lr)
    s["isD"] = (s.pos == "D").astype(int)

    out, info = [], {}
    for c in [m for m in SK if m in markets]:
        f = ["x_toi", "x_toi4", "x_r_" + c, "x_f_" + c, "opp_" + c, "lgx", "home", "b2b", "opp_b2b", "isD"] + (["rink_" + c] if c in ("sog", "blk") else [])
        d = s.assign(lgx=np.log(s["lg_" + c])).dropna(subset=f); d = d[d.gp >= 5]
        for y in years:
            tr, te = d[(d.season < y) & ((d.season > SEASONS[0]) | (d.gp >= 25))], d[d.season == y]
            if not len(te): continue
            pred, b = fit_poisson(tr[f].to_numpy(float), tr[c].to_numpy(float)); a = nb_alpha(tr[c].to_numpy(), pred(tr[f].to_numpy(float)))
            mu = pred(te[f].to_numpy(float)); info[f"{c}_{y}"] = dict(coef=dict(zip(["const"] + f, b.round(3))), alpha=round(a, 4), mae=float(abs(te[c] - mu).mean()), mae_avg=float(abs(te[c] - np.exp(te["x_r_" + c] + te.x_toi)).mean()), bias=float(mu.mean() / te[c].mean() - 1))
            out.append(pd.DataFrame(dict(game_id=te.game_id, game_date=te.game_date, season=y, team=te.team_abbrev, opp=te.opp, player_id=te.player_id, player=te.player_name, pos=te.position, market=c, mu=mu, alpha=a, actual=te[c].astype(float))))

    # ---- goalies: starters only (relief appearances void the bet)
    g = g.sort_values(["game_date", "game_id", "player_id"]).reset_index(drop=True); g = g[g.starter].reset_index(drop=True)
    g = g[g.shots_against.notna()].reset_index(drop=True)
    q = decay_sum(g, "player_id", ["sav", "shots_against"], 40); lgsv = g[g.game_date < cutoff].sav.sum() / g[g.game_date < cutoff].shots_against.sum()
    g["x_sv"] = np.log((q[:, 0] + 900 * lgsv) / (q[:, 1] + 900))
    g = g.merge(tg[["game_id", "team_abbrev", "t_against", "b2b", "lg_sog"]], on=["game_id", "team_abbrev"]).merge(
        tg[["game_id", "team_abbrev", "t_for", "b2b"]].rename(columns={"team_abbrev": "opp", "b2b": "opp_b2b"}), on=["game_id", "opp"]).merge(rink, on="game_id", how="left")
    g["x_f"], g["x_a"], g["lgx"] = np.log(g.t_for), np.log(g.t_against), np.log(g.lg_sog)
    f = ["x_f", "x_a", "x_sv", "lgx", "home", "b2b", "opp_b2b", "rink_sog"]; d = g.dropna(subset=f)
    RAT = {}
    for y in years:
        tr, te = d[d.season < y], d[d.season == y]
        if not len(te): continue
        pred, b = fit_poisson(tr[f].to_numpy(float), tr.sav.to_numpy(float)); mu = pred(te[f].to_numpy(float))
        RAT[y] = np.sort((tr.sav / pred(tr[f].to_numpy(float))).to_numpy())[::10].round(4).tolist()
        info[f"sav_{y}"] = dict(coef=dict(zip(["const"] + f, b.round(3))), mae=float(abs(te.sav - mu).mean()), mae_avg=float(abs(te.sav - tr.sav.mean()).mean()), bias=float(mu.mean() / te.sav.mean() - 1))
        out.append(pd.DataFrame(dict(game_id=te.game_id, game_date=te.game_date, season=y, team=te.team_abbrev, opp=te.opp, player_id=te.player_id, player=te.player_name, pos="G", market="sav", mu=mu, alpha=np.nan, actual=te.sav.astype(float))))
    P = pd.concat(out).sort_values(["market", "game_date", "game_id"]).reset_index(drop=True)
    # ---- drift correction: league-wide actual / projected over recent game days (earlier days only, by position group)
    P["pg"] = np.where(P.pos == "D", "D", np.where(P.pos == "G", "G", "F")); P["raw_mu"] = P.mu
    day = P.groupby(["season", "market", "pg", "game_date"])[["actual", "mu"]].sum().reset_index()
    def drift(z):
        n0 = z.mu.mean() * 10                                   # start each season at 10 days' worth of "no drift"
        d = 0.5 ** (1 / 30); a = m = 0.0; o = []
        for x, y in zip(z.actual, z.mu): o.append((a + n0) / (m + n0)); a, m = a * d + x, m * d + y
        return pd.Series(o, index=z.index)
    day["adj"] = np.nan
    for _, z in day.groupby(["season", "market", "pg"]): day.loc[z.index, "adj"] = drift(z)
    P = P.merge(day[["season", "market", "pg", "game_date", "adj"]], on=["season", "market", "pg", "game_date"]); P["mu"] = P.raw_mu * P.adj
    for (m, y), z in P.groupby(["market", "season"]):
        info[f"{m}_{y}"].update(mae=float(abs(z.actual - z.mu).mean()), bias=float(z.mu.mean() / z.actual.mean() - 1), bias_before=float(z.raw_mu.mean() / z.actual.mean() - 1))
    return P.drop(columns=["pg", "adj"]), info, RAT

if __name__ == "__main__":
    P, info, RAT = project(pd.read_parquet(BOX / "skaters.parquet"), pd.read_parquet(BOX / "goalies.parquet"))
    P.to_parquet(DATA / "projections.parquet", index=False)
    (DATA / "projection_info.json").write_text(json.dumps(dict(models=info, save_ratios=RAT), default=float))
    print(f"projections {len(P):,}")
    print(pd.DataFrame([dict(model=k, mae=round(v["mae"], 3), mae_player_avg=round(v["mae_avg"], 3), bias=f"{v['bias']:+.1%}") for k, v in info.items()]).to_string(index=False))
