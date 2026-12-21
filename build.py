"""Builds analysis tables for one virus directory produced by collect.py. Frozen at registration."""
import json, math, collections, os, pycountry
FIX = {"Reunion": "RE", "Curacao": "CW", "Saint Martin": "MF", "Virgin Islands": "VI", "East Timor": "TL", "USA": "US", "Viet Nam": "VN", "Russia": "RU", "South Korea": "KR", "North Korea": "KP", "Laos": "LA", "Iran": "IR", "Tanzania": "TZ", "Bolivia": "BO", "Venezuela": "VE", "Cote d'Ivoire": "CI", "Democratic Republic of the Congo": "CD", "Republic of the Congo": "CG", "Taiwan": "TW", "Turkey": "TR", "Brunei": "BN", "Micronesia": "FM", "Cape Verde": "CV", "Syria": "SY", "Czech Republic": "CZ", "Moldova": "MD", "Macedonia": "MK", "Swaziland": "SZ", "Burma": "MM", "Gambia": "GM", "Bahamas": "BS", "West Bank": "PS", "Gaza Strip": "PS", "Kosovo": "XK"}
TERR = {"RE": "FR", "GP": "FR", "MQ": "FR", "GF": "FR", "YT": "FR", "NC": "FR", "PF": "FR", "MF": "FR", "BL": "FR", "PM": "FR", "WF": "FR", "PR": "US", "VI": "US", "GU": "US", "AS": "US", "MP": "US", "VG": "GB", "KY": "GB", "AI": "GB", "MS": "GB", "TC": "GB", "BM": "GB", "GI": "GB", "FK": "GB", "CW": "NL", "AW": "NL", "SX": "NL", "BQ": "NL", "HK": "CN", "MO": "CN", "GL": "DK", "FO": "DK", "CK": "NZ", "NU": "NZ"}
EXCLUDE = ("synthetic construct", "vaccine strain", "laboratory strain", "lab strain")
def iso(name):
    if not name: return None
    if name in FIX: return FIX[name]
    try: return pycountry.countries.lookup(name).alpha_2
    except LookupError: return None
def sov(code, territories_to_sovereign=True): return TERR.get(code, code) if territories_to_sovereign else code
def load(d, territories_to_sovereign=True):
    recs = {}
    for l in open(f"{d}/records.jsonl"):
        r = json.loads(l); r["iso"] = sov(iso(r["country"]), territories_to_sovereign); r["sub_iso"] = sov(iso(r["sub_country"]), territories_to_sovereign)
        r["year"] = int(r["release"][:4]) if r["release"] else None; r["cyear"] = int(r["collection"][:4]) if r["collection"][:4].isdigit() else None
        recs[r["acc"]] = r
    L = json.load(open(f"{d}/links.json")); A = {tuple(x) for x in L["A"]}; B = {tuple(x) for x in L["B"]}
    return recs, A, B, json.load(open(f"{d}/openalex.json"))
def completeness(recs):
    """Share of records with country and collection date by release year, and panel start by the 3-year rolling rule."""
    n = collections.Counter(); ok = collections.Counter()
    for r in recs.values():
        if r["year"]: n[r["year"]] += 1; ok[r["year"]] += bool(r["iso"] and r["cyear"])
    ys = sorted(n); roll = {y: sum(ok[k] for k in (y - 1, y, y + 1)) / max(1, sum(n[k] for k in (y - 1, y, y + 1))) for y in ys}
    start = next((y for y in ys if all(roll[k] >= 0.8 for k in ys if k >= y)), None)
    return {"by_year": {y: round(ok[y] / n[y], 3) for y in ys}, "rolling": {y: round(v, 3) for y, v in roll.items()}, "panel_start": start}
def authors(oa, p, ts=True):
    return [{"pos": x["pos"], "c": {sov(k, ts) for k in x["countries"]}} for x in oa.get(p, {}).get("authors", []) if x["countries"]]
def paper_country_units(recs, links, oa, ts=True):
    """One row per paper and country of collection: any domestic author, first/last domestic, fractional domestic."""
    seen = {}; 
    for p, a in links:
        r = recs.get(a)
        if not r or not r["iso"]: continue
        au = authors(oa, p, ts)
        if not au: continue
        has = [r["iso"] in x["c"] for x in au]
        seen[(p, r["iso"])] = {"paper": p, "country": r["iso"], "pub_year": oa[p].get("year"), "any": any(has), "first_last": any(h for h, x in zip(has, au) if x["pos"] in ("first", "last")), "frac": sum(has) / len(au)}
    return list(seen.values())
def retention_cells(recs, links, oa, ts=True, min_records=5):
    """Country x cohort year (release year) retention ratio at the authorship stage, with asinh transform."""
    recn = collections.Counter((r["iso"], r["year"]) for r in recs.values() if r["iso"] and r["year"]); rtot = collections.Counter()
    for (c, y), n in recn.items(): rtot[y] += n
    credit = collections.Counter(); tot = collections.Counter(); seen = set()
    for p, a in links:
        r = recs.get(a)
        if not r or not r["iso"] or not r["year"] or (p, r["year"]) in seen: continue
        au = authors(oa, p, ts)
        if not au: continue
        seen.add((p, r["year"]))
        for x in au:
            for k in x["c"]: credit[(k, r["year"])] += 1 / len(au) / len(x["c"]); tot[r["year"]] += 1 / len(au) / len(x["c"])
    out = []
    for (c, y), n in recn.items():
        if n < min_records or not tot[y]: continue
        ratio = (credit[(c, y)] / tot[y]) / (n / rtot[y]); out.append({"country": c, "year": y, "records": n, "ratio": ratio, "y": math.asinh(ratio)})
    return out
def deposit_control(recs):
    k = [r for r in recs.values() if r["iso"] and r["sub_iso"]]
    return {"known": len(k), "external": sum(r["iso"] != r["sub_iso"] for r in k)}
def summary(d, ts=True):
    recs, A, B, oa = load(d, ts); reuse = A - B
    def s(links):
        u = paper_country_units(recs, links, oa, ts); n = len(u)
        return {"units": n, "any_pct": round(100 * sum(x["any"] for x in u) / n, 1), "first_last_pct": round(100 * sum(x["first_last"] for x in u) / n, 1), "frac_pct": round(100 * sum(x["frac"] for x in u) / n, 1)} if n else {"units": 0}
    return {"records": len(recs), "excluded_terms": sum(any(t in (r.get("geo", "") + r.get("sub_aff", "")).lower() for t in EXCLUDE) for r in recs.values()),
            "completeness_start": completeness(recs)["panel_start"], "deposit": deposit_control(recs), "first_publication": s(B), "reuse": s(reuse), "all": s(A | B), "cells": len(retention_cells(recs, reuse, oa, ts))}
if __name__ == "__main__":
    import sys; print(json.dumps(summary(sys.argv[1]), indent=1))
