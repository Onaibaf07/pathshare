# Addendum 10 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3). Written before any control paper of the benchmark was collected.

## 1. Why the control set of Addendum 9 (section C1) changes

The first run of benchmark.py stopped at the second page of results: OpenAlex answered 401, "API key required for cursor paging". Two hundred records were saved (bench/works.jsonl) and were not read or analysed. No key was created. The list of control papers therefore cannot come from the OpenAlex subfield "Virology".

## 2. New control set, fixed before collection

- Control papers: articles indexed in MEDLINE, published 1995 to 2014 in six virology journals (Journal of Virology, Virology, Journal of General Virology, Archives of Virology, Virus Research, Journal of Medical Virology), listed through Europe PMC with the query
  `(JOURNAL:"J Virol" OR JOURNAL:"Virology" OR JOURNAL:"J Gen Virol" OR JOURNAL:"Arch Virol" OR JOURNAL:"Virus Res" OR JOURNAL:"J Med Virol") AND PUB_YEAR:[1995 TO 2014] AND SRC:MED`
  (58,043 hits when this addendum was written; only the count was seen). Papers linked to any record of the 20 virus groups by either route are excluded.
- The six journals were chosen as general virology journals with long runs, before any data on their papers, authors or citing patents were seen.
- Author countries and OpenAlex identifiers: OpenAlex, queried by PMID in batches of 50 (first page of results, which needs no key).
- Everything else is as in Addendum 9, section C1: patents, units, outcome, weights by publication-year bin and authorship third, tests B1 and B2, 2,000 resamples of author countries, reading rule and thresholds for "not estimable".

## 3. Added sensitivity analysis

Because the control papers now come from six journals and the sequence papers from any journal, B1 and B2 are repeated with the sequence arm restricted to sequence papers published in the same six journals. Both versions are reported.

## 4. Code

benchmark.py as changed for this addendum is committed with it, before it is run. Its checksum is in MANIFEST_addendum10_code.sha256. Results will be appended to this addendum in a later commit.

## 5. Other notes

Version 2.0 of the Zenodo deposit was published on 22 December 2026 (doi 10.5281/zenodo.25526264). It contains the materials up to Addendum 7, including the patent count corrected in Addendum 9, part B.
