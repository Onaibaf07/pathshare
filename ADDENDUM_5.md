# Addendum 5 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3). No outcome of H1 to H5 had been computed or viewed for any confirmatory virus.

## Silent failures in the registered collection code

In `collect.py`, a batch of articles that failed four times in the Europe PMC annotation service (route A), or in OpenAlex, returned an empty result without any message. The execution logs up to this point therefore confirmed completeness only for sequence records and for route B.

- `annot.py` repeats route A in one pass over the union of all screened articles, retries each batch up to eight times and logs every failure. Result: 48,745 articles, no failed batch.
- `rebuild.py` recomputes route A links from that pass, completes OpenAlex and compares the result with the first collection. For the 14 viruses or subtypes already collected, the two versions are identical (no link recovered, none lost). Three linked papers are absent from OpenAlex.
- The remaining viruses are collected with `run_queue3.py`, which uses the registered functions for records and route B and takes route A from the same pass.

This changes how completeness is verified. It does not change any definition, link rule or test.
