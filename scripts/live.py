"""Live job, every 30 minutes: DraftKings prices from ESPN -> projections -> plays, grading, Discord, data/site.json

Two frozen rules: goalie saves UNDER and blocked shots UNDER, anchored EV >= 5% at DraftKings' price, 1u each.
Every qualifying play counts. Plays are ranked by EV each night, and the top 8 are marked and tracked separately.
"""
import json, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
import re
import fetch_props as F
from project import project
from common import *
CT, ET = ZoneInfo("America/Chicago"), ZoneInfo("America/New_York")
TOP = 8; STALE_DAYS = 3; POOLED_Z = 2.0
LOG, ALERTS, SITE = DATA / "live_plays.json", DATA / "live_alerts.json", DATA / "site.json"
rd = lambda p, d: json.loads(p.read_text()) if p.exists() else d
wr = lambda p, x: p.write_text(json.dumps(x, indent=0, default=float, ensure_ascii=False))
NAMES = {"sav": "saves", "blk": "blocked shots"}

def fetch_tonight(day):
    """Rows like props_YYYY.parquet for today's games (yesterday's still-running games are already locked)."""
    ev = F.J(f"{F.H}/events?limit=60&dates={day.strftime('%Y%m%d')}")
    if ev is None: stop("ESPN didn't answer. The next scheduled run will try again.")
    ids = [re.search(r"events/(\d+)", i["$ref"]).group(1) for i in ev.get("items", [])]
    def one(i):
        e = F.J(f"{F.H}/events/{i}") or {}
        p = F.J(f"{F.H}/events/{i}/competitions/{i}/odds/100/propBets?limit=1000") or {}
        return i, e.get("date"), e.get("name", ""), F.parse_items(p.get("items") or [], 100)
    with ThreadPoolExecutor(6) as ex: return list(ex.map(one, ids))

def live_rows(games, s, g, day, ath):
    """Match prop players to NHL ids and add tonight's games to the box-score tables (stats unknown)."""
    cur = pd.concat([s[s.season >= CUR - 1][["player_id", "player_name", "team_abbrev", "position", "game_date"]],
                     g[g.season >= CUR - 1][["player_id", "player_name", "team_abbrev", "game_date"]].assign(position="G")])
    last = cur.sort_values("game_date").drop_duplicates("player_id", keep="last")
    k = last.player_name.map(name_key); last = last.assign(k1=[x[0] for x in k], k2=[x[1] for x in k], grp=np.where(last.position.isin(["D", "G"]), last.position, "F"))
    props, sk, gl, info, miss = [], [], [], [], set()
    for eid, start, name, items in games:
        w = [NICK[x] for x in plain(name).split() if x in NICK]
        if not start or len(w) != 2: continue
        away, home = w; gid = int(eid); st = datetime.fromisoformat(start.replace("Z", "+00:00"))
        info.append(dict(id=eid, start=st.isoformat(), away=away, home=home, props=sum(i[1] in LIVE_RULES for i in items)))
        base = dict(game_id=gid, season=CUR, game_date=pd.Timestamp(day), game_type="R", home_team_abbr=home, away_team_abbr=away, toi=0.0)
        z0 = dict(sog=0, blk=0, ast=0, pts=0, goal=0, ppp=0.0)
        for t in (away, home):                             # placeholder rows so team factors exist even with no props up
            for j, pos in enumerate("CD"): sk.append(dict(base, team_abbrev=t, home_away="x", player_id=-(gid * 10 + j + (2 if t == home else 0)), player_name="x", position=pos, **z0))
            gl.append(dict(base, team_abbrev=t, home_away="x", player_id=-(gid * 10 + (2 if t == home else 0)), player_name="x", starter=True, sav=0, shots_against=0))
        seen = set()
        for a, m, line, do, du, upd, nl in items:
            if m not in LIVE_RULES or nl > 1 or not du == du: continue
            nm = ath.get(a)
            if not nm: miss.add(a); continue
            i, l = name_key(nm[0]); gp = "D" if nm[1] == "D" else "G" if nm[1] == "G" else "F"
            c = last[(last.k2 == l) & last.team_abbrev.isin([away, home])]; c1 = c[c.k1 == i]
            if len(c1) > 1: c1 = c1[c1.grp == gp]
            if len(c1) == 0 and len(c) == 1 and c.grp.iloc[0] == gp: c1 = c
            if len(c1) != 1 or (m == "sav") != (c1.grp.iloc[0] == "G"): miss.add(nm[0]); continue
            r = c1.iloc[0]
            if (m, r.player_id) not in seen:
                seen.add((m, r.player_id)); row = dict(base, team_abbrev=r.team_abbrev, home_away="x", player_id=r.player_id, player_name=r.player_name)
                if m == "sav": gl.append(dict(row, starter=True, sav=0, shots_against=0))
                elif not any(q["player_id"] == r.player_id and q["game_id"] == gid for q in sk): sk.append(dict(row, position=r.position, **z0))
            props.append(dict(game_id=gid, player_id=r.player_id, name=nm[0], market=m, line=line, dec_over=do, dec_under=du, updated=upd, start=st.isoformat(),
                              team=r.team_abbrev, opp=home if r.team_abbrev == away else away, game=f"{away} @ {home}"))
    return props, pd.DataFrame(sk), pd.DataFrame(gl), info, sorted(miss)

def price(p, mu, alpha, ratios, anchor):
    """Same math as backtest.py. Returns None for a price the backtest would have thrown out."""
    hold = 1 / p["dec_over"] + 1 / p["dec_under"]; q = 1 / p["dec_over"] / hold; mk = p["market"]
    if not 1.0 <= hold <= 1.16 or not .15 <= q <= .85 or (mk == "sav" and not 12 <= p["line"] <= 45): return None
    def model(line):
        o, u = prob_over_under(mk, mu, alpha, line, ratios); return min(max(o / (o + u), .005), .995), max(0.0, 1 - o - u)
    pm, push = model(p["line"]); pa = sigmoid(logit(q) + anchor[0] + anchor[1] * (logit(pm) - logit(q))); need = LIVE_RULES[mk]["ev"]
    worst = lambda pu, ps: (1 + need / (1 - ps)) / pu       # worst decimal price that still clears the EV bar
    shift = logit(pa) - logit(pm); alts = []
    for ln in (p["line"] - 1, p["line"] + 1):               # books often hang a different number: fair price there too
        if ln < .5: continue
        o, ps = model(ln); alts.append(dict(line=ln, bet_at=dec_to_american(worst(1 - sigmoid(logit(o) + shift), ps))))
    ev = (1 - push) * ((1 - pa) * p["dec_under"] - 1)
    return dict(mu=mu, q_under=1 - q, p_under=1 - pa, ev=ev, bet_at=dec_to_american(worst(1 - pa, push)), alts=alts)

def summarize(v):
    pr = np.array([p["profit"] for p in v if p["result"] in ("W", "L")]); n = len(pr)
    return dict(bets=n, w=int((pr > 0).sum()), l=int((pr < 0).sum()), units=float(pr.sum()), roi=float(pr.mean()) if n else None, se=float(pr.std(ddof=1) / np.sqrt(n)) if n > 1 else None)

def status(log, model):
    out = {}
    for mk, r in LIVE_RULES.items():
        t = summarize([p for p in log.values() if p["market"] == mk and p.get("counted") and p.get("result")]); d = model["base"][mk]["dk"]
        n = d["n"] + t["bets"]; roi = (d["n"] * d["roi"] + t["units"]) / n; se = np.sqrt((d["n"] * d["se"]) ** 2 + (t["bets"] * (t["se"] or 0)) ** 2) / n
        z = roi / se; live = t["bets"] >= r["track"] and (t["roi"] or -1) > 0 and z >= POOLED_Z
        out[mk] = dict(live=bool(live), tracker=t, track_min=r["track"], pooled=dict(bets=n, roi=roi, se=se, z=z), z_min=POOLED_Z, base=model["base"][mk])
    return out

def grade(log, s, g, today):
    have = {(str(d)[:10], h) for d, h in zip(s.game_date, s.home_team_abbr)}
    act = {("blk", str(d)[:10], i): v for d, i, v in zip(s.game_date, s.player_id, s.blk)}
    st = g[g.starter]; act.update({("sav", str(d)[:10], i): v for d, i, v in zip(st.game_date, st.player_id, st.sav)})
    for p in log.values():
        if p.get("result"): continue
        if (p["date"], p["game"].split(" @ ")[1]) in have:
            a = act.get((p["market"], p["date"], p["player_id"]))
            if a is None: p.update(result="V", profit=0.0, note="didn't start" if p["market"] == "sav" else "didn't play")
            else:
                res = "W" if a < p["last"]["line"] else "V" if a == p["last"]["line"] else "L"
                p.update(result=res, actual=float(a), profit={"W": p["last"]["dec"] - 1, "V": 0.0, "L": -1.0}[res])
        elif (today - pd.Timestamp(p["date"]).date()).days > 6: p.update(result="V", profit=0.0, note="postponed / no box score")

def discord(text):
    url = os.environ.get("DISCORD_WEBHOOK_URL")
    if not url: print("(no webhook set)\n" + text); return
    parts, cur = [], ""                                       # Discord allows 2,000 characters a message: split between plays
    for ln in re.split(r"\n(?! )", text):
        if len(cur) + len(ln) > 1900: parts.append(cur); cur = ""
        cur += ("\n" if cur else "") + ln
    for m in parts + [cur]:
        try:
            urllib.request.urlopen(urllib.request.Request(url, json.dumps({"content": m}).encode(), {"Content-Type": "application/json", "User-Agent": "nhl-props"}), timeout=20).read(); time.sleep(1)
        except Exception as e: print("Discord failed:", e)

def say(p, st):
    l = p["last"]; alt = " · ".join(f"U{a['line']:g} at {a['bet_at']}" for a in l["alts"])
    return (f"{'🟢' if st[p['market']]['live'] else '📄'} **#{p['rank']} {p['name']} U{l['line']:g} {NAMES[p['market']]}** {l['price']} DK · {p['game']} {datetime.fromisoformat(p['start']).astimezone(CT):%-I:%M %p} CT\n"
            f"   EV {l['ev']:+.1%} · proj {l['mu']:.1f} · bet at **{l['bet_at']} or better** · other lines: {alt}"
            + ("\n   ⚠ two goalies listed for his team: confirm he starts" if p.get("unclear") else ""))

def main():
    t = now_utc(); today = t.astimezone(ET).date(); stamp = t.astimezone(CT).isoformat(timespec="minutes")
    model = rd(DATA / "live_model.json", None)
    if not model: stop("data/live_model.json is missing. Run the 'Props backtest' workflow once first.")
    s = pd.read_parquet(BOX / "skaters.parquet"); g = pd.read_parquet(BOX / "goalies.parquet")
    for d in (s, g): d["game_date"] = pd.to_datetime(d.game_date)
    log, al = rd(LOG, {}), rd(ALERTS, dict(sent=[], final=[], recaps=[])); grade(log, s, g, today)
    s, g = s[s.game_date < pd.Timestamp(today)], g[g.game_date < pd.Timestamp(today)]
    games = fetch_tonight(today); af = DATA / "athletes.json"; ath = rd(af, {})
    need = {i[0] for G in games for i in G[3] if i[1] in LIVE_RULES and i[0] not in ath}
    for a in need:
        x = F.J(f"{F.H}/athletes/{a}")
        if x and x.get("fullName"): ath[a] = [x["fullName"], (x.get("position") or {}).get("abbreviation", "")]
    if need: af.write_text(json.dumps(ath, ensure_ascii=False))
    props, sk, gl, info, miss = live_rows(games, s, g, today, ath); rows = []
    if props:
        P, _, RAT = project(pd.concat([s, sk]), pd.concat([g, gl]), markets=list(LIVE_RULES), years=[CUR], cutoff=today)
        P = P[P.game_date == pd.Timestamp(today)].set_index(["market", "game_id", "player_id"]); P = P[~P.index.duplicated()]
        for p in props:
            k = (p["market"], p["game_id"], p["player_id"])
            if k not in P.index: miss.append(p["name"]); continue           # fewer than 5 career games in the data
            r = price(p, float(P.mu[k]), float(P.alpha[k]), RAT[CUR], model["anchors"][p["market"]])
            if r: rows.append(dict(p, **r))
    # ---- plays: rank tonight's qualifying unders; started games keep their slot
    starters = pd.Series([(r["game_id"], r["team"]) for r in rows if r["market"] == "sav"], dtype=object).value_counts()
    for r in rows:
        key = f"{r['game_id']}:{r['market']}:{r['player_id']}"; ok = LIVE_RULES[r["market"]]["ev"] <= r["ev"] <= MAX_EV
        r["key"] = key; r["started"] = datetime.fromisoformat(r["start"]) <= t
        r["unclear"] = bool(r["market"] == "sav" and starters.get((r["game_id"], r["team"]), 0) > 1)
        if r["started"] or (not ok and key not in log): continue
        snap = dict(ts=stamp, line=r["line"], dec=r["dec_under"], price=dec_to_american(r["dec_under"]), ev=r["ev"], mu=r["mu"], p_under=r["p_under"], q_under=r["q_under"], bet_at=r["bet_at"], alts=r["alts"], updated=r["updated"])
        p = log.setdefault(key, dict(key=key, date=str(today), start=r["start"], game=r["game"], team=r["team"], opp=r["opp"], player_id=int(r["player_id"]), name=r["name"], market=r["market"], first=snap, result=None, counted=None))
        p["last"], p["ok"], p["unclear"], p["start"] = snap, bool(ok), r["unclear"], r["start"]
    live_keys = {r["key"] for r in rows}
    tonight = [p for p in log.values() if p["date"] == str(today)]
    for p in tonight:                                                        # lock at puck drop
        if p["counted"] is None and datetime.fromisoformat(p["start"]) <= t: p["counted"] = p.get("status") == "play"
        elif p["counted"] is None and p["key"] not in live_keys: p["ok"] = False   # DraftKings pulled the prop
    for p in log.values():
        if p["counted"] is None and p["date"] < str(today): p["counted"] = p.get("status") == "play"
    opn = sorted([p for p in tonight if p["counted"] is None], key=lambda p: -p["last"]["ev"])
    for p in opn: p["status"] = "play" if p["ok"] else "faded"
    ranked = sorted([p for p in tonight if p["counted"] or p in opn and p["ok"]], key=lambda p: -p["last"]["ev"])
    for i, p in enumerate(ranked):
        if p["counted"] is None: p["rank"] = i + 1                             # frozen at puck drop
    st = status(log, model); plays = [p for p in opn if p["status"] == "play"]
    # ---- Discord: new plays, a final list before puck drop, a morning recap
    new = [p for p in plays if p["key"] not in al["sent"]]
    if new: discord("**New NHL props** (1u each)\n" + "\n".join(say(p, st) for p in new)); al["sent"] += [p["key"] for p in new]
    soon = [p for p in opn if p["key"] in al["sent"] and p["key"] not in al["final"] and datetime.fromisoformat(p["start"]) - t <= timedelta(minutes=75)]
    if soon:
        L = [f"⛔ {p['name']} U{p['first']['line']:g} {NAMES[p['market']]}: edge is gone, skip it" if p["status"] == "faded" else say(p, st) for p in soon]
        discord("**Final prices before puck drop**\n" + "\n".join(L)); al["final"] += [p["key"] for p in soon]
    y = str(today - timedelta(days=1)); yd = [p for p in log.values() if p["date"] == y and p["counted"]]
    if yd and y not in al["recaps"] and all(p.get("result") for p in yd):
        z = summarize(yd); allz = summarize([p for p in log.values() if p.get("counted") and p.get("result")])
        discord(f"**NHL props recap {y}**: {z['w']}-{z['l']}, {z['units']:+.2f}u\n" + "\n".join(f"{dict(W='✅', L='❌', V='➖')[p['result']]} {p['name']} U{p['last']['line']:g} {NAMES[p['market']]} {p['last']['price']}: {p.get('note') or format(p['actual'], 'g')}" for p in yd)
                + f"\nTracker: {allz['w']}-{allz['l']}, {allz['units']:+.2f}u"); al["recaps"].append(y)
    al = {k: v[-2000:] for k, v in al.items()}
    latest = s.game_date.max().date(); warn = []
    if (today - latest).days > STALE_DAYS and info: warn.append(f"Box scores stop at {latest}. Projections may be stale, so be careful tonight.")
    if info and not props and any(datetime.fromisoformat(i["start"]) > t for i in info): warn.append("DraftKings hasn't posted saves or blocked-shot props yet.")
    wr(LOG, log); wr(ALERTS, al)
    mon = {}
    for p in log.values():
        if p.get("counted") and p.get("result"): mon.setdefault(p["date"][:7], []).append(p)
    wr(SITE, dict(updated=stamp, today=str(today), box_latest=str(latest), warnings=warn, unmatched=miss, top=TOP, rules=LIVE_RULES, status=st, model_month=model["month"], games=info,
        props=sorted([{k: v for k, v in r.items() if k not in ("dec_over",)} for r in rows], key=lambda r: -r["ev"]), plays=sorted(log.values(), key=lambda p: (p["date"], p["start"]), reverse=True)[:600], monthly={m: summarize(v) for m, v in sorted(mon.items())}))
    print(f"{len(info)} games | {len(rows)} props priced | {len(plays)} plays | new {len(new)} | unmatched {miss[:8]} | box to {latest}")
if __name__ == "__main__": main()
