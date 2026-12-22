# Addendum 11 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3). Written before any citation from a European patent was retrieved.

Addendum 8 (section 4) stated that citations from European patents would be added only if applicant countries could be retrieved from the European Publication Server. The server (data.epo.org) became reachable on 22 December 2026. One document (EP 3666286 A1, already seen in Addendum 8 as a patent-sequence record) was fetched to learn the format. This addendum fixes the analysis before the citation file is downloaded.

## Data

- Citations: Reliance on Science, worldwide file `_pcs_oa.csv`, version 39 (Zenodo record 7990690, May 2023), rows whose patent is a European publication (prefix `ep-`), confidence 5 or more, citing a paper linked to records of the 20 virus groups.
- A European patent is identified by its publication number; A and B publications of the same number are one patent.
- Owner countries: European Publication Server, country of each proprietor (field B731) when the document has proprietors, otherwise of each applicant (B711), fractional counting. Year: publication date of the earliest retrieved document of that number.
- This citation file ends in May 2023, whereas the United States file ends in September 2026 and PatentsView in December 2024.

## Analysis (secondary)

The measures and tests of Addendum 8, section 3 (R1, R2, R3; cohorts released up to 2014; patents within ten years after release; first-publication links; 2,000 resamples of countries; same thresholds for "not estimable"), computed with European patents in place of United States patents, for the original and the replication viruses separately. Group definitions are unchanged: group O is all countries other than the United States that are not in group L, so it includes the member states of the European Patent Organisation. Shares of ownership by group are reported beside those of the United States patents. Patents of the same family filed in both offices are not removed; the two offices are reported side by side and are not added.

No hypothesis beyond those of Addendum 8 is registered. All results are reported whatever they show.

## Code

epcite.py is committed with this addendum, before it is run (MANIFEST_addendum11_code.sha256).
