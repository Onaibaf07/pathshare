# pathshare: who benefits from shared pathogen data

Registered protocol and frozen analysis code for the study "Countries that share pathogen data and countries that benefit".

Author: Fabiano Couto Corrêa da Silva, Centro de Ciências Jurídicas e Econômicas (CCJE), Universidade Federal do Espírito Santo (Ufes), Brazil. ORCID 0000-0001-5014-8853.

## Status

Version 1.0 is the registration. It was fixed on 21 December 2026, before any record of the confirmatory viruses was downloaded or analysed. Only the pilot virus (chikungunya), which is excluded from all confirmatory tests, had been accessed.

## Contents

- `PROTOCOL.md`: hypotheses, decision rules, data sources, measures, analysis plan, validation, pilot results.
- `collect.py`: sequence records from NCBI Virus, record-paper links by two routes (Europe PMC text mining; reference fields of the records), author countries from OpenAlex.
- `build.py`: country harmonization, paper by country units, retention cells.
- `models.py`: registered models for H1, H2, H3, H4a, H4b, H5 and the product stage, with Holm correction.
- `validate.py`: recall of text mining, passage sampling and the two classification prompts.
- `pathshare.py`, `calibrate.py`: synthetic-data simulation and power.
- `pilot_analysis.py` and `pilot_*.json`: pilot scripts and outputs. The scripts expect the pilot files in a `pilot/` folder without the `pilot_` prefix.
- `test_*.py`: 13 tests on synthetic data (`python -m pytest`).
- `MANIFEST.sha256`: checksums of the frozen code.

## Use of artificial intelligence

A large language model (Claude, Anthropic) assisted with literature search, code drafting, text drafting and the automated classification step of the validation. The author defined the design and is responsible for all content.

## Licence

Code: MIT. Protocol and pilot outputs: CC BY 4.0.
