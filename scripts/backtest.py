"""Step 4: bet every market at ESPN's last price, out of sample -> reports/props_report.md

Anchored probability = the no-vig line, moved toward the model by a weight learned ONLY from earlier months.
All rules below were written before the model was run on any real price.
"""
import json
import numpy as np, pandas as pd
from scipy.stats import nbinom, norm
from common import *
WARMUP = 700            # props needed in a market before its first bet
RULES = [("EV3", "a", .03), ("EV5", "a", .05), ("EV8", "a", .08), ("EV12", "a", .12), ("PURE10", "p", .10)]

# ---------- load + match players
files = sorted(DATA.glob("props_2*.parquet"))
if not files: stop("no prop prices found. Did step 2 run?")
B = pd.concat([pd.read_parquet(f) for f in files]); B["game_date"] = pd.to_datetime(B.game_date)
ath = json.loads((DATA / "athletes.json").read_text())
P = pd.read_parquet(DATA / "projections.parquet"); info = json.loads((DATA / "projection_info.json").read_text())
box = pd.concat([pd.read_parquet(BOX / "skaters.parquet"), pd.read_parquet(BOX / "goalies.parquet").assign(position="G")])
box = box[box.season >= 2024]; box["game_date"] = pd.to_datetime(box.game_date)
G = box.drop_duplicates("game_id"); G = G.assign(teams=["|".join(sorted(x)) for x in zip(G.home_team_abbr, G.away_team_abbr)])
health = dict(props=len(B), games=B.event_id.nunique())
B = B.merge(G[["game_id", "game_date", "teams"]], on=["game_date", "teams"], how="left")
health["games_matched"] = B[B.game_id.notna()].event_id.nunique(); B = B[B.game_id.notna()]; B["game_id"] = B.game_id.astype("int64")
kv = box.player_name.map(name_key); box = box.assign(k1=[k[0] for k in kv], k2=[k[1] for k in kv], grp=np.where(box.position == "D", "D", np.where(box.position == "G", "G", "F")))
by = {k: v for k, v in box.groupby("game_id")[["player_id", "k1", "k2", "grp"]]}
cache = {}
def who(gid, a):
    if (gid, a) in cache: return cache[(gid, a)]
    r = np.nan; nm = ath.get(a)
    if nm:
        i, l = name_key(nm[0]); gp = "D" if nm[1] == "D" else "G" if nm[1] == "G" else "F"; z = by[gid]
        c = z[z.k2 == l]; c1 = c[c.k1 == i]
        if len(c1) == 1: r = c1.player_id.iloc[0]
        elif len(c1) > 1: c2 = c1[c1.grp == gp]; r = c2.player_id.iloc[0] if len(c2) == 1 else np.nan
        elif len(c) == 1 and c.grp.iloc[0] == gp: r = c.player_id.iloc[0]
    cache[(gid, a)] = r; return r
B["player_id"] = [who(g, a) for g, a in zip(B.game_id, B.athlete_id)]
health["props_no_player"] = float(B.player_id.isna().mean())       # scratched / didn't play / backup goalies: void
B = B[B.player_id.notna()]; B["player_id"] = B.player_id.astype("int64")
amb = B.n_lines > 1; health["ambiguous_dropped"] = float(amb.mean()); B = B[~amb]
B = B.merge(P.drop(columns=["season", "game_date"]), on=["game_id", "player_id", "market"], how="inner")

# ---------- prices -> probabilities
two = B.dec_under.notna(); B["hold"] = np.where(two, 1 / B.dec_over + 1 / B.dec_under, np.nan)
B["q"] = np.where(two, (1 / B.dec_over) / B.hold, 1 / B.dec_over)
bad = (two & ~B.hold.between(1.0, 1.16)) | ~B.q.between(.02, .95) | (B.market.isin(["sog", "blk", "sav"]) & two & ~B.q.between(.15, .85)) | ((B.market == "sav") & ~B.line.between(12, 45))
health["bad_price_dropped"] = float(bad.mean()); B = B[~bad].copy()
RAT = {int(k): np.array(v) for k, v in info["save_ratios"].items()}
po, pu = np.empty(len(B)), np.empty(len(B)); fl = np.floor(B.line).to_numpy(); integer = (B.line % 1 == 0).to_numpy()
sv = (B.market == "sav").to_numpy(); a = B.alpha.to_numpy(float); m = B.mu.to_numpy(float)
r = 1 / a[~sv]; pp = 1 / (1 + a[~sv] * m[~sv])
po[~sv] = nbinom.sf(fl[~sv], r, pp); pu[~sv] = nbinom.cdf(fl[~sv] - integer[~sv], r, pp)
for i in np.where(sv)[0]:
    R = RAT[int(B.season.iloc[i])]; h = .02
    po[i] = norm.cdf((R - (fl[i] + .5) / m[i]) / h).mean(); pu[i] = norm.cdf(((fl[i] + .5 - integer[i]) / m[i] - R) / h).mean()
B["pm"] = np.clip(po / (po + pu), .005, .995); B["push"] = np.clip(1 - po - pu, 0, 1)
B["y"] = np.where(B.actual > B.line, 1.0, np.where(B.actual < B.line, 0.0, np.nan))
B["era"] = np.where(B.provider == 100, "DraftKings 2026", np.where(B.game_date < "2025-08-01", "ESPN BET 2024-25", "ESPN BET fall 2025"))
B["late"] = B.updated > B.start; B["month"] = B.game_date.dt.strftime("%Y-%m")
B = B.sort_values(["game_date", "game_id", "player_id"]).reset_index(drop=True)

# ---------- anchor, refit monthly on earlier months only
def fit_anchor(q, pm, y, sc=.10):                                # logit p = logit q + c + w*(logit pm - logit q), shrunk to c=0, w=0
    lq, x = logit(q), np.c_[np.ones(len(q)), logit(pm) - logit(q)]; b = np.zeros(2); R = np.diag([1 / sc ** 2, 1 / .30 ** 2])
    for _ in range(30):
        p = sigmoid(lq + x @ b); s = np.linalg.solve((x * (p * (1 - p))[:, None]).T @ x + R, x.T @ (y - p) - R @ b); b += s
        if abs(s).max() < 1e-8: break
    return b
B["pa"] = np.nan; W = {}; B["oneway"] = B.dec_under.isna()          # one-way prices still contain the book's cut, so they get their own fit
for (mk, ow), z in B.groupby(["market", "oneway"]):
    for mo in sorted(z.month.unique()):
        tr = z[(z.month < mo) & z.y.notna()]
        if len(tr) < WARMUP: continue
        b = fit_anchor(tr.q.to_numpy(), tr.pm.to_numpy(), tr.y.to_numpy(), .5 if ow else .10); b[1] = np.clip(b[1], 0, 1); W[mk + ("_oneway" if ow else "")] = b
        te = z.index[z.month == mo]; lq = logit(B.q[te]); B.loc[te, "pa"] = sigmoid(lq + b[0] + b[1] * (logit(B.pm[te]) - lq))

THIS_MONTH = now_utc().strftime("%Y-%m"); LIVE = {}      # anchors for the live site: everything before this month
for mk in LIVE_RULES:
    tr = B[(B.market == mk) & ~B.oneway & B.y.notna() & (B.month < THIS_MONTH)]
    LIVE[mk] = [float(x) for x in fit_anchor(tr.q.to_numpy(), tr.pm.to_numpy(), tr.y.to_numpy())]; LIVE[mk][1] = min(max(LIVE[mk][1], 0), 1)

# ---------- bets
def settle(z, side):
    d = z.dec_over if side == "over" else z.dec_under; w = z.y == (1 if side == "over" else 0)
    return np.where(z.y.isna(), 0.0, np.where(w, d - 1, -1.0))
rows = []
for side in ("over", "under"):
    z = B[B.pa.notna() & (B.dec_under.notna() if side == "under" else True)].copy(); d = z.dec_over if side == "over" else z.dec_under
    for c in ("a", "p"):
        p = z["pa" if c == "a" else "pm"]; p = p if side == "over" else 1 - p; z["ev_" + c] = (1 - z.push) * (p * d - 1)
    z["side"], z["dec"], z["pl"] = side, d, settle(z, side); rows.append(z)
C = pd.concat(rows).reset_index(drop=True)
ERAS = ["ESPN BET 2024-25", "ESPN BET fall 2025", "DraftKings 2026"]
def stats(z):
    n = len(z)
    if not n: return dict(n=0, roi=np.nan, se=np.nan, z=np.nan, w=0)
    t = z.groupby("game_id").pl.agg(["sum", "size"]); roi = z.pl.mean(); se = np.sqrt((((t["sum"] - roi * t["size"]) ** 2).sum())) / n     # props in one game move together
    return dict(n=n, roi=roi, se=se, z=roi / se if se > 0 else 0, w=float((z.pl > 0).mean()))
def verdict(z):
    s = stats(z); e = stats(z[z.provider != 100]); d = stats(z[z.provider == 100])
    if s["n"] < 150 or min(e["n"], d["n"]) < 40: return "too few bets", s, e, d
    both = e["roi"] > 0 and d["roi"] > 0
    return ("PROVEN" if both and s["z"] >= 2.5 and s["n"] >= 300 else "PROMISING" if both and s["z"] >= 1.5 else "no edge"), s, e, d
tests, best = [], []
for mk in MARKETS:
    for side in ("under", "over"):
        z = C[(C.market == mk) & (C.side == side)]
        for nm, c, th in RULES:
            b = z[z["ev_" + c].between(th, MAX_EV)]
            if len(b) < 30: continue
            v, s, e, d = verdict(b); tests.append(dict(market=mk, side=side, rule=nm, verdict=v, **s, era={x: stats(b[b.era == x]) for x in ERAS}))
T = pd.DataFrame(tests)

# ---------- report
pc = lambda x: "–" if x != x else f"{100*x:+.1f}%"
cell = lambda s: "–" if not s["n"] else f"{pc(s['roi'])} ({s['n']:,})"
md = lambda rows, cols: pd.DataFrame(rows, columns=cols).to_markdown(index=False, disable_numparse=True)
o = []; good = T[T.verdict.isin(["PROVEN", "PROMISING"])] if len(T) else T
head = "PASS" if len(T) and (T.verdict == "PROVEN").any() else "BORDERLINE" if len(good) else "FAIL"
exp_luck = len(T) * (1 - norm.cdf(2.5))
o += [f"# NHL props backtest: **{head}**", "", f"Prices: {B.game_date.min():%b %d, %Y} to {B.game_date.max():%b %d, %Y} · {B.game_id.nunique():,} games · {len(B):,} graded props · every bet 1u at ESPN's last price, one sportsbook.", ""]
o += ["**PROVEN** = profitable at ESPN BET *and* DraftKings, 300+ bets, z ≥ 2.5. **PROMISING** = profitable at both, z ≥ 1.5. "
      f"{len(T)} rules were tested, so luck alone would produce about {exp_luck:.1f} with z ≥ 2.5 if the true ROI were zero.", ""]
o += ["## 1. Rules that passed", ""]
o += [md([[MARKETS[t.market], t.side, t.rule, t.verdict, f"{t.n:,}", f"{100*t.w:.1f}%", f"{pc(t.roi)} ± {100*t.se:.1f}", f"{t.z:.1f}"] + [cell(t.era[x]) for x in ERAS] for t in good.sort_values("z", ascending=False).itertuples()],
         ["Market", "Side", "Rule", "Verdict", "Bets", "Win %", "ROI", "z"] + ERAS) if len(good) else "None.", ""]
o += ["## 2. Betting every line blind (no model)", ""]
bl = []
for mk in MARKETS:
    for side in ("over", "under"):
        z = B[(B.market == mk) & (B.dec_under.notna() if side == "under" else True)].copy(); z["pl"] = settle(z, side); s = stats(z)
        if s["n"]: bl.append([MARKETS[mk], side, f"{s['n']:,}", f"{pc(s['roi'])} ± {100*s['se']:.1f}"] + [cell(stats(z[z.era == x])) for x in ERAS])
o += [md(bl, ["Market", "Side", "Bets", "ROI"] + ERAS), ""]
o += ["## 3. Does the model know something the line doesn't?", "", "Log loss, lower is better. **w** = weight the line-anchored blend puts on the model (0 = ignore it).", ""]
ac = []
for mk, ow in [(m, w) for m in MARKETS for w in (False, True)]:
    z = B[(B.market == mk) & (B.oneway == ow) & B.pa.notna() & B.y.notna()]; key = mk + ("_oneway" if ow else "")
    if len(z) < 100: continue
    ll = lambda p: -(z.y * np.log(p) + (1 - z.y) * np.log(1 - p)); dd = ll(z.q) - ll(z.pa); se = dd.groupby(z.game_id).sum().std() * np.sqrt(z.game_id.nunique()) / len(z)
    ac.append([MARKETS[mk] + (" (one-way)" if ow else ""), f"{len(z):,}", f"{ll(z.q).mean():.4f}", f"{ll(z.pm).mean():.4f}", f"{ll(z.pa).mean():.4f}", f"{dd.mean()/se:+.1f}", f"{W[key][1]:.2f}", f"{W[key][0]:+.2f}"])
o += [md(ac, ["Market", "Props", "Line", "Model", "Blend", "Blend vs. line (z)", "w", "Shift"]), "", "*One-way* = DraftKings lists no under, so the *Line* column still includes the book's cut.", ""]
o += ["## 4. Every rule", ""]
if len(T): o += [md([[MARKETS[t.market], t.side, t.rule, t.verdict, f"{t.n:,}", f"{pc(t.roi)} ± {100*t.se:.1f}", f"{t.z:.1f}"] + [cell(t.era[x]) for x in ERAS] for t in T.itertuples()], ["Market", "Side", "Rule", "Verdict", "Bets", "ROI", "z"] + ERAS), ""]
o += ["## 5. Fewer, better bets", "", "Every market pooled, one bet per player, anchored EV ≥ 3%, keeping only the top N each night.", ""]
z = C[C.ev_a.between(.03, MAX_EV)].sort_values("ev_a", ascending=False).drop_duplicates(["game_id", "player_id"]); z["rk"] = z.groupby("game_date").ev_a.rank(ascending=False, method="first")
o += [md([[f"Top {n}" if n < 999 else "All", f"{s['n']:,}", f"{s['n']/max(1,z.game_date.nunique()):.1f}", f"{pc(s['roi'])} ± {100*s['se']:.1f}", f"{s['z']:.1f}"] + [cell(stats(q[q.era == x])) for x in ERAS] for n in (3, 5, 8, 12, 20, 999) for q in [z[z.rk <= n]] for s in [stats(q)]], ["Per night", "Bets", "Avg / night", "ROI", "z"] + ERAS), ""]
o += ["**ROI by size of edge** (does a bigger edge really pay more?)", ""]
ev = [(.0, .03), (.03, .05), (.05, .08), (.08, .12), (.12, .40)]
o += [md([[f"{100*l:.0f}–{100*h:.0f}%", side] + [f"{s['n']:,}", f"{pc(s['roi'])} ± {100*s['se']:.1f}"] for l, h in ev for side in ("under", "over") for s in [stats(C[(C.side == side) & (C.ev_a >= l) & (C.ev_a < h)])] if s["n"]], ["Anchored EV", "Side", "Bets", "ROI"]), ""]
o += ["## 6. Data health", ""]
h = [["ESPN games with props", f"{health['games']:,}"], ["Matched to a box score", f"{health['games_matched']/max(1,health['games']):.1%}"], ["Player didn't play / no match (void)", f"{health['props_no_player']:.1%}"], ["Two lines for one player (dropped)", f"{health['ambiguous_dropped']:.1%}"], ["Impossible price (dropped)", f"{health['bad_price_dropped']:.1%}"]]
o += [md(h, ["Check", "Result"]), "", "**In-game price check.** Prices stamped after puck drop should predict results no better than earlier ones. A slope well above 1 means in-game odds leaked in, so don't trust that row.", ""]
lk = []
for era in ERAS:
    for mk in MARKETS:
        z = B[(B.era == era) & (B.market == mk) & B.y.notna()]
        if len(z) < 150: continue
        r = [era, MARKETS[mk], f"{len(z):,}", f"{z.game_id.nunique():,}", f"{z.late.mean():.0%}"]
        for q in (z[~z.late], z[z.late]):
            if len(q) < 150 or q.y.nunique() < 2: r.append("–"); continue
            x = np.c_[np.ones(len(q)), logit(q.q)]; b = np.array([0., 1.])
            for _ in range(25): p = sigmoid(x @ b); b += np.linalg.solve((x * (p * (1 - p))[:, None]).T @ x + 1e-6 * np.eye(2), x.T @ (q.y - p))
            p = sigmoid(x @ b); cv = np.linalg.inv((x * (p * (1 - p))[:, None]).T @ x + 1e-6 * np.eye(2)); r.append(f"{b[1]:.2f} ± {np.sqrt(cv[1,1]):.2f}{' ⚠' if b[1] - 2.5*np.sqrt(cv[1,1]) > 1.05 else ''}")
        lk.append(r)
o += [md(lk, ["Era", "Market", "Props", "Games", "Stamped after puck drop", "Slope before", "Slope after"]), ""]
o += ["## 7. Projection accuracy", "", md([[MARKETS[k.split("_")[0]], k.split("_")[1], f"{v['mae']:.3f}", f"{v['mae_avg']:.3f}", f"{100*v['bias']:+.1f}%"] for k, v in info["models"].items()], ["Market", "Season", "Model error", "Player-average error", "Bias"]), ""]
(REPORTS / "props_report.md").write_text("\n".join(o))
keep = ["game_date", "era", "game_id", "team", "opp", "player", "market", "side", "line", "dec", "mu", "q", "pm", "pa", "ev_a", "ev_p", "actual", "pl"]
C[(C.ev_a.between(.03, MAX_EV)) | (C.ev_p.between(.10, MAX_EV))][keep].to_csv(REPORTS / "props_bets.csv.gz", index=False, float_format="%.4f")
base = {}
for mk, r in LIVE_RULES.items():
    z = C[(C.market == mk) & (C.side == "under") & C.ev_a.between(r["ev"], MAX_EV) & (C.game_date < LAUNCH)]
    fall24 = z.game_date.between("2024-10-01", "2025-01-14")
    base[mk] = {k: stats(q) for k, q in dict(all=z, espnbet=z[z.provider != 100], dk=z[z.provider == 100], ex_fall24=z[~fall24]).items()}
(DATA / "live_model.json").write_text(json.dumps(dict(month=THIS_MONTH, anchors=LIVE, base=base), indent=1, default=float))
(DATA / "backtest.json").write_text(json.dumps(dict(verdict=head, anchors={k: [float(x) for x in v] for k, v in W.items()}, health=health, rules=tests), default=float))
print("\n".join(o[:14]))
