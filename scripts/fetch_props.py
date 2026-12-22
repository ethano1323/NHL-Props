"""Step 2: every ESPN player-prop price since Feb 2024 -> data/props_YYYY.parquet  (resumes where it stopped)

Uses the LAST price ESPN shows, never the opener: ESPN's 2024-25 "open" field holds in-game odds.
"""
import re, json, time, threading, argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
import pandas as pd, requests
from common import *
H = "https://sports.core.api.espn.com/v2/sports/hockey/leagues/nhl"
TYPES = {1: "pts", 2: "ast", 41: "goal", 42: "sog", 43: "ppp", 44: "blk", 45: "sav", 230: "goal"}
MILE = {335: "ppp"}                                   # DraftKings lists PP points only as one-way "1+"
SPANS = [("2024-02-20", "2024-06-30"), ("2024-10-04", "2025-06-30"), ("2025-10-07", ESPNBET_LAST), ("2026-04-14", "2026-06-30"), ("2026-09-25", None)]
local = threading.local()

def J(url):
    if not hasattr(local, "s"): local.s = requests.Session()
    for k in range(5):
        try:
            r = local.s.get(url, timeout=30)
            if r.ok: return r.json()
            if r.status_code == 404: return {}
        except (requests.RequestException, ValueError): pass
        time.sleep(1.5 * (k + 1))
    return None                                       # None = ESPN failed (retry on the next run)

def parse_items(items, provider):
    """ESPN items -> one row per player/market/line: (athlete, market, line, dec_over, dec_under, updated, n_lines)"""
    g = {}
    for i, x in enumerate(items):
        t = int((x.get("type") or {}).get("id") or 0)
        m = TYPES.get(t) or MILE.get(t)
        ref = ((x.get("athlete") or {}).get("$ref")) or ""
        a = re.search(r"athletes/(\d+)", ref)
        if not m or not a: continue
        cur = x.get("current") or {}
        dec = american_to_dec(((x.get("odds") or {}).get("american") or {}).get("value"))
        line = (cur.get("target") or {}).get("value")
        if t in MILE: line = (line or 1) - 0.5
        if t == 230: line = 0.5
        if line is None or not dec == dec: continue
        side = "o" if (cur.get("over") or t in (230, 335)) else "u" if cur.get("under") else None
        g.setdefault((a.group(1), m), {}).setdefault(float(line), []).append((side, dec, x.get("lastUpdated") or "", t))
    out = []
    for (a, m), lines in g.items():
        good = []
        if m in ("goal", "ppp"): lines = {k: v for k, v in lines.items() if k == 0.5}   # 2+ goal lines are not "anytime"
        for ln, L in lines.items():
            o = [z for z in L if z[0] == "o"]; u = [z for z in L if z[0] == "u"]
            if not o and not u and len(L) == 2: o, u = [L[0]], [L[1]]      # DraftKings: over is always listed first
            if len(o) == 1 and len(u) == 1: good.append((ln, o[0][1], u[0][1], max(o[0][2], u[0][2])))
            elif len(o) == 1 and not u and o[0][3] in (230, 335): good.append((ln, o[0][1], float("nan"), o[0][2]))
        for z in good: out.append((a, m) + z + (len(lines),))
    return out

def game(eid):
    e = J(f"{H}/events/{eid}")
    if e is None: return None
    if not e.get("date"): return []
    start = e["date"]; d = start[:10]
    et = (datetime.fromisoformat(start.replace("Z", "+00:00")) - timedelta(hours=5)).date().isoformat()
    teams = sorted({NICK[w] for w in plain(e.get("name", "")).split() if w in NICK})
    pids = [58, 59] if et < ESPNBET_LAST else [100]
    rows = []
    for pid in pids:
        p = J(f"{H}/events/{eid}/competitions/{eid}/odds/{pid}/propBets?limit=1000")
        if p is None: return None
        rows = parse_items(p.get("items") or [], pid)
        if rows: break
    return [(eid, et, start, "|".join(teams), pid) + r for r in rows]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refetch", action="store_true"); a = ap.parse_args()
    state = DATA / "props_done.json"
    done = {} if a.refetch or not state.exists() else json.loads(state.read_text())
    today = (datetime.now(timezone.utc) - timedelta(hours=5)).date()   # Eastern
    days = []
    for lo, hi in SPANS:
        d, end = date.fromisoformat(lo), min(date.fromisoformat(hi) if hi else today, today - timedelta(days=1))
        while d <= end: days.append(d.isoformat()); d += timedelta(days=1)
    todo_days = [d for d in days if d not in done]
    print(f"{len(days)} dates, {len(todo_days)} to fetch")
    if todo_days and J(f"{H}/seasons") is None: stop("ESPN didn't answer. Run the workflow again later; finished dates are kept.")
    cols = ["event_id", "game_date", "start", "teams", "provider", "athlete_id", "market", "line", "dec_over", "dec_under", "updated", "n_lines"]
    def day(d):
        ev = J(f"{H}/events?limit=60&dates={d.replace('-', '')}")
        if ev is None: return d, None
        ids = [re.search(r"events/(\d+)", i["$ref"]).group(1) for i in ev.get("items", [])]
        res = [game(i) for i in ids]
        return d, None if any(r is None for r in res) else ([z for r in res for z in r], len(ids))
    failed = 0
    for k in range(0, len(todo_days), 60):            # save after every 60 dates
        chunk, new = todo_days[k:k + 60], []
        with ThreadPoolExecutor(8) as ex:
            for d, r in ex.map(day, chunk):
                if r is None: failed += 1; continue
                new += r[0]; done[d] = r[1]
        if new:
            n = pd.DataFrame(new, columns=cols)
            n["season"] = n.game_date.str[:4].astype(int) + (n.game_date.str[5:7].astype(int) >= 8)
            for y, z in n.groupby("season"):
                f = DATA / f"props_{y}.parquet"
                old = [pd.read_parquet(f)] if f.exists() and not (a.refetch and k == 0) else []
                pd.concat(old + [z]).drop_duplicates(["event_id", "athlete_id", "market", "line"], keep="last").to_parquet(f, index=False)
        state.write_text(json.dumps(done))
        print(f"  {chunk[-1]}: {len(new):,} props")
    if todo_days and failed == len(todo_days): stop("ESPN blocked or failed on every date. Send Claude this message.")
    if failed: print(f"::warning::{failed} dates failed; run again to fill them in")
    # athlete names
    af = DATA / "athletes.json"; ath = json.loads(af.read_text()) if af.exists() else {}
    P = pd.concat([pd.read_parquet(f) for f in sorted(DATA.glob("props_2*.parquet"))])
    need = [i for i in P.athlete_id.unique() if i not in ath]
    with ThreadPoolExecutor(8) as ex:
        for i, x in zip(need, ex.map(lambda i: J(f"{H}/athletes/{i}"), need)):
            if x and x.get("fullName"): ath[i] = [x["fullName"], (x.get("position") or {}).get("abbreviation", "")]
    af.write_text(json.dumps(ath, ensure_ascii=False))
    print(f"props {len(P):,} | games {P.event_id.nunique():,} | players named {len(ath):,}")
if __name__ == "__main__": main()
