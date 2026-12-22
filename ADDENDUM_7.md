# Addendum 7 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3). Written after the registered results were seen. Everything in this addendum is exploratory.

## 1. Registered results

Produced by `run_analysis.py --main=B` (main), `run_analysis.py --main=reuse` (robustness) and `product.py`, unchanged since Addendum 4. Files: `results_B.json`, `results_reuse.json`, `results_product.json`.

| Test | Main result | Reading under the registered rules |
|---|---|---|
| H1 | -0.695, Holm-adjusted p < 0.001 | Supported, but see section 2 |
| H2 | +0.300, Holm-adjusted p = 0.023; clustered OLS p = 0.13 | Not supported: the sign is opposite to the hypothesis |
| H4a | +0.575, p = 0.065; pre-trend p = 0.007 | Inconclusive |
| H4b | +0.094, p = 0.68 | No change detected |
| H3 | -0.001, p = 0.96 | No association detected |
| H5 | +0.333, unadjusted p = 0.029, 7 countries; not reproduced with text-mined links (p = 0.21) | Suggestive only |

## 2. Defect found in the registered measure

The registered outcome averages the inverse hyperbolic sine of a ratio over country-years. Patents are far fewer than papers, most cells are zero, and the transformation is concave, so the average falls when counts are sparse even if patents are distributed as papers are. `exploratory.py` reassigns each patent to the country of a randomly chosen author of a paper it cites (300 draws). The expected slope is -0.596 (95% range -0.631 to -0.561) against -0.695 observed: 86% of the registered decline is mechanical. Without the United States: -0.586 against -0.721 (81%). The H1 p value must not be read as evidence of the size of the gap. H2 uses the same outcome and carries the same defect.

## 3. Replacement measures, exploratory

- Totals by income group, cohorts released up to 2014, same follow-up windows.
- For each pair of a country of collection and a United States patent citing a paper linked to its records: share of the paper's authorship and share of the patent's ownership held in that country. Intervals by resampling countries (500 draws).
