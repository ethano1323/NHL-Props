"""Reader test on real ESPN responses captured Dec 21, 2026 (trimmed), plus the resume logic with a fake ESPN."""
import sys, json, tempfile, pathlib; sys.path.insert(0, "scripts")
import fetch_props as F, common, pandas as pd
def it(a, t, price, line, side=None, up="2025-11-16T04:18Z"):
    c = {"target": {"value": line}} if line is not None else {}
    if side: c[side] = {"american": price}
    return {"athlete": {"$ref": f"http://x/seasons/2026/athletes/{a}?lang=en"}, "type": {"id": str(t)}, "odds": {"american": {"value": price, "open": "-9999"}}, "lastUpdated": up, "current": c}
bet = F.parse_items([it(3114, 43, "+180", .5, "over"), it(3114, 43, "-250", .5, "under"), it(3124, 43, "-300", .5, "under"), it(3124, 43, "+210", .5, "over"),
    it(3852, 42, "-130", 2.5, "over"), it(3852, 42, "Even", 2.5, "under"), it(2563060, 42, "-170", 2.5, "under"), it(2563060, 42, "-170", 3.5, "under"), it(2563060, 42, "+135", 2.5, "over"), it(2563060, 42, "+135", 3.5, "over"),
    it(5407, 41, "+1200", .5, "over"), it(5407, 41, "-10000", .5, "under"), it(5407, 41, "+9000", 1.5, "over")], 58)
d = {(a, m, l): (round(o, 3), round(u, 3), n) for a, m, l, o, u, _, n in bet}
assert d[("3114", "ppp", .5)] == (2.8, 1.4, 1) and d[("3124", "ppp", .5)] == (3.1, 1.333, 1)      # sides read from labels, not order
assert d[("3852", "sog", 2.5)] == (1.769, 2.0, 1) and d[("2563060", "sog", 2.5)][2] == 2          # 'Even' + two-line flag
assert d[("5407", "goal", .5)][2] == 1
dk = F.parse_items([it(5509, 42, "+125", 2.5), it(5509, 42, "-165", 2.5), it(2554903, 230, "+2000", None), it(77, 335, "+150", 1)], 100)
d = {(a, m, l): (o, u) for a, m, l, o, u, _, n in dk}
assert round(d[("5509", "sog", 2.5)][0], 2) == 2.25 and round(d[("5509", "sog", 2.5)][1], 3) == 1.606
assert d[("2554903", "goal", .5)][0] == 21 and d[("2554903", "goal", .5)][1] != d[("2554903", "goal", .5)][1] and d[("77", "ppp", .5)][0] == 2.5
for full, box in [("Elias N. Pettersson", "E. Pettersson"), ("J.T. Miller", "J. Miller"), ("Joel Eriksson Ek", "J. Eriksson Ek"), ("Tim Stutzle", "T. Stützle"), ("K'Andre Miller", "K. Miller"), ("Jean-Gabriel Pageau", "J. Pageau"), ("Luca Del Bel Belluz", "L. Del Bel Belluz"), ("Trevor van Riemsdyk", "T. van Riemsdyk")]:
    assert common.name_key(full) == common.name_key(box), (full, common.name_key(full), common.name_key(box))
# resume + failure handling
tmp = pathlib.Path(tempfile.mkdtemp()); F.DATA = tmp; F.SPANS = [("2025-11-15", "2025-11-16")]; fail = {"on": True}
def J(u):
    if u.endswith("/seasons"): return {}
    if "dates=20251115" in u: return {"items": [{"$ref": "http://x/events/401802634?l"}]}
    if "dates=20251116" in u: return None if fail["on"] else {"items": []}
    if "propBets" in u: return {"items": [it(3852, 42, "-130", 2.5, "over"), it(3852, 42, "+100", 2.5, "under")]}
    if "/events/" in u: return {"date": "2025-11-16T01:00Z", "name": "Edmonton Oilers at Carolina Hurricanes"}
    return {"fullName": "Zach Hyman", "position": {"abbreviation": "LW"}}
F.J = J; sys.argv = ["x"]; F.main(); assert list(json.loads((tmp / "props_done.json").read_text())) == ["2025-11-15"]
fail["on"] = False; F.main(); r = pd.read_parquet(tmp / "props_2026.parquet"); assert len(r) == 1 and r.teams[0] == "CAR|EDM" and r.game_date[0] == "2025-11-15" and r.provider[0] == 58
print("ALL READER TESTS PASS")
