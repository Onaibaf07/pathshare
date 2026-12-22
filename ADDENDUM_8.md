# Addendum 8 to the registered protocol (v1.0, doi 10.5281/zenodo.25508175)

Date: 22 December 2026 (local time, UTC-3). Written after the results of Addendum 7 and before any record, paper or patent of the replication viruses was collected.

## What was seen before this addendum

For the replication viruses: the number of sequence records and of patent-division sequences per taxon, and nothing else. For dengue virus (original set): twelve patent-division records, read to learn the format of the applicant field. No link, author, owner or outcome of the replication viruses has been seen.

## 1. Purpose

The share-based measures of Addendum 7 were designed after the registered results were seen. This addendum fixes them and tests them on viruses not yet collected. It also adds patents from offices other than the United States, a direct comparison of sequences disclosed in patents with public records, a classification of all text-mined links, and a better powered design for the tests of rules.

## 2. Replication viruses

West Nile virus (taxon 3048448), rabies lyssavirus (11292), orthohantaviruses (1980442), Rift Valley fever virus (3052676), Japanese encephalitis virus (11072), tick-borne encephalitis virus (11084), Oropouche virus (118655), Crimean-Congo haemorrhagic fever virus (3052518) and Hendra virus (3052223). About 94,000 records. Vibrio cholerae was considered and left out: it is a bacterium, outside the source used for records.

Records, links, author countries, eligibility, follow-up windows and income groups: as in Addenda 3 to 6. First publication (reference fields of the records) is the link set of the confirmatory tests.

## 3. Confirmatory tests (replication viruses only, United States patents citing the papers, as in Addendum 7)

Cohorts released up to 2014. Low-income and lower-middle-income countries are "group L"; other countries except the United States are "group O".

- R1. Share of group L in sequence records minus share of group L in patent ownership is greater than zero.
- R2. For pairs of a group L country of collection and a patent citing a paper linked to its records: mean share of the paper's authorship held in that country minus mean share of the patent's ownership held in that country is greater than zero.
- R3. The same as R2 for group O.

Intervals: 2,000 resamples of countries of collection; two-sided 95% percentile interval; p value from the share of resamples at or below zero (doubled). Holm correction over R1 to R3 at 0.05. A test with fewer than 10 countries or fewer than 30 patents is reported as not estimable and counts as not replicated. All three are reported whatever the result.

## 4. Patents from other offices

- Sequences disclosed in patents. All nucleotide records of the patent division of the International Nucleotide Sequence Database Collaboration for the 20 virus groups (original and replication), which include sequences from the European Patent Office, international applications under the Patent Cooperation Treaty (WO), and the offices of the United States, Japan and the Republic of Korea. Chinese patents enter only when filed through the Patent Cooperation Treaty or another of these offices: the Chinese office does not deposit in the Collaboration.
- Each patent sequence of 200 nucleotides or more is aligned with megablast against the eligible public records of its virus group. A match requires identity of 99% or more over 90% or more of the patent sequence, and a public record released on or before the publication date of the patent. Country of origin: the countries of collection of the matches with the highest bit score, with equal fractions when they are several.
- Owner country: the country code given with the applicant in the record (European and international applications); PatentsView for United States patents; for Japanese and Korean records, the country of an applicant of the same normalized name in the other records, otherwise unknown. Patents with the same title and first applicant are counted once.
- Outcomes (secondary, all viruses, reported for original and replication sets separately): share of matched patents by income group of the country of origin and by income group of the owner; for groups L and O, mean share of ownership held in the country of origin, with the intervals of section 3.
- Citations from European patents (Reliance on Science, version of May 2023) are added only if the applicant countries can be retrieved from the European Publication Server, which was not reachable when this addendum was written.

## 5. Classification of all text-mined links

A classifier (word and two-word frequencies, logistic regression) is trained on the 996 labelled passages of Addendum 6 to separate "sequence reused" from the rest. Five-fold cross-validation gives precision by threshold. The threshold is the lowest probability at which cross-validated precision is 0.90 or more. If recall at that threshold is below 0.30, the analysis is dropped. All text-mined links not in the reference fields are classified; links above the threshold are "confirmed reuse". Outcomes (secondary): the measures of section 3 computed on confirmed reuse, for both sets.

## 6. Tests of rules, new design (secondary)

The registered tests used country-years with at least five records and ended with 21 countries. The new design uses each pair of a paper and a country of collection (first publication), from all 20 virus groups. Outcome: at least one author in the country of collection (0 or 1). Year: release year of the earliest linked record of that country in the paper.

- H4a'. Linear model with country, virus and year effects and the term influenza × release from 2011 on; standard errors clustered by country. Event-study terms for 2006 to 2010 are tested jointly; if p < 0.10 the model is repeated with a linear trend for influenza and both are reported.
- H4b'. Country-year means of the outcome; group-time effects for staggered adoption (registered function), year of entry into force of the Nagoya Protocol.
- Reading, fixed in advance: an effect if the 95% interval excludes zero (and, for H4a', the pre-trend test passes or the trend-adjusted estimate agrees); effects larger than 10 percentage points ruled out if the interval lies within -0.10 to 0.10; otherwise inconclusive.

This design was chosen after the registered tests were seen to lack power. It is reported as secondary whatever it shows, beside the registered tests.

## 7. Code

Collection scripts are committed with this addendum. The analysis script for sections 3 to 6 is committed before it is run on the replication data, and its commit is listed in the next addendum.
