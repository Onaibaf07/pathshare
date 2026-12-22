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

## 6. Results (added 22 December 2026, after the run; results3_benchmark.json)

Europe PMC returned 58,025 papers with a PMID (58,043 hits). After exclusions, 56,729 control papers; 16,030 United States patents cite them within the window. Sequence papers published 1995 to 2014: 1,676 (443 in the six journals), cited by 693 patents.

Ownership of all citing patents: sequence papers, United States 77.72%, group O 21.87%, group L 0.12%; control papers, United States 70.31%, group O 28.61%, group L 0.24%.

| Test | Sequence papers | Control (weighted) | Difference | 95% interval | p | Reading |
|---|---|---|---|---|---|---|
| B1, group L author countries (325 and 871 units; 19 and 34 countries) | 0.0031 | 0.0116 | -0.0085 | -0.0162 to 0.0102 | 0.91 | no evidence of a difference |
| B2, group O (1,121 and 27,542 units; 39 and 71 countries) | 0.0506 | 0.0738 | -0.0232 | -0.0565 to 0.0042 | 0.11 | no evidence of a difference |
| B1, same six journals | | | | | | not estimable (6 countries) |
| B2, same six journals (284 units, 21 countries) | 0.0563 | 0.0821 | -0.0258 | -0.0734 to 0.0644 | 0.56 | no evidence of a difference |

Mean authorship share of the unit's country: group L 0.354 (sequence) and 0.259 (control, unweighted); group O 0.549 and 0.644. All sequence units fell in cells with control units.

Reading: the share of patent ownership held in the countries of the authors is low for sequence papers and for other virology papers alike. The point estimates are lower for sequence papers in both groups, but the intervals include zero. The data give no evidence of a gap specific to papers that first publish virus sequences.
