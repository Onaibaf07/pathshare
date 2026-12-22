# Addendum 15 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3). Written after the results of tests R2 and R3 as first run were seen (Addenda 9 and 11) and before any corrected result was computed.

## The discrepancy

Addendum 8, section 3, states one rule for tests R1 to R3: cohorts released up to 2014, with the follow-up windows of Addendum 3 (patents granted within ten years of the release of the record). In `analysis2.py`, committed with Addendum 8, the function `totals()` (test R1 and the totals by income group) applies both rules. The function `pairs()` (tests R2 and R3) applies neither: it takes every eligible record of any release year and every dated patent with a located owner. It was copied from the exploratory pair analysis of Addendum 7, which had no cohort rule. `epcite.py` (Addendum 11) calls the same two functions.

The discrepancy was pointed out by an external reader of the repository on 22 December 2026 and confirmed in the result files: in all six settings the number of distinct patents in the rows of R3 exceeds the number of patents in the totals of the same setting (705 against 655, 150 against 98, 1,026 against 517, 67 against 27, 85 against 84, 32 against 21), which is impossible under one rule.

Consequences for what was reported: the estimates, intervals and P values of R2 and R3 in Addenda 9 and 11, the lines of the manuscript that give them, panel b of Fig. 1 and the pair analysis of Addendum 7 refer to all release years without a follow-up window, not to cohorts up to 2014. The criterion of at least 30 patents was applied to the larger sets. R1, the totals by income group, the sequence route, the comparison with other virology papers, the filing offices and the tests of rules do not use `pairs()` and are not affected.

## Correction

`analysis3.py`, committed with this addendum before it is run, computes R2 and R3 again for the six settings (United States patents: original and replication viruses, first publication and confirmed reuse; European patents: original and replication viruses, first publication).

- Rows: one per country of collection, paper and patent, as before. A row now requires (i) a record of that country linked to the paper and released up to 2014 and (ii) a patent granted from the release year of such a record to ten years after it. This is the rule that `totals()` applies to patents, so the patents of the rows are a subset of the patents of the totals.
- Tests, resampling (2,000 resamples of countries of collection, seed 20261222), P values, Holm correction over R1 to R3 and the criterion of estimability (at least 10 countries and 30 distinct patents in the rows of the test): unchanged from Addendum 8. R1 is recomputed by the unchanged `totals()` and must reproduce the earlier value.
- Two sensitivity analyses, not used for the reading: (a) one row per country of collection and patent, with authorship averaged over the cited papers of that country, so that a patent citing several papers of one country counts once; (b) rows restricted to papers published from one year before to five years after the release of the record, the window of the authorship totals. The registered patent stage links patents through any paper linked to the record, without that window, and (b) shows whether this matters.

## Reading, fixed in advance

The corrected tests replace those first run in the manuscript and in the statement of what replicated. A test counts as replicated if it is estimable, its Holm-adjusted P value is below 0.05 and its estimate is above zero; a test that is not estimable counts as not replicated. The results first run remain in the repository (results2_*.json, results4_ep_*.json) and are identified as computed without the cohort and follow-up rules. Whatever the corrected results are, they are reported, with the number of distinct patents in each test.

## What was seen

The results first run, for all six settings. No corrected row, count or estimate was computed before this commit.

## Code

analysis3.py (MANIFEST_addendum15.sha256).
