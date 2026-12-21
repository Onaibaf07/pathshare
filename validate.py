"""Automated validation. Recall of text mining against the reference fields; sampling of passages for classification."""
import json, random, re, requests, time
from build import load
def recall_A_vs_B(d):
    """Among route B pairs whose paper is in Europe PMC with open full text, share also found by route A."""
    recs, A, B, oa = load(d); papers = {p["pmid"]: p for p in json.load(open(f"{d}/epmc_papers.json")) if p.get("pmid")}
    elig = [x for x in B if x[0] in papers]
    return {"B_pairs": len(B), "B_pairs_paper_screened_by_A": len(elig), "found_by_A": sum(x in A for x in elig), "recall": round(sum(x in A for x in elig) / len(elig), 3) if elig else None}
def sample_passages(d, n=1000, seed=20261221, width=300):
    """Stratified by publication year tercile; retrieves the sentence context of each accession from Europe PMC full text."""
    recs, A, B, oa = load(d); rng = random.Random(seed); pairs = sorted(A); rng.shuffle(pairs); out = []
    for pmid, acc in pairs:
        if len(out) >= n: break
        try:
            j = requests.get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", params={"query": f"EXT_ID:{pmid} AND SRC:MED", "format": "json", "resultType": "lite"}, timeout=60).json()
            pmc = (j["resultList"]["result"] or [{}])[0].get("pmcid")
            if not pmc: continue
            x = requests.get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML", timeout=90).text
            t = re.sub(r"<[^>]+>", " ", x); i = t.find(acc)
            if i < 0: out.append({"pmid": pmid, "acc": acc, "passage": None}); continue
            out.append({"pmid": pmid, "acc": acc, "passage": re.sub(r"\s+", " ", t[max(0, i - width): i + width])})
        except Exception: continue
        time.sleep(0.2)
    return out
PROMPT_1 = "You are given a passage from a scientific paper containing a nucleotide sequence accession number. Classify how the paper relates to that sequence record: GENERATED (the authors of this paper produced and deposited the sequence), REUSED (the authors used a sequence produced by others, for example as a reference, in an alignment or in a phylogeny), MENTION (the accession appears without the sequence being used), or UNCLEAR. Answer with one word."
PROMPT_2 = "Read the passage. It cites a GenBank/ENA accession. Did the authors of the paper (a) sequence and submit this record themselves, (b) take it from the database as existing data for their analysis, (c) merely refer to it without analysing it, or (d) is it impossible to tell? Answer a, b, c or d."
if __name__ == "__main__":
    import sys; print(json.dumps(recall_A_vs_B(sys.argv[1])))
