"""Collection for one virus taxon: INSDC records (NCBI Virus), two record-paper routes, author countries."""
import json, sys, time, re, urllib.parse, concurrent.futures as cf
import requests
S = requests.Session(); S.headers["User-Agent"] = "pathshare/0.1 (academic study)"
def get(url, tries=4, **kw):
    for k in range(tries):
        try:
            r = S.get(url, timeout=90, **kw)
            if r.status_code == 200: return r
            if r.status_code == 429: time.sleep(2 + 2 * k)
        except Exception: time.sleep(1 + k)
    return None
def records(taxon, out):
    tok, n = None, 0
    with open(out, "w") as f:
        while True:
            u = f"https://api.ncbi.nlm.nih.gov/datasets/v2/virus/taxon/{taxon}/dataset_report?page_size=1000" + (f"&page_token={urllib.parse.quote(tok)}" if tok else "")
            j = get(u).json()
            for x in j.get("reports", []):
                geo = (x.get("location") or {}).get("geographic_location", "")
                f.write(json.dumps({"acc": x["accession"].split(".")[0], "release": (x.get("release_date") or "")[:10],
                    "collection": (x.get("isolate") or {}).get("collection_date", ""), "geo": geo, "country": geo.split(":")[0].strip(),
                    "sub_country": (x.get("submitter") or {}).get("country", ""), "sub_aff": (x.get("submitter") or {}).get("affiliation", ""),
                    "db": x.get("source_database", ""), "length": x.get("length")}) + "\n"); n += 1
            tok = j.get("next_page_token")
            if not tok: break
    return n
def epmc_papers(query):
    cur, out = "*", []
    while True:
        j = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", params={"query": query, "format": "json", "resultType": "lite", "pageSize": 1000, "cursorMark": cur}).json()
        rs = (j.get("resultList") or {}).get("result", [])
        out += [{"id": p["id"], "src": p["source"], "pmid": p.get("pmid", ""), "year": p.get("pubYear", "")} for p in rs]
        nxt = j.get("nextCursorMark")
        if not rs or not nxt or nxt == cur: break
        cur = nxt
    return out
def epmc_links(papers, accs):
    ids = [f'{p["src"]}:{p["id"]}' for p in papers]; links = set()
    def one(chunk):
        r = get("https://www.ebi.ac.uk/europepmc/annotations_api/annotationsByArticleIds", params={"articleIds": ",".join(chunk), "type": "Accession Numbers", "format": "JSON"})
        res = []
        if r is None: return res
        for art in r.json():
            for an in art.get("annotations", []):
                t = (an.get("exact") or "").strip().split(".")[0].upper()
                if t in accs: res.append((f'{art["source"]}:{art["extId"]}', t))
        return res
    with cf.ThreadPoolExecutor(6) as ex:
        for res in ex.map(one, [ids[i:i + 8] for i in range(0, len(ids), 8)]): links.update(res)
    return links
def genbank_refs(accs, size=50):
    """Route B: PubMed ids in the reference fields of the records (nuccore -> pubmed links)."""
    accs = sorted(accs); links = set()
    def one(ch):
        for k in range(4):
            try:
                r = S.post("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi", data=[("dbfrom", "nuccore"), ("db", "pubmed"), ("linkname", "nuccore_pubmed"), ("retmode", "json"), ("idtype", "acc")] + [("id", a) for a in ch], timeout=60)
                j = r.json(); out = []
                for ls in j.get("linksets", []):
                    a = (ls.get("ids") or [""])[0].split(".")[0]
                    for db in ls.get("linksetdbs", []):
                        for pm in db.get("links", []): out.append((str(pm), a))
                return out
            except Exception: time.sleep(2 + 2 * k)
        print("route B batch failed", ch[0], flush=True); return []
    with cf.ThreadPoolExecutor(2) as ex:
        for out in ex.map(one, [accs[i:i + size] for i in range(0, len(accs), size)]): links.update(out)
    return links
def openalex(pmids):
    out = {}; pmids = sorted(pmids)
    for i in range(0, len(pmids), 50):
        r = get("https://api.openalex.org/works", params={"filter": "pmid:" + "|".join(pmids[i:i + 50]), "per-page": 50, "select": "id,ids,publication_year,authorships"})
        if r is None: continue
        for w in r.json().get("results", []):
            pm = ((w.get("ids") or {}).get("pmid") or "").rstrip("/").split("/")[-1]
            out[pm] = {"year": w.get("publication_year"), "authors": [{"pos": a.get("author_position"), "countries": a.get("countries") or []} for a in w.get("authorships", [])]}
        time.sleep(0.15)
    return out
if __name__ == "__main__":
    import os
    taxon, name, d = sys.argv[1], sys.argv[2], sys.argv[3]
    def cached(fn, make):
        p = f"{d}/{fn}"
        if os.path.exists(p): return json.load(open(p))
        v = make(); json.dump(v, open(p, "w")); print(fn, "done", flush=True); return v
    if not os.path.exists(f"{d}/records.jsonl"): records(taxon, f"{d}/records.jsonl")
    accs = {json.loads(l)["acc"] for l in open(f"{d}/records.jsonl")}
    papers = cached("epmc_papers.json", lambda: epmc_papers(f"{name} AND ACCESSION_TYPE:gen"))
    la = cached("linksA_raw.json", lambda: sorted(epmc_links(papers, accs)))
    pid = {f'{p["src"]}:{p["id"]}': p["pmid"] for p in papers}
    la_pm = {(pid[p], a) for p, a in la if pid.get(p)}
    lb = cached("linksB.json", lambda: sorted(genbank_refs(accs)))
    lb = {tuple(x) for x in lb}
    oa = cached("openalex.json", lambda: openalex({p for p, _ in la_pm | lb}))
    json.dump({"A": sorted(la_pm), "B": sorted(lb), "A_nopmid": len(la) - len(la_pm)}, open(f"{d}/links.json", "w")); print("ALL DONE", flush=True)
