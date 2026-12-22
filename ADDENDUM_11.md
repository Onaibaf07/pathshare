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

## Results (added 22 December 2026, after the run; results4_ep_orig.json, results4_ep_rep.json)

### Changes to the code after this addendum was first committed

1. The first run stopped before reading any citation: the worldwide file has its columns in another order than the United States file. epcite.py now reads the file by column name.
2. The second run was stopped after 51 patents because it was slow: the European Publication Server answers 500, not 404, for a kind of document that does not exist, and the code retried each one. The code now asks first for the granted patent (B1) and takes a second 500 as absent. With this change the year is the publication year of the grant when a grant exists, and otherwise the earliest year of the application publications; owner countries are those of the proprietors of the grant, otherwise of the applicants. The 51 owners of the stopped run were discarded and retrieved again under the single rule (kept in ep/owners_first_run.json, not used).

Both changes were committed before the run that produced the results.

### Results

964 citations from 533 European patents cite papers linked to records of the 20 virus groups. An owner country was found for all 533 (264 from a granted patent).

| | Original viruses | Replication viruses |
|---|---|---|
| Patents within the registered window | 84 | 21 |
| Ownership: United States | 50.40% | 26.19% |
| Ownership: group O | 48.41% | 73.81% |
| Ownership: group L | 0 | 0 |
| R1 | 0.264 (0.105 to 0.548), Holm p 0.003, 153 countries | not estimable (21 patents) |
| R2, group L pairs | authorship 0.174, ownership 0; 0.174 (0.042 to 0.280), Holm p 0.003; 150 pairs, 28 countries | not estimable (16 patents; authorship 0.024, ownership 0) |
| R3, group O pairs | authorship 0.472, ownership 0.047; 0.424 (0.239 to 0.485), Holm p 0.003; 151 pairs, 31 countries | authorship 0.200, ownership 0.021; 0.180 (0.070 to 0.394), Holm p 0.003; 72 pairs, 12 countries |

Reading: with European patents the share of the United States falls to half (original viruses) and a quarter (replication viruses), and no patent is owned in a group L country. The differences between authorship and ownership have the same sign and similar size as with United States patents. The replication set has too few European patents for two of the three tests.
