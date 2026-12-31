"""Live job, every 30 minutes: DraftKings prices from ESPN -> projections -> plays, grading, Discord, data/site.json

Two frozen rules: goalie saves UNDER and blocked shots UNDER, anchored EV >= 5% at DraftKings' price, 1u each.
Every play sent to Discord is logged at that price and stays logged. The one exception: a play whose team has a questionable
20+ minute defenseman waits until he is ruled in or out, then is logged or dropped.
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
INJ = "https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/injuries"
KEY_MIN, MAX_GAP = 20, 5       # a "major teammate" = defenseman averaging 20+ minutes who has missed at most 4 straight games
BUMP = dict(blk=(1.07, 1.03), sav=(1.03, 1.014))     # measured 2023-26: other defensemen's blocks / his goalie's saves in his first game out, then games 2-5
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

def fetch_injuries():
    """[(team, name key, name, 'q' or 'out', report date)]; None if ESPN's report didn't load. Day-To-Day counts as questionable."""
    j = F.J(INJ)
    if not j or not isinstance(j.get("injuries"), list): return None
    out = []
    for t in j["injuries"]:
        tm = [NICK[w] for w in plain(t.get("displayName", "")).split() if w in NICK]
        for x in t.get("injuries") or []:
            nm = (x.get("athlete") or {}).get("displayName"); st = (x.get("status") or "").lower()
            if not nm or not tm or st in ("active", "available", "probable"): continue
            out.append((tm[0], name_key(nm), nm, "out" if any(w in st for w in ("out", "reserve", "doubtful", "suspen")) else "q", (x.get("date") or "")[:10]))
    return out or None                                         # an empty report means the feed broke: someone is always hurt

def key_defensemen(s, inj):
    """{team: [dict(id, name, status, gap)]} for regular 20+ minute defensemen. gap 1 = he played the team's last game."""
    out = {}; cur = s[s.season == CUR]
    if inj is None: return out
    for tm, z in cur.groupby("team_abbrev"):
        days = np.sort(z.game_date.unique()); d = z[z.position == "D"]
        for pid, q in d.groupby("player_id"):
            q = q.sort_values("game_date"); last = q.game_date.iloc[-1]; gap = int((days > np.datetime64(last)).sum()) + 1
            if len(q) < 5 or gap > MAX_GAP or q.toi.tail(10).mean() < KEY_MIN: continue
            hit = [x for x in inj if x[0] == tm and x[1] == name_key(q.player_name.iloc[-1])]
            if hit and hit[0][4] and hit[0][4] < str(last.date()): hit = []         # he has played since the report: old news
            out.setdefault(tm, []).append(dict(id=int(pid), name=hit[0][2] if hit else q.player_name.iloc[-1], status=hit[0][3] if hit else "in", gap=gap))
    return out

def summarize(v, close=False):
    """close=False: every play sent, at the price in the alert. close=True: plays still at 5%+ at puck drop, at that price (how the backtest counts)."""
    v = [p for p in v if p.get("close_ok")] if close else v; r, f = ("close_result", "close_profit") if close else ("result", "profit")
    pr = np.array([p[f] for p in v if p.get(r) in ("W", "L")]); n = len(pr)
    return dict(bets=n, w=int((pr > 0).sum()), l=int((pr < 0).sum()), units=float(pr.sum()), roi=float(pr.mean()) if n else None, se=float(pr.std(ddof=1) / np.sqrt(n)) if n > 1 else None)

def status(log, model):
    out = {}
    for mk, r in LIVE_RULES.items():
        v = [p for p in log.values() if p["market"] == mk and p.get("counted") and p.get("result")]; t, c = summarize(v), summarize(v, True); d = model["base"][mk]["dk"]
        n = d["n"] + c["bets"]; roi = (d["n"] * d["roi"] + c["units"]) / n; se = np.sqrt((d["n"] * d["se"]) ** 2 + (c["bets"] * (c["se"] or 0)) ** 2) / n
        z = roi / se; live = t["bets"] >= r["track"] and (t["roi"] or -1) > 0 and z >= POOLED_Z
        out[mk] = dict(live=bool(live), tracker=t, close=c, track_min=r["track"], pooled=dict(bets=n, roi=roi, se=se, z=z), z_min=POOLED_Z, base=model["base"][mk])
    return out

def settle(p):
    """Grade at the alert price (the record) and at the last price before puck drop (for comparison)."""
    def one(b):
        a = p["actual"]; r = "W" if a < b["line"] else "V" if a == b["line"] else "L"
        return r, {"W": b["dec"] - 1, "V": 0.0, "L": -1.0}[r]
    if p.get("actual") is None: p.update(result="V", profit=0.0, close_result="V", close_profit=0.0); return
    p["result"], p["profit"] = one(p.get("bet") or p["last"]); p["close_result"], p["close_profit"] = one(p["last"])

def migrate(log, sent):
    """Plays logged before v1.2: every play that was sent counts, at the price in its alert."""
    for p in log.values():
        if "close_ok" in p: continue
        p["close_ok"] = p.get("status") == "play"; p["bet"] = p["first"]
        if p["key"] in sent: p["counted"], p["status"] = True, "play"
        p["locked"] = p["date"] < str(now_utc().astimezone(ET).date()) or datetime.fromisoformat(p["start"]) <= now_utc()
        if p.get("result"): settle(p)

def grade(log, s, g, today):
    have = {(str(d)[:10], h) for d, h in zip(s.game_date, s.home_team_abbr)}
    act = {("blk", str(d)[:10], i): v for d, i, v in zip(s.game_date, s.player_id, s.blk)}
    st = g[g.starter]; act.update({("sav", str(d)[:10], i): v for d, i, v in zip(st.game_date, st.player_id, st.sav)})
    for p in log.values():
        if p.get("result") or not (p["locked"] or p["date"] < str(today)): continue
        if (p["date"], p["game"].split(" @ ")[1]) in have:
            if p["status"] == "pending":                       # never ruled in or out before puck drop: the box score decides
                sat = [w for w in p["wait"] if ("blk", p["date"], w["id"]) not in act]; decide(p, sat, p["last"])
            a = act.get((p["market"], p["date"], p["player_id"])); p["actual"] = None if a is None else float(a)
            if a is None: p["note"] = "didn't start" if p["market"] == "sav" else "didn't play"
            settle(p)
        elif (today - pd.Timestamp(p["date"]).date()).days > 6:
            if p["status"] == "pending": p.update(status="dropped", counted=False, why="no box score")
            p.update(actual=None, note="postponed / no box score"); settle(p)

def decide(p, sat, snap):
    """A waiting play after its questionable teammates are ruled in or out: log it at this price, or drop it."""
    ev = snap["ev_out"] if sat else snap["ev"]; names = ", ".join(w["name"] for w in (sat or p["wait"])); ok = p["ok"] and LIVE_RULES[p["market"]]["ev"] <= ev <= MAX_EV
    p["why"] = f"{names} {'out' if sat else 'in'}, edge {ev:+.1%}"
    if ok: p.update(status="play", counted=True, bet=dict(snap, ev=ev), close_ok=True)
    else: p.update(status="dropped", counted=False, close_ok=False)
    return ok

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
    l = p["last"]; alt = " · ".join(f"U{a['line']:g} at {a['bet_at']}" for a in l["alts"]); w = ", ".join(x["name"] for x in p.get("wait") or [])
    rule = LIVE_RULES[p["market"]]["ev"]
    return (f"{'⏳' if p['status'] == 'pending' else '🟢' if st[p['market']]['live'] else '📄'} **#{p['rank']} {p['name']} U{l['line']:g} {NAMES[p['market']]}** {l['price']} DK · {p['game']} {datetime.fromisoformat(p['start']).astimezone(CT):%-I:%M %p} CT\n"
            f"   EV {(p['bet']['ev'] if p.get('bet') and p['bet']['ts'] == l['ts'] else l['ev']):+.1%} · proj {l['mu']:.1f} · bet at **{l['bet_at']} or better** · other lines: {alt}"
            + (f"\n   Waiting on {w} (questionable). If he plays, it's a bet. If he sits, " + ("it's still a bet" if l["ev_out"] >= rule else "skip it") + f" (EV {l['ev_out']:+.1%})" if p["status"] == "pending" else "")
            + ("\n   ⚠ two goalies listed for his team: confirm he starts" if p.get("unclear") else "") + ("\n   ⚠ he's listed day-to-day himself" if p.get("self_q") else ""))

def main():
    t = now_utc(); today = t.astimezone(ET).date(); stamp = t.astimezone(CT).isoformat(timespec="minutes")
    model = rd(DATA / "live_model.json", None)
    if not model: stop("data/live_model.json is missing. Run the 'Props backtest' workflow once first.")
    s = pd.read_parquet(BOX / "skaters.parquet"); g = pd.read_parquet(BOX / "goalies.parquet")
    for d in (s, g): d["game_date"] = pd.to_datetime(d.game_date)
    log, al = rd(LOG, {}), rd(ALERTS, dict(sent=[], final=[], recaps=[])); migrate(log, set(al["sent"])); grade(log, s, g, today)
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
    # ---- plays. Sent = logged at that price, for good. Only exception: a questionable 20+ minute defenseman on his team.
    inj = fetch_injuries() if any(datetime.fromisoformat(i["start"]) > t for i in info) else []; keyd = key_defensemen(s, inj)
    day_to_day = {(x[0], x[1]) for x in inj or [] if x[3] == "q"}
    starters = pd.Series([(r["game_id"], r["team"]) for r in rows if r["market"] == "sav"], dtype=object).value_counts()
    posn = s.drop_duplicates("player_id", keep="last").set_index("player_id").position; new, yes, no = [], [], []
    for r in rows:
        key = f"{r['game_id']}:{r['market']}:{r['player_id']}"; mk = r["market"]; ok = LIVE_RULES[mk]["ev"] <= r["ev"] <= MAX_EV
        r["key"] = key; r["started"] = datetime.fromisoformat(r["start"]) <= t
        r["unclear"] = bool(mk == "sav" and starters.get((r["game_id"], r["team"]), 0) > 1)
        if r["started"] or (not ok and key not in log): continue
        mates = [d for d in keyd.get(r["team"], []) if d["id"] != r["player_id"] and (mk == "sav" or posn.get(r["player_id"]) == "D")]
        snap = dict(ts=stamp, line=r["line"], dec=r["dec_under"], price=dec_to_american(r["dec_under"]), ev=r["ev"], mu=r["mu"], p_under=r["p_under"], q_under=r["q_under"], bet_at=r["bet_at"], alts=r["alts"], updated=r["updated"])
        def if_out(who):                                       # what the edge becomes if he sits
            k = max(BUMP[mk][0 if d["gap"] == 1 else 1] for d in who); i = (mk, r["game_id"], r["player_id"])
            z = price(r, r["mu"] * k, float(P.alpha[i]), RAT[CUR], model["anchors"][mk]); return z["ev"]
        p = log.get(key)
        if p is None:
            wait = [dict(id=d["id"], name=d["name"], gap=d["gap"]) for d in mates if d["status"] == "q"]
            p = log[key] = dict(key=key, date=str(today), start=r["start"], game=r["game"], team=r["team"], opp=r["opp"], player_id=int(r["player_id"]), name=r["name"], market=mk, first=snap, result=None, wait=wait, locked=False, close_ok=False)
            p.update(dict(status="pending", counted=None) if wait else dict(status="play", counted=True, bet=snap)); new.append(p)
        if p.get("wait"): snap["ev_out"] = if_out(p["wait"])
        p.update(last=snap, ok=bool(ok), unclear=r["unclear"], start=r["start"], self_q=(r["team"], name_key(r["name"])) in day_to_day)
        if p["status"] == "play": p["close_ok"] = bool(ok)
        elif p["status"] == "pending" and inj is not None:
            now = {d["id"]: d["status"] for d in keyd.get(p["team"], [])}; ids = [w for w in p["wait"] if now.get(w["id"], "out") == "q"]
            if not ids:                                        # everyone has been ruled in or out
                sat = [w for w in p["wait"] if now.get(w["id"], "out") == "out"]
                if sat: snap["ev_out"] = if_out(sat)
                (yes if decide(p, sat, snap) else no).append(p)
    live_keys = {r["key"] for r in rows}; tonight = [p for p in log.values() if p["date"] == str(today)]
    for p in log.values():
        if p["locked"]: continue
        if p["date"] < str(today) or datetime.fromisoformat(p["start"]) <= t: p["locked"] = True
        elif p["key"] not in live_keys: p["ok"] = False; p["close_ok"] = False       # DraftKings pulled the prop
    for i, p in enumerate(sorted([p for p in tonight if p["status"] != "dropped"], key=lambda p: -p["last"]["ev"])):
        if not p["locked"]: p["rank"] = i + 1                                  # frozen at puck drop
    st = status(log, model); up = sorted([p for p in tonight if not p["locked"] and p["status"] != "dropped"], key=lambda p: -p["last"]["ev"])
    # ---- Discord: new plays (= logged), teammate rulings, a final list before puck drop, a morning recap
    a, b = [p for p in new if p["status"] == "play"], [p for p in new if p["status"] == "pending"]; al["sent"] += [p["key"] for p in new]
    if a: discord("**New NHL props** (1u each, logged to the tracker)\n" + "\n".join(say(p, st) for p in a))
    if b: discord("**Waiting on a teammate** (not logged yet)\n" + "\n".join(say(p, st) for p in b))
    if yes: discord("**Confirmed after teammate news** (logged to the tracker)\n" + "\n".join(f"{say(p, st)}\n   ✅ {p['why']}" for p in yes))
    if no: discord("**Removed after teammate news** (not logged)\n" + "\n".join(f"⛔ {p['name']} U{p['last']['line']:g} {NAMES[p['market']]}: {p['why']}" for p in no))
    soon = [p for p in up if p["key"] not in al["final"] and datetime.fromisoformat(p["start"]) - t <= timedelta(minutes=75)]
    rest = [p for p in soon if p not in new and p not in yes]
    if rest:
        L = [say(p, st) if p["ok"] else f"⛔ {p['name']} U{p['last']['line']:g} {NAMES[p['market']]}: edge is gone at {p['last']['price']}, don't bet it now" + (f" (tracker keeps U{p['bet']['line']:g} at {p['bet']['price']})" if p.get("bet") else "") for p in rest]
        discord("**Final prices before puck drop**\n" + "\n".join(L))
    al["final"] += [p["key"] for p in soon]
    for back in range(4, 0, -1):
        y = str(today - timedelta(days=back)); yd = [p for p in log.values() if p["date"] == y and p["status"] != "dropped"]
        if not yd or y in al["recaps"] or not all(p.get("result") for p in yd): continue
        z = summarize(yd); allz = summarize([p for p in log.values() if p.get("counted") and p.get("result")])
        discord(f"**NHL props recap {y}**: {z['w']}-{z['l']}, {z['units']:+.2f}u\n" + "\n".join(f"{dict(W='✅', L='❌', V='➖')[p['result']]} {p['name']} U{p['bet']['line']:g} {NAMES[p['market']]} {p['bet']['price']}: {p.get('note') or format(p['actual'], 'g')}" for p in yd)
                + f"\nTracker: {allz['w']}-{allz['l']}, {allz['units']:+.2f}u"); al["recaps"].append(y)
    al = {k: v[-2000:] for k, v in al.items()}
    latest = s.game_date.max().date(); warn = []
    if (today - latest).days > STALE_DAYS and info: warn.append(f"Box scores stop at {latest}. Projections may be stale, so be careful tonight.")
    if inj is None: warn.append("ESPN's injury report didn't load, so questionable teammates weren't checked this time.")
    if info and not props and any(datetime.fromisoformat(i["start"]) > t for i in info): warn.append("DraftKings hasn't posted saves or blocked-shot props yet.")
    wr(LOG, log); wr(ALERTS, al)
    mon = {}
    for p in log.values():
        if p.get("counted") and p.get("result"): mon.setdefault(p["date"][:7], []).append(p)
    wr(SITE, dict(updated=stamp, today=str(today), box_latest=str(latest), games_left=[i["start"] for i in info if datetime.fromisoformat(i["start"]) > t], warnings=warn, unmatched=miss, top=TOP, rules=LIVE_RULES, status=st, model_month=model["month"], games=info,
        props=sorted([{k: v for k, v in r.items() if k not in ("dec_over",)} for r in rows], key=lambda r: -r["ev"]), plays=sorted(log.values(), key=lambda p: (p["date"], p["start"]), reverse=True)[:600], monthly={m: summarize(v) for m, v in sorted(mon.items())}))
    print(f"{len(info)} games | {len(rows)} props priced | {sum(p['status'] == 'play' for p in up)} plays, {sum(p['status'] == 'pending' for p in up)} waiting | new {len(new)} | unmatched {miss[:8]} | box to {latest}")
if __name__ == "__main__": main()
