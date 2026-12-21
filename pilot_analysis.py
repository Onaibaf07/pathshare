import json, collections, math, statistics as st, pycountry
recs = {}
for l in open("pilot/records.jsonl"):
    r = json.loads(l); recs[r["acc"]] = r
L = json.load(open("pilot/links.json")); A = {tuple(x) for x in L["A"]}; B = {tuple(x) for x in L["B"]}; U = A | B
oa = json.load(open("pilot/openalex.json"))
FIX = {"Reunion": "RE", "Curacao": "CW", "Saint Martin": "MF", "Virgin Islands": "VI", "East Timor": "TL", "USA": "US", "Viet Nam": "VN", "Russia": "RU", "South Korea": "KR", "Laos": "LA", "Iran": "IR", "Tanzania": "TZ", "Bolivia": "BO", "Venezuela": "VE", "Cote d'Ivoire": "CI", "Democratic Republic of the Congo": "CD", "Republic of the Congo": "CG", "Taiwan": "TW", "Turkey": "TR", "Brunei": "BN", "Micronesia": "FM", "Cape Verde": "CV", "Syria": "SY", "Czech Republic": "CZ"}
TERR = {"RE": "FR", "GP": "FR", "MQ": "FR", "GF": "FR", "YT": "FR", "NC": "FR", "PF": "FR", "MF": "FR", "BL": "FR", "PR": "US", "VI": "US", "GU": "US", "AS": "US", "VG": "GB", "KY": "GB", "AI": "GB", "MS": "GB", "TC": "GB", "BM": "GB", "CW": "NL", "AW": "NL", "SX": "NL", "BQ": "NL", "HK": "CN", "MO": "CN"}
def iso(name):
    if not name: return None
    if name in FIX: return FIX[name]
    try: return pycountry.countries.lookup(name).alpha_2
    except LookupError: return None
unm = collections.Counter()
for r in recs.values():
    r["iso"] = iso(r["country"]); r["iso_sov"] = TERR.get(r["iso"], r["iso"])
    if r["country"] and not r["iso"]: unm[r["country"]] += 1
out = {"records": len(recs), "unmapped_country_names": dict(unm.most_common(8)),
       "links": {"A": len(A), "B": len(B), "both": len(A & B), "union": len(U)},
       "papers": {"A": len({p for p, _ in A}), "B": len({p for p, _ in B}), "union": len({p for p, _ in U})},
       "records_linked": {"A": len({a for _, a in A}), "B": len({a for _, a in B}), "union": len({a for _, a in U})},
       "papers_in_openalex": sum(1 for p in {p for p, _ in U} if p in oa)}
def units(links, key):
    s = set()
    for p, a in links:
        c = recs[a][key]
        if c and p in oa and any(x["countries"] for x in oa[p]["authors"]): s.add((p, c))
    return s
def summarize(us, sov):
    n = d = fl = 0; f = 0.0; by = collections.defaultdict(lambda: [0, 0, 0.0])
    for p, c in us:
        au = [x for x in oa[p]["authors"] if x["countries"]]
        cs = lambda x: {TERR.get(k, k) for k in x["countries"]} if sov else set(x["countries"])
        has = [c in cs(x) for x in au]
        n += 1; d += any(has); fl += any(h for h, x in zip(has, au) if x["pos"] in ("first", "last")); fr = sum(has) / len(au); f += fr
        by[c][0] += 1; by[c][1] += any(has); by[c][2] += fr
    return n, d, fl, f, by
for label, key, sov in (("territories_separate", "iso", False), ("territories_to_sovereign", "iso_sov", True)):
    n, d, fl, f, by = summarize(units(U, key), sov)
    out[label] = {"paper_country_units": n, "countries": len(by), "any_domestic_author_pct": round(100 * d / n, 1), "first_or_last_domestic_pct": round(100 * fl / n, 1), "mean_fractional_domestic_pct": round(100 * f / n, 1)}
# route comparison on the main coding
for lab, ls in (("A_only", A), ("B_only", B)):
    n, d, fl, f, by = summarize(units(ls, "iso_sov"), True); out[lab] = {"units": n, "any_domestic_pct": round(100 * d / n, 1)}
n, d, fl, f, by = summarize(units(U, "iso_sov"), True)
# retention ratio (authorship stage) by country: share of fractional authorship credit / share of records
rec_n = collections.Counter(r["iso_sov"] for r in recs.values() if r["iso_sov"]); R = sum(rec_n.values())
credit = collections.Counter()
for p in {p for p, _ in U}:
    if p not in oa: continue
    au = [x for x in oa[p]["authors"] if x["countries"]]
    for x in au:
        for k in {TERR.get(k, k) for k in x["countries"]}: credit[k] += 1 / len(au) / len(x["countries"])
C = sum(credit.values())
rat = {c: (credit[c] / C) / (rec_n[c] / R) for c in rec_n if rec_n[c] >= 20}
lr = [math.log(v) for v in rat.values() if v > 0]
out["retention_authorship"] = {"countries_ge20_records": len(rat), "zero_credit": sum(1 for v in rat.values() if v == 0), "median_ratio": round(st.median(rat.values()), 2), "sd_log_ratio": round(st.pstdev(lr), 2),
    "lowest": sorted(((round(v, 2), c, rec_n[c]) for c, v in rat.items()))[:8], "highest": sorted(((round(v, 2), c, rec_n[c]) for c, v in rat.items()))[-6:]}
out["by_country_top"] = sorted(((v[0], c, round(100 * v[1] / v[0]), round(100 * v[2] / v[0])) for c, v in by.items()), reverse=True)[:15]
# stage 1: deposit control
k = [r for r in recs.values() if r["iso_sov"] and iso(r["sub_country"])]
ext = [r for r in k if TERR.get(iso(r["sub_country"]), iso(r["sub_country"])) != r["iso_sov"]]
out["deposit"] = {"known": len(k), "external": len(ext), "pct": round(100 * len(ext) / len(k), 1)}
json.dump(out, open("pilot/pilot_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))
