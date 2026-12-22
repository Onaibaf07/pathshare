# Addendum 14 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3). Written before any country value of the aggregate below was read.

## Purpose

The descriptive product stage (Addendum 3, section 5) measures contribution by SARS-CoV-2 records released in the International Nucleotide Sequence Database Collaboration. Many countries shared through GISAID instead. No GISAID record is used in this study, and none will be. This addendum adds a sensitivity analysis based on a published, peer-reviewed aggregate derived from GISAID metadata.

## What was seen

The structure of Supplementary Data 1 of Brito et al. (Nat. Commun. 13, 7003, 2022; open supplementary file retrieved through Europe PMC, PMC9667854): one row per country (ISO 3166-1 alpha-3 code, country, region, continent, World Bank income class) and one column per epidemiological week from 2020 week 10 to 2022 week 8, giving the percentage of COVID-19 cases sequenced, from metadata submitted to GISAID up to 18 March 2022; "X" marks weeks without cases. No country value was read.

## Analysis

- Contribution through GISAID: for each country, the mean over 2020 epidemiological weeks 10 to 48 (the weeks ending before 30 November 2020, the cut-off of the product stage) of the weekly percentage of cases sequenced, ignoring weeks marked "X". A country with no week above zero has no contribution.
- Model: as in product.py. Days from 2 December 2020 to the first reported vaccination; quartiles of contribution among contributing countries against countries with none; Cox model adjusted for income group.
- Comparison: the same model with the registered contribution (records in the open databases per million people) on the same countries; and a cross-tabulation of countries contributing through the open databases, through GISAID, both or neither.
- Reading: descriptive. The association of the registered analysis is described as robust to sharing through GISAID if the hazard ratios of the upper three quartiles remain above 1 with intervals that exclude 1; otherwise as sensitive to it.

## Limits stated in advance

The indicator is a share of cases sequenced, not a count of records released, and it depends on reported cases. The date of submission is not available in the aggregate; the week is that of sampling. The aggregate is a third party's derivation and cannot be checked against the records.

## Code

gisaid_sens.py is committed with this addendum, before it is run (MANIFEST_addendum14.sha256).

## Results (added 22 December 2026, after the run; results6_gisaid_sens.json)

Of the 196 countries of the product stage, 180 are in the aggregate (2020 weeks 10 to 48, 39 weeks). Through GISAID, 163 of them had sequenced at least one case by week 48; through the open databases, 67 had released at least one record by 30 November 2020. All 67 also appear as contributors in the aggregate: 67 countries contributed through both, 96 through GISAID only, none through the open databases only, and 17 through neither.

| Contribution measure (180 countries, adjusted for income group) | Quartile 1 | Quartile 2 | Quartile 3 | Quartile 4 |
|---|---|---|---|---|
| Share of cases sequenced, GISAID-based aggregate (163 contributors, 17 without) | 2.23 (1.22 to 4.09) | 1.99 (1.09 to 3.64) | 2.67 (1.45 to 4.93) | 2.14 (1.17 to 3.93) |
| Records in the open databases per million people (67 contributors, 113 without) | 1.16 (0.69 to 1.95) | 2.26 (1.32 to 3.87) | 2.20 (1.29 to 3.76) | 1.75 (1.02 to 2.99) |

Hazard ratios of first vaccination against countries without contribution, with 95% intervals. Median days from 2 December 2020 to the first dose, GISAID-based measure: 113 (no contribution), 84, 82, 47.5 and 83 (quartiles 1 to 4).

Reading, by the rule fixed above: the hazard ratios of the upper three quartiles remain above 1 with intervals that exclude 1, so the association is described as robust to sharing through GISAID. The reference group changes: with the GISAID-based measure it is 17 countries that had sequenced no case, against 113 countries without records in the open databases. Most countries that shared SARS-CoV-2 sequences in 2020 did so only through GISAID, so the open databases undercount contribution for this virus. The association remains descriptive and does not show that sharing brought vaccines sooner.
