# Registered protocol: who benefits from shared pathogen data

Version 1.0, registered 21 December 2026. Author: Fabiano Couto Corrêa da Silva (ORCID 0000-0001-5014-8853).

## Study information

**Title.** Countries that share pathogen data and countries that benefit.

**Author.** Fabiano Couto Corrêa da Silva, Centro de Ciências Jurídicas e Econômicas (CCJE), Universidade Federal do Espírito Santo (Ufes), Vitória, Brazil. ORCID 0000-0001-5014-8853.

**Type.** Secondary analysis of public records. Confirmatory, with registered hypotheses and code.

**Question.** When a country shares genetic sequence data of a virus collected on its territory, what share of the scientific, technological and health benefits returns to it, and did international rules change that share?

**Status of data access at registration.** No record from any source below has been downloaded or analysed for the confirmatory analysis. One virus (chikungunya) was accessed as a declared pilot and is excluded from confirmatory tests. The author has never downloaded or analysed NCBI Virus, GenBank, Europe PMC, Lens or Reliance on Science data in earlier work.

**Planned outlet.** Article, with the registered protocol cited in Methods.

## Hypotheses and decision rules

All tests are two-sided. The three primary hypotheses share a family-wise error rate of 0.05 with Holm correction. Secondary hypotheses are reported with unadjusted 95% confidence intervals and are not used for the headline claim.

| Code | Rank | Statement | Supported if | Not supported if |
| --- | --- | --- | --- | --- |
| H1 | Primary | The retention ratio declines from authorship to patent ownership to product manufacture | Negative trend across stages, adjusted p < 0.05 | Trend not different from zero or positive |
| H2 | Primary | The decline is larger in low-income and lower-middle-income countries, after adjustment for research spending and researchers per capita | Interaction of stage and income group negative, adjusted p < 0.05 | Interaction not different from zero or positive |
| H4a | Primary | The 2011 Pandemic Influenza Preparedness Framework changed retention for influenza relative to other viruses | Difference in differences different from zero, adjusted p < 0.05, with parallel pre-2011 trends | Estimate not different from zero; if pre-trends fail, reported as inconclusive |
| H3 | Secondary | Faster deposit after collection is associated with higher domestic authorship | Positive association | Null or negative |
| H4b | Secondary | Entry into force of the Nagoya Protocol changed retention | Group-time effect different from zero | Null |
| H5 | Secondary | Declared emergencies changed the share of papers without an author from the country of collection | Event-study effect different from zero | Null |

A null result on any hypothesis is reported with the smallest effect the design could detect.

## Data sources, inclusion rules and measures

| Stage | Source | Fields used | Link key |
| --- | --- | --- | --- |
| Sequence records | INSDC through NCBI Virus and the European Nucleotide Archive | Accession, virus, country and date of collection, release date, submitting institution | Accession |
| Papers | Europe PMC text-mined accession numbers; reference fields of the records; OpenAlex | Paper identifier, author institutions and countries, author position, year | Accession to PMID or DOI |
| Patents | Reliance on Science (patent to paper citations); patent division of GenBank | Patent family, applicant country, priority year | DOI or PMID to patent; sequence to patent |
| Products and access | WHO prequalification and emergency use listings; public vaccine delivery dashboards | Product, manufacturer country, authorization date, first delivery date by country | Virus |
| Covariates | World Bank income classification and research indicators; treaty status lists of the Convention on Biological Diversity | Income group, research spending, researchers per capita, date of entry into force of the Nagoya Protocol | Country and year |

**Viruses.** Zoonotic influenza A, coronaviruses, filoviruses (Ebola, Marburg), flaviviruses (dengue, Zika, yellow fever), mpox, Lassa and Nipah. Chikungunya is the pilot and is excluded.

**Time.** No lower limit. Collection up to 31 December 2024. Databases frozen on a single date recorded in the log.

**Inclusion.** A record enters if it states a country of collection from the INSDC controlled vocabulary. Records marked as synthetic constructs, laboratory strains or vaccine strains are excluded. A stated country of collection is the only metadata requirement for H1, H2, H4 and H5; a collection date is required only for H3. There is no completeness threshold for the start of the panel: in the pilot the share of records stating a country swings from year to year with large batch submissions (93% in 2014, 35% in 2015, 93% in 2016), so any threshold rule picks an arbitrary start. The share is reported by virus and year, and a bounds analysis assigns records without a country to the country of the submitting institution. Dependent territories are assigned to the sovereign state in the main analysis and kept separate in a robustness check. Country names are harmonized with a fixed mapping table that is part of the frozen code.

**Access-controlled records.** GISAID records are not used unless written permission is received. If it is, they enter as aggregate counts by country, virus and year in a registered sensitivity analysis, and the primary analysis remains INSDC only.

**Unit.** Country of collection by virus by cohort year (year of record release).

**Retention ratio.** Share of the benefit at a stage held by the country, divided by the share of records collected in that country, within virus and cohort year. Benefits: authorship (fractional), first or last authorship, patent ownership (fractional by applicant), product manufacture. For authorship, the unit is the paper by country of collection: a paper counts once for each country whose records it cites, whatever the number of records. Analyses use the natural logarithm; cells with zero benefit are handled with the inverse hyperbolic sine in the main analysis and by exclusion in a robustness check.

**Follow-up.** Five years after release for papers, ten for patents. Cohorts without full follow-up are dropped from that stage.

## Analysis plan

**H1.** Linear mixed model of log retention ratio on stage (ordered), with random intercepts for country and virus. The test is the slope across stages.

**H2.** The same model with an interaction of stage and income group, adjusted for research spending and researchers per capita in the cohort year.

**H4a.** Difference in differences within countries: influenza against other viruses, before and after 2011, on log retention at the authorship and patent stages. Inference is by a one-sample test on country-level contrasts, which clusters by country. An event study with yearly leads and lags checks pre-2011 trends; a joint test of the leads with p < 0.10 marks the result as inconclusive.

**H4b.** Group-time average treatment effects for staggered adoption (Callaway and Sant’Anna), with never-treated and not-yet-treated countries as controls.

**H3.** Regression of domestic authorship share on the median days from collection to release, by country, virus and year, with country and year fixed effects.

**H5.** Event study around each declared public health emergency of international concern.

**Product stage.** Cox models of time from first record of the virus in a country to first vaccine delivery in that country, by quartile of data contribution, adjusted for income group, reported separately for COVID-19, Ebola and mpox. This stage is descriptive and carries no primary hypothesis.

**Power.** Simulation on synthetic panels with parameters taken from the pilot reuse panel (168 country-year cells, 51 countries; within-country standard deviation of the transformed retention ratio 0.58, between-country 0.59, no serial correlation, 15% of cells filled, 30% of cells at zero). For H4a, with 80 countries the design detects a shift of 0.5 on the transformed scale with power 0.98 and a shift of 0.25 with power 0.53; with 40 countries the figures are 0.81 and 0.31; with 120 countries, power for 0.25 is 0.73. The pilot panel is sparse and comes from one small virus, so these values are a lower bound on noise for large viruses and are reported as such.

**Validation.** Validation is automated and fully scripted; no link is checked by hand. (1) Precision of record-to-paper links: for a stratified random sample of 1,000 route A links, the full text is retrieved from Europe PMC, the passage containing the accession number is extracted, and a large language model classifies it with a fixed prompt as data generated by the authors, data reused from others, or a mention without use. The classification is run twice with independent prompts and agreement is reported as Cohen’s kappa. All passages, prompts and labels are deposited. (2) Recall: route B links are an independent reference set, and recall of route A is the share of route B pairs, among papers with open full text, that text mining also finds. (3) Paper-to-patent links: only citations at or above a fixed confidence score in Reliance on Science are used, with the precision published for that score. If precision is below 0.90 for a linkage route, that route is dropped from the main analysis and reported as a robustness check. The absence of human checking is stated as a limitation.

**Robustness, fixed in advance.** Exclusion of the United States and China; by virus; each linkage route alone; whole counting; follow-up of three and seven years for papers; records deposited by institutions in the country of collection only; exclusion of zero cells.

**Missing data.** Records without country are excluded and counted. No imputation.

## Pilot, deviations and transparency

**Pilot.** Chikungunya virus records are used before registration to test the download, the two linkage routes and the validation procedure, and to calibrate the variance parameters of the power simulation. Pilot results are reported in the Supplementary Information and do not enter any confirmatory test.

**Deviations.** Any change after registration is listed in a table with date, reason and effect on the results. Analyses not registered here are labelled exploratory.

**Code.** The analysis code and its tests are frozen at registration with a checksum manifest. The confirmatory run uses that version.

**Outputs to be shared.** Code, tests, execution logs, linkage tables, country-level panels, validation samples and the pilot report, in a public repository with a DOI.

**Ethics.** Public bibliographic and sequence metadata only; no human participants.

**Use of artificial intelligence.** A large language model (Claude, Anthropic) assists with literature search, code drafting and text drafting. The author defines the design, checks each step and is responsible for all content.

**Not piloted.** The product stage and the country of patent owners were not piloted. The freeze date of the databases is recorded in the execution log of the confirmatory run.

## Pilot results (chikungunya, 21 December 2026)

The download step and the first stage of the chain work on real records. The linkage to papers through Europe PMC and the author countries from OpenAlex were also run. The patent and product stages were not piloted.

| Item | Value |
| --- | --- |
| Records retrieved from NCBI Virus (taxon 37124) | 9,123 |
| Records stating a country of collection | 7,927 (87%) |
| Records stating a collection date | 7,496 (82%) |
| Records stating both | 7,448 (82%) |
| Countries or territories of collection | 116 |
| Records with both country of collection and submitter country | 7,631 |
| Of those, submitted by an institution in another country | 1,743 (23%) |
| Europe PMC papers mentioning chikungunya with a nucleotide accession | 5,634 |

Largest flows from country of collection to submitter country: Paraguay to Brazil (198), Nicaragua to United States (149), Brazil to United States (125), Sudan to United Kingdom (98), Sri Lanka to Singapore (66).

**Consequence for the protocol.** The share of records stating both country and collection date does not rise steadily by release year: it is 97% in 2012, 49% in 2013, 91% in 2014 and 35% in 2015. A threshold rule for the start of the panel would pick an unstable year, so the protocol sets none (see Inclusion).

**Processing note.** The location field mixes country and subdivision (for example “Thailand: Ratchaburi province”). Country is taken as the text before the first colon.

### Pilot: linkage to papers and authorship

| Item | Route A: accession numbers mined by Europe PMC | Route B: reference fields of the records | Both routes |
| --- | --- | --- | --- |
| Record-paper links | 3,901 | 2,280 | 5,739 (442 in common) |
| Papers | 794 | 215 | 887 |
| Pilot records linked to a paper | 1,744 | 2,166 | 3,100 (34% of 9,123) |
| Paper by country units with a domestic author | 32.0% | 63.6% | 34.2% |

With the paper by country of collection as the unit and territories assigned to the sovereign state (1,638 units, 87 countries): 34.2% have at least one author from the country of collection, 29.5% a first or last author, and the mean fractional authorship held by that country is 28.5%. With territories kept separate the first figure is 30.3%.

Retention ratio at the authorship stage, for the 33 countries with at least 20 records: median 0.37; standard deviation of the log ratio 1.21. Lowest: Paraguay 0.00, Sudan 0.05, Dominican Republic 0.06, Nicaragua 0.08. Highest: United States 9.95, Italy 3.51, China 2.95, Netherlands 2.95, France 1.97.

Records deposited by an institution outside the country of collection: 21.7% of 7,628.

The two routes measure different things. Route B is mostly the depositing group’s own paper, so it shows who first publishes the data. Route A captures later use by any group. Pooling them hides a gap of about 30 percentage points.

These figures are descriptive, come from one virus and are not validated. They are not evidence for or against any hypothesis.

**Consequences adopted in this protocol.**

- Territories: Reunion is coded separately from France, which makes French authors external. Rule needed: dependent territories are assigned to the sovereign state in the main analysis and kept separate in a robustness check.
- Weighting: a few papers cite hundreds of records and dominate link counts. The unit for authorship is the paper by country of collection, with each paper counted once per country.
- Coverage: text mining alone links 19% of records to a paper; with the reference fields of the records the figure is 34%. Recall is estimated against the reference fields (see below).
- Country names differ between sources (ISO codes in OpenAlex, names in INSDC). A fixed mapping table is part of the frozen code.

* Two authorship outcomes are registered in place of one: first publication (route B) and reuse (route A links not in route B). H1 and H2 are tested on reuse; first publication is reported beside it.
* Counting by link overstated domestic authorship (50.5% by link against 34.2% by paper and country), which confirms the paper by country unit.
* The between-country standard deviation of the log retention ratio in the pilot is 1.21. The power simulation uses variances taken from the pilot reuse panel (see Power).

### Pilot: patent stage

Of the 886 pilot papers found in OpenAlex, 93 are cited by 282 United States patents (614 citations) in the Reliance on Science file of 25 September 2026: 78 of the cited papers come from route A and 29 from route B. The country of the patent owners was not retrieved in the pilot; it requires the PatentsView tables now hosted on the USPTO Open Data Portal.

The patent stage as piloted covers United States patents only. The protocol states this limit, and applicant country is taken from PatentsView disambiguated assignee and location tables.

### Pilot: recall of text mining

Of 2,280 record-paper pairs in the reference fields of the records, 1,279 involve a paper screened by text mining, and text mining finds 442 of them: recall 0.35. Text-mined links therefore undercount reuse by a wide margin, most likely because accession numbers sit in supplementary files. Consequences fixed in the protocol: reuse counts are reported as lower bounds; the main analyses use shares within the linked set, which are unbiased only if recall does not differ by country of collection; and recall is estimated by income group and reported, with H2 marked inconclusive if recall differs between income groups by more than 10 percentage points.

### Code frozen for registration

`collect.py` (records, two linkage routes, author countries), `build.py` (country harmonization, paper by country units, retention cells), `models.py` (H1, H2, H3, H4a with event study, H4b, H5, product access, Holm correction), `validate.py` (recall, passage sampling, classification prompts), `pathshare.py` and `calibrate.py` (simulation), with 13 tests passing on synthetic data.
