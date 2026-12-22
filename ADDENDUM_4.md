# Addendum 4 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3).

## State of data access when this addendum was written

Downloaded: all viruses except the last influenza subtypes, SARS-related coronavirus and MERS-CoV, which are in progress. World Bank indicators and the list of Parties to the Nagoya Protocol have been downloaded. No outcome of H1 to H5 has been computed or viewed for any confirmatory virus. The scripts below were run only on the pilot virus, split at random into three artificial viruses.

One partial exception, in the descriptive product stage: `product.py` was tested with the contribution variable shuffled across countries but with the real income group and real vaccination dates. The association between income group and vaccination delay was therefore seen (later start in lower-income countries, already well documented). The association with data contribution was not seen.

## 1. Covariates (`covariates.py`)

- Income group: 1 if gross national income per capita in 2010 (World Bank, Atlas method, current US dollars; nearest year within three years if 2010 is missing) was 3,975 dollars or less, the upper limit of lower-middle income for that year. The protocol described a yearly classification; a fixed group replaces it, so that countries do not change group within the test.
- Research spending (% of GDP) and researchers per million: country mean of the years available from 1996 to 2015. The protocol described values for the cohort year; most lower-income countries report too irregularly for that. Countries without both indicators leave H2 only. 126 countries have both, 44 of them in the lower-income group.
- Nagoya Protocol: year of entry into force for each Party, from the list published by the Convention on Biological Diversity. Countries without a date are never treated.

## 2. One script for every test (`run_analysis.py`, `product.py`)

All registered tests, robustness checks and flags are produced in one run.

- Mixed models (H1, H2): optimizers are tried in the order bfgs, lbfgs, cg, powell, nm, and the first converged fit is reported. If none converges, ordinary least squares with standard errors clustered by country is reported in its place. The clustered version is reported beside the mixed model in every case.
- H4b: the outcome is the country-year mean over viruses.
- A primary test that cannot be estimated enters the Holm correction with p = 1.
- H4a robustness set: without the United States and China; route A only; route B only; follow-up of three and of seven years; domestic deposits only; without zero cells; missing country replaced by the country of the submitter; H5N1, H7N9 and H9N2 only; with SARS-CoV-2.
- H4a is flagged inconclusive if the joint pre-trend p value is below 0.10 or cannot be computed. H2 is flagged inconclusive if route A recall differs by more than 10 percentage points between income groups.

## 3. Validation sample (`passages.py`)

- 1,000 route A links, one per paper, at least 40 per virus where available and the remainder proportional to the number of papers. SARS-CoV-2 is outside the sample because it is outside the main analysis. Links whose passage cannot be retrieved are logged and replaced by the next in random order.
- Classifier: Claude Opus 5.6, reading each passage with the two registered prompts, in different random orders, without access to the route B label. Both prompts are answered by the same model, so kappa measures stability across prompts and not agreement between independent judges. This is stated as a limitation.
- Two precisions are reported. Link precision: share of passages in which the string is a sequence accession. Reuse precision: among links counted as reuse (route A and not route B), the share classified as reused, excluding unclear passages.
- The registered threshold (0.90) applies to reuse precision. If it is not met, route A leaves the main analysis as registered: the main results are those of `run_analysis.py --main=B` (first publication) and the reuse results are reported as robustness.
