# Addendum 12 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3). Written before any citation from an office other than the United States and the European Patent Office was read.

## What was seen

The number of rows of the worldwide citation file by patent office, over all papers of all fields (United States 32.7 million, European Patent Office 5.4 million, Patent Cooperation Treaty 3.9 million, China 1.9 million, Germany, France, Republic of Korea, Japan, Russia, Australia, United Kingdom and smaller offices). For the papers of this study: European citations only (964 citations from 533 publications; owners being retrieved under Addendum 11, results not yet seen).

## Purpose

To describe, for all offices in the file, where patents that cite the papers first publishing virus records are filed. This measures the jurisdiction in which protection is sought. It does not measure ownership: owner countries are available only for United States and European patents.

## Data

Reliance on Science worldwide file, version 39 (May 2023), confidence 5 or more, all offices. A patent document is an office code and a publication number; kinds of the same number are one document. The file gives no publication date, so the ten-year window of the other analyses cannot be applied: all citing documents in the file are counted. Applications of one family filed in several offices count once in each office.

## Measures (descriptive, secondary; original and replication viruses separately)

Papers: first-publication papers linked to records released up to 2014.

- G1. Number and share of citing patent documents by office, and by group of office: United States; regional and international offices (European Patent Office, Patent Cooperation Treaty, Eurasian, African regional offices, Gulf Cooperation Council); national offices of group L countries; national offices of other countries.
- G2. For each pair of a country of collection and a citing patent document: whether the document was filed at the national office of that country. Mean over pairs for group L and for group O countries of collection, with a 95% interval from 2,000 resamples of countries of collection. Reported with the number of group L national offices that appear anywhere in the file, because an office absent from the file cannot be counted.
- No test and no hypothesis are registered. Fewer than 10 countries or 30 documents: reported as not estimable.

## Limits stated in advance

Coverage of the file differs by office and is unknown for most national offices of low-income and lower-middle-income countries; a low share there may reflect the file and not the filings. Filing in an office does not identify the owner.

## Possible extension

If an open source of applicant countries for other offices becomes reachable (the geocoded worldwide patent data of de Rassenfosse, Kozak and Seliger, Harvard Dataverse, doi 10.7910/DVN/OTTBDX, not reachable when this addendum was written), ownership will be analysed for those offices under a further addendum written before those data are read.

## Code

globaloffice.py is committed with this addendum, before it is run (MANIFEST_addendum12_code.sha256).

## Results (added 22 December 2026, after the run; results5_global_orig.json, results5_global_rep.json)

The file has 42 office codes. Two are national offices of group L countries: Moldova (1,348 rows over all fields) and the Philippines (56 rows).

| | Original viruses | Replication viruses |
|---|---|---|
| Papers cited | 258 | 78 |
| Citing patent documents | 1,365 | 286 |
| United States | 953 (69.82%) | 176 (61.54%) |
| Patent Cooperation Treaty | 179 (13.11%) | 48 (16.78%) |
| European Patent Office | 138 (10.11%) | 40 (13.99%) |
| China | 66 (4.84%) | 12 (4.20%) |
| Other national offices | 28 (KR 8, AU 6, RU 4, JP 4, TW 3, FR 1, IL 1, GB 1) and Eurasian 1 | 10 (KR 3, FR 2, RU 2, GB 1, HR 1, ES 1) |
| G2, group L: share filed at the national office of the country of collection | 0 (41 countries, 1,460 pairs, 740 documents) | 0 (22 countries, 389 pairs, 151 documents) |
| G2, group O | 0.0140 (0 to 0.0280; 46 countries; 1 country with any home filing) | 0.0115 (0 to 0.0484; 28 countries; 2 countries) |

The zero for group L cannot be separated from coverage: only two national offices of group L countries are in the file. The result supports the concentration of filings in the United States, the Patent Cooperation Treaty route and the European Patent Office (93% of documents in the original viruses, 92% in the replication viruses), and nothing about filings in offices the file does not cover.
