"""One simulated evening: afternoon run, prices move, puck drop, next-morning grading."""
import sys; sys.path.insert(0, "tests"); from replay import *
tmp = pathlib.Path(tempfile.mkdtemp()); [shutil.copy(real / f, tmp) for f in ("athletes.json", "live_model.json")]
day = sys.argv[1]
S, L = run(day, "16:00", tmp); n1 = [p for p in S["plays"]]; pl = [p for p in n1 if p["status"] == "play"]; print("AFTERNOON", len(pl), "plays")
assert len(pl) == len(n1); assert [p["rank"] for p in sorted(pl, key=lambda p: -p["last"]["ev"])] == list(range(1, len(pl) + 1))
top = pl and max(pl, key=lambda p: p["last"]["ev"]); aid = [a for a, v in json.loads((real/"athletes.json").read_text()).items() if v[0] == top["name"]]
def crash(P): m = P.athlete_id.isin(aid) & (P.market == top["market"]); P.loc[m, "dec_under"] = 1.45; P.loc[m, "dec_over"] = 2.75; return P
S, L = run(day, "18:00", tmp, crash); q = [p for p in S["plays"] if p["key"] == top["key"]][0]; print("PRICE MOVED", q["name"], q["status"], q["last"]["price"]); assert q["status"] == "faded"
S, L = run(day, "04:30", tmp, crash); c = [p for p in S["plays"] if p["counted"]]; print("LATE: locked", len(c)); assert len(c) == len(pl) - 1 and q["key"] not in [p["key"] for p in c]
nxt = (dt.date.fromisoformat(day) + dt.timedelta(1)).isoformat(); S, L = run(nxt, "14:15", tmp); d = [p for p in S["plays"] if p["date"] == day]
print("MORNING", [(p["name"], p["market"], p["last"]["line"], p.get("actual"), p["result"], p["counted"]) for p in d]); assert all(p["result"] for p in d)
print({k: (v["tracker"]["bets"], v["tracker"]["units"], round(v["pooled"]["z"], 2), v["live"]) for k, v in S["status"].items()})
shutil.copy(tmp / "site.json", "/tmp/site_morning.json"); print("NIGHT TEST PASSED")
