"""Simulated evening on real prices: sent = logged, fades stay, questionable teammates wait. Usage: python tests/night.py 2026-10-15"""
import sys; sys.path.insert(0, "tests"); from replay import *
day = sys.argv[1]; nxt = (dt.date.fromisoformat(day) + dt.timedelta(1)).isoformat(); ath = json.loads((real / "athletes.json").read_text())
def fresh(): t = pathlib.Path(tempfile.mkdtemp()); [shutil.copy(real / f, t) for f in ("athletes.json", "live_model.json")]; return t
get = lambda S, k: [p for p in S["plays"] if p["key"] == k][0]
# 1. a price crash after the alert: still logged at the alert price
tmp = fresh(); S, L = run(day, "16:00", tmp); pl = S["plays"]; assert pl and all(p["counted"] and p["bet"] == p["first"] for p in pl)
top = max(pl, key=lambda p: p["last"]["ev"]); aid = [a for a, v in ath.items() if v[0] == top["name"]]
def crash(P): m = P.athlete_id.isin(aid) & (P.market == top["market"]); P.loc[m, "dec_under"] = 1.45; P.loc[m, "dec_over"] = 2.75; return P
S, L = run(day, "18:00", tmp, crash); q = get(S, top["key"]); assert not q["ok"] and q["counted"] and q["bet"]["price"] == top["first"]["price"] and not q["close_ok"]
def gone(P): return P[~(P.athlete_id.isin(aid) & (P.market == top["market"]))]
S, L = run(day, "19:00", tmp, gone); assert get(S, top["key"])["counted"]                    # DraftKings pulls it: still logged
S, L = run(day, "04:30", tmp, crash); S, L = run(nxt, "14:15", tmp); q = get(S, top["key"]); d = [p for p in S["plays"] if p["date"] == day]
assert all(p["result"] and p["counted"] for p in d); assert q["result"] in "WLV" and (q["result"] != "W" or abs(q["profit"] - (q["bet"]["dec"] - 1)) < 1e-9)
print("1 PASS: every alert logged and graded at its alert price |", top["name"], q["bet"]["price"], "->", q["last"]["price"], q["result"])
# 2. a questionable 20+ minute defenseman
import live as L0; s = pd.read_parquet(real / "box" / "skaters.parquet"); s["game_date"] = pd.to_datetime(s.game_date); s = s[s.game_date < pd.Timestamp(day)]
full = {v: k for k, v in common.NICK.items()}; cand = None
for p in sorted(pl, key=lambda p: p["last"]["ev"]):
    if p["market"] != "sav": continue
    ks = L0.key_defensemen(s, [("XXX", ("a", "b"), "x", "q", "")]).get(p["team"], [])
    if ks: cand = (p, ks[0]); break
p0, D = cand; team = full[p0["team"]]; row = lambda st, date=day: [(team, D["name"], st, date)]
played = ((lambda b: ((b.player_id == D["id"]) & (b.game_date.astype(str).str[:10] == day)).any())(pd.read_parquet(real / "box" / "skaters.parquet")))
print("2 test case:", p0["name"], "waiting on", D["name"], "| really played:", played)
for st, want in (("Day-To-Day", None), ("Active", True), ("Out", None)):
    tmp = fresh(); S, L = run(day, "16:00", tmp, inj=row("Day-To-Day")); a = get(S, p0["key"]); assert a["status"] == "pending" and a["counted"] is None and "ev_out" in a["last"] and a["last"]["ev_out"] < a["last"]["ev"]
    assert all(x["counted"] for x in S["plays"] if x["team"] != p0["team"])
    S, L = run(day, "18:00", tmp, inj=row(st)); a = get(S, p0["key"]); print("  ", st, "->", a["status"], a.get("why"), f"EV {a['last']['ev']:+.3f} if out {a['last']['ev_out']:+.3f}")
    if st == "Day-To-Day":
        assert a["status"] == "pending"; run(day, "04:30", tmp, inj=row(st)); S, L = run(nxt, "14:15", tmp); a = get(S, p0["key"]); print("   box score ->", a["status"], a["why"], a["result"]); assert a["status"] == ("play" if played or a["last"]["ev_out"] >= .05 else "dropped")
    elif st == "Active": assert a["status"] == "play" and a["counted"] and a["bet"]["ts"] == a["last"]["ts"]
    else: assert a["status"] == ("play" if a["last"]["ev_out"] >= .05 else "dropped") and a["counted"] == (a["status"] == "play")
S, L = run(day, "16:00", fresh(), inj=row("Day-To-Day", "2026-09-01")); assert get(S, p0["key"])["status"] == "play"; print("3 PASS: stale injury reports are ignored")
S, L = run(day, "16:00", fresh(), inj=row("Out")); assert get(S, p0["key"])["status"] == "play"; print("NIGHT TEST PASSED")
