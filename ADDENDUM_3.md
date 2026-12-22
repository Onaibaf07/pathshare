# Addendum 3 to the registered protocol (v1.0, doi:10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3).

## State of data access when this addendum was written

Downloaded: Nipah, Marburg, Zika, Lassa, Ebola, yellow fever, mpox and dengue viruses. In progress: zoonotic influenza A and SARS-CoV-2. Vaccination data from Our World in Data had been downloaded and only its first rows seen; it had not been joined to sequence data. No outcome had been computed or viewed for any confirmatory virus. The new code was tested on hand-made records and run on the pilot virus only.

## 1. Correction: rules in the protocol that the registered code did not apply

`build.py` did not apply the fixed follow-up or the collection cut-off stated in the protocol. `analysis.py`, added here, does.

- Records: country of collection stated; collected by 31 December 2024, or released by then if no collection date is given.
- Papers: published from one year before to five years after release. Cohorts released up to 2020, so that every cohort has five complete years to 2025.
- Patents: granted within ten years after release. Cohorts released up to 2014, because patent owners are known to the end of 2024.
- H1 and H2: only country-years present at both stages, therefore cohorts up to 2014. SARS-CoV-2, MERS-CoV after 2014 and the 2022 mpox emergency do not enter these tests.
- The registered exclusion of synthetic, laboratory and vaccine strains cannot be applied: the source fields collected do not hold that information reliably. Such records remain unless they state no country.

## 2. Pooling

The 14 influenza subtypes are pooled as one virus. All other viruses are kept separate.

## 3. H5: which emergencies can be tested

Ebola (2014), Zika (2016) and mpox (2022), by year of paper publication. The 2009 influenza emergency concerned H1N1, which is outside the zoonotic subtypes. SARS-CoV-2 has no period before the emergency. The 2019 Ebola emergency falls within reach of the first and is not tested separately.

## 4. H3

Uses only records with a full collection date.

## 5. Product stage (descriptive)

Restricted to COVID-19 vaccines. No public machine-readable record of first delivery by country was located for Ebola or mpox vaccines, so the Ebola and mpox analyses announced in the protocol are dropped.

- Contribution: SARS-CoV-2 records in INSDC collected in the country and released by 30 November 2020, per million inhabitants (2020). Countries with none form the reference group; the others are split into quartiles.
- Outcome: days from 2 December 2020 to the first date with more than zero doses administered (Our World in Data). Countries without any are censored at the end of the series.
- Model: the registered Cox model, adjusted for income group.
- Limit: many countries shared SARS-CoV-2 sequences through GISAID and not INSDC, so contribution is misclassified for them. This stage cannot support a causal or policy claim.

## 6. Reporting

All registered tests are reported whatever their direction, including those found inconclusive.
