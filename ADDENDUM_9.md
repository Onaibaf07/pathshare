# Addendum 9 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3). Part A reports the analyses fixed in Addendum 8. Part B corrects a count in Addendum 7. Part C fixes two further analyses before any of their data are collected or read.

## A. Results of Addendum 8

The analysis code (analysis2.py, seqroute.py, rules.py, blastrun.py, classify.py) was committed on 22 December 2026 with the message "Addendum 8 analysis code, before replication data", before the collection of the replication viruses had finished and before any of their outcomes existed. Its checksums (MANIFEST_addendum8_code.sha256) were verified immediately before the run. All outputs are in results2_*.json and classifier_summary.json.

Collection: 94,444 records of the nine replication viruses, no failed batch; 16,079 articles annotated by text mining; one paper not found in OpenAlex.

### A1. Confirmatory tests (replication viruses, first publication, cohorts up to 2014)

27,319 records, 715 papers, 98 patents. Group L: 14.07% of records, 8.02% of authorship, 0 of 98 patents. United States: 17.77% of records, 72.45% of patents. Group O: 67.36% of records, 27.55% of patents.

| Test | Estimate | 95% interval | p | Holm p | Countries | Result |
|---|---|---|---|---|---|---|
| R1 | 0.141 | 0.068 to 0.281 | 0.001 | 0.003 | 140 | replicated |
| R2 | 0.030 (authorship 0.030, ownership 0) | 0.000 to 0.063 | 0.086 | 0.086 | 22 (258 pairs) | not replicated |
| R3 | 0.100 (authorship 0.114, ownership 0.013) | 0.045 to 0.240 | 0.001 | 0.003 | 28 (455 pairs) | replicated |

R2 did not replicate. In the replication viruses, group L countries hold only 3% of the authorship of the papers cited by patents, so the difference between authorship and ownership is small and its interval reaches zero.

### A2. Confirmed reuse (section 5 of Addendum 8)

Classifier threshold 0.63 (cross-validated precision 0.903, recall 0.720; fixed before prediction). Text could be retrieved for 22,800 of 43,331 text-mined links of the original set and 13,418 of 17,085 of the replication set; links without retrievable open text cannot be confirmed and are left out. Confirmed reuse: 12,264 links (3,177 papers) and 7,654 links (1,103 papers).

- Original set, confirmed reuse: 694 papers, 517 patents; group L 7.27% of authorship and 0.10% of patents. R1 0.263 (0.105 to 0.546); R2 0.062 (0.004 to 0.140; authorship 0.062, ownership 0; 32 countries); R3 0.181 (0.036 to 0.310; 0.197 and 0.016; 39 countries). Holm p 0.003 for each.
- Replication set, confirmed reuse: 313 papers, 27 patents. R1 and R2 not estimable (fewer than 30 patents; R2 authorship 0 and ownership 0 in 48 pairs). R3 0.157 (0.047 to 0.276; 22 countries).

### A3. Sequences disclosed in patents (section 4)

- Original set: 34,596 patent sequences, 5,302 of 200 nucleotides or more, 2,102 matched to an earlier public record (JP 986, WO 586, KR 253, EP 220, US 57); 310 distinct patents, owner country known for 102. Origin of the matched sequences: group L 24.42%, group O 64.62%, United States 9.04%. Owners (patents with known owner): United States 58.71%, group O 40.31%, group L 0. Mean share of ownership held in the country of origin: group L 0 (41 countries, 55 patents; all resamples 0); group O 0.049 (0.002 to 0.141; 43 countries, 85 patents).
- Replication set: 17,178 patent sequences, 571 of 200 nucleotides or more, 308 matched; 84 patents, owner known for 22. Origin: group L 18.41%, group O 51.10%, United States 29.30%. Owners: United States 33.18%, group O 66.82%. Domestic ownership not estimable (3 and 8 countries).
- Owner country is known mainly for European and international applications. For Japanese and Korean records it was found only when the same applicant name appears elsewhere with a country. Oropouche virus has no patent-division record.
- Not done: citations from European patents. The European Publication Server (data.epo.org) is not reachable from the analysis environment.

### A4. Tests of rules, new design (section 6, secondary)

3,287 pairs of a paper and a country of collection, 175 countries (influenza: 782 pairs, 84 countries).

- H4a'. Influenza x release from 2011 on: -0.133 (s.e. 0.038; 95% interval -0.207 to -0.060; p < 0.001). Joint test of 2006 to 2010: p = 0.59. With a linear trend for influenza: -0.230 (-0.357 to -0.102). Reading fixed in advance: an effect. Its sign is negative: after 2011, papers first publishing influenza records became less likely to include an author in the country of collection, relative to the other viruses. The registered test H4a (Addendum 6 main analysis) remains inconclusive and has the opposite sign; the two use different units and outcomes.
- H4b'. Nagoya Protocol: +0.107 (s.e. 0.090; -0.069 to 0.282; p = 0.23; 1,140 country-years, 172 countries, 128 treated). Reading: inconclusive.

Both are reported as secondary and post hoc in design, as stated in Addendum 8.

## B. Correction to Addendum 7

exploratory.py counted a patent once for each virus group whose papers it cites. The "789 patents" of Addendum 7 (United States 81.5%, other 18.1%, group L 0.1%) are therefore 655 distinct patents: United States 78.85%, group O 20.72%, group L 0.13%, unclassified 0.31% (results2_orig_B.json). Records, authorship and pair-level figures of Addendum 7 are reproduced exactly by analysis2.py. Without influenza: 15,785 records (group L 43.71%), 402 papers, 380 distinct patents (United States 81.18%, group O 18.73%, group L 0.09%). The manuscript and its Fig. 1a now use the distinct counts.

## C. Analyses fixed now, before their data exist

### C1. Benchmark: other virology papers (suggested by an external reader of the manuscript)

Question: when a country's researchers are authors of a paper, is that country's share in the patents citing the paper lower for papers that first publish virus sequences than for other virology papers of the same years?

- Control papers: OpenAlex works whose primary topic is in the subfield Virology, type article, published 1995 to 2014, with at least one author country, and not linked to any record of the 20 virus groups by either route.
- Sequence papers: first-publication papers of the 20 virus groups published 1995 to 2014.
- Patents: United States patents citing the paper (Reliance on Science, confidence 5 or more), granted within ten years after the paper's publication year and by 2024, with a located owner (PatentsView), fractional counting.
- Unit: a citation from a patent to a paper, for each country with authors on the paper. Outcome: that country's share of the patent's ownership. Covariate: the country's share of the paper's authorship.
- B1 (group L author countries) and B2 (group O): difference between sequence papers and control papers in mean ownership share, with control units weighted to the distribution of sequence units over publication year (five-year bins) and authorship share (thirds). Interval from 2,000 resamples of author countries; two-sided. No direction is predicted.
- Reading, fixed in advance: an additional gap for sequence papers if the interval lies below zero; an advantage if above; otherwise no evidence of a difference. Fewer than 10 countries or 30 patents in either arm: not estimable.
- Also reported: share of group L, group O and the United States in the ownership of all patents citing control papers, beside the shares for sequence papers.
- This comparison separates concentration of patenting in general from anything specific to sequence papers. It does not measure revenue or access.

### C2. Human validation of passages

150 of the 996 labelled passages were drawn (seed 20261222; allocation by the model's label: 81 reused, 41 mention, 24 generated, 4 unclear) for classification by the author, blind to the model's labels. SHA-256 of the key (row order and model labels), kept unpublished until the author finishes: 12fd7b9fd8e0dd20b4522cf6ff041a3c717e9152d71ddf2ba19a4df8a5ecc683. Outcomes: agreement and kappa between author and model on the four labels; precision of "reused" taking the author's labels as reference, with a Wilson interval. One human rater; this is not independent double coding.

## Not done

Chinese patents not filed through the Patent Cooperation Treaty; Vibrio cholerae; citations from European patents; any measure of revenue, prices or access. Version 2.0 of the Zenodo deposit has not been published (file upload failed twice); the registered version 1.0 is unchanged.
