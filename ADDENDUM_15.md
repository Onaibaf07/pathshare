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

## Results (added 22 December 2026, after the run; results7_pairs.json)

In every setting the distinct patents of the corrected rows equal the patents of the totals (655, 517, 98, 27, 84 and 21), and R1 reproduces the earlier value. Estimates are differences of shares with 95% intervals; then countries and distinct patents of the test; Holm-adjusted P values in brackets.

| Setting | R1 | R2 (group L) | R3 (group O) |
|---|---|---|---|
| United States patents, original viruses, first publication | 0.26 (0.10 to 0.55); 153 countries, 655 patents [0.003] | 0.15 (0.05 to 0.25); 38, 336 [0.003] | 0.52 (0.34 to 0.62); 42, 408 [0.003] |
| United States patents, replication viruses, first publication | 0.14 (0.07 to 0.28); 140, 98 [0.003] | 0.02 (0.00 to 0.04); 16, 45 [0.72] | 0.09 (0.04 to 0.21); 18, 73 [0.003] |
| United States patents, original viruses, confirmed reuse | 0.26 (0.10 to 0.55); 153, 517 [0.003] | 0.08 (0.00 to 0.20); 24, 202 [0.082] | 0.09 (0.00 to 0.20); 24, 388 [0.082] |
| United States patents, replication viruses, confirmed reuse | not estimable (27 patents) | not estimable (8 countries, 6 patents) | not estimable (16 countries, 23 patents) |
| European patents, original viruses, first publication | 0.26 (0.10 to 0.55); 153, 84 [0.003] | 0.19 (0.04 to 0.32); 23, 52 [0.003] | 0.42 (0.22 to 0.54); 31, 40 [0.003] |
| European patents, replication viruses, first publication | not estimable (21 patents) | not estimable (13 countries, 5 patents) | not estimable (9 countries, 16 patents) |

Mean shares in the rows (authorship of the cited paper against ownership of the citing patent, held in the country of collection). Original viruses, United States patents: group L 15.5% (5.5 to 25.3) against 0.15% (0 to 0.49), 681 rows; group O 55.7% (37.2 to 65.1) against 4.0% (1.2 to 6.5), 772 rows. Replication viruses: group L 1.5% against 0%, 131 rows; group O 10.3% against 1.3%, 189 rows. European patents, original viruses: group L 19.0% against 0%; group O 44.9% against 3.1%.

Reading, by the rule fixed above.

- Replication viruses, the confirmatory tests of Addendum 8: R1 and R3 replicated; R2 did not (the estimate is positive but the interval reaches zero). The count is the same as first reported, two of three. In the rows of R2, countries of group L hold 1.5% of the authorship of the cited papers, so there is little to lose between paper and patent.
- Original viruses, first publication: the three differences hold with United States and with European patents.
- Original viruses, confirmed reuse: R1 holds; R2 and R3 are positive but do not pass the Holm correction (adjusted P = 0.082 for both). As first run, without the cohort and follow-up rules, both had passed. The statement that the comparisons hold when text-mined links are restricted to confirmed reuse is withdrawn for R2 and R3.
- Replication viruses with confirmed reuse, and replication viruses with European patents: no test is estimable. As first run, R3 had been reported as estimable in both (67 and 32 patents); under the rule it is not.

Sensitivity analyses. With one row per country and patent the estimates change by at most 0.03 and no reading changes. With rows restricted to papers within the publication window, no reading changes for first-publication links; for confirmed reuse in the original viruses R3 falls to 0.06 (−0.00 to 0.15).

Fig. 1b of the manuscript is redrawn from the corrected rows of the first setting, with intervals from 2,000 resamples.
