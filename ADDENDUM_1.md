# Addendum 1 to the registered protocol (v1.0, doi:10.5281/zenodo.25508175)

Date: 21 December 2026 (local time, UTC-3).

## State of data access when this addendum was written

Collection of the confirmatory viruses had started. Sequence records, record-paper links and author countries had been downloaded for Nipah, Marburg and Zika viruses, and the Lassa download was running. Only record counts and download logs had been seen: no outcome (authorship share, retention ratio, patent ownership) had been computed or viewed for any confirmatory virus. The choices below were made on the pilot virus (chikungunya) only.

## 1. Correction: the registered code was incomplete

Version 1.0 described its code as covering all hypotheses. It contained the statistical models but not the code that builds the patent stage or the product stage. `patents.py`, added here, builds the patent stage. The product stage is still not coded and will be the subject of a later addendum, written before product data are collected.

## 2. Correction: H1 and H2 end at patents

The protocol states H1 as a decline from authorship to patents to product manufacture, and also states that the product stage is descriptive and carries no primary hypothesis. These statements conflict, and too few products exist per virus to build a country panel. H1 and H2 are therefore tested on two stages, authorship (reuse) and patent ownership. Products are reported descriptively.

## 3. Confidence threshold for patent citations

The protocol required a fixed confidence score in Reliance on Science without giving its value. It is set at 5 or higher (scale 1 to 10). Published use of the same threshold reports precision above 99% (arXiv:2108.03722). In the pilot, 608 of 614 citations meet it.

## 4. Source of patent owner countries

PatentsView disambiguated assignee and location tables, release of 31 December 2024, from the copy deposited at Zenodo (doi:10.5281/zenodo.15783125, CC BY 4.0). The current release requires a USPTO.gov account. Patents granted after 2024 have no owner in this source and are excluded and counted.

## 5. Limits seen in the pilot, stated before the confirmatory analysis

- 282 patents cite pilot papers; 228 have an owner with a known country, and 78% of ownership is in the United States. The source covers United States patents only, so home advantage of United States owners is part of this figure. H1 and H2 are reported with and without the United States, and the patent stage is described as ownership of United States patents, not of patents in general.
- 54 of 67 pilot country-year cells (81%) hold no patent ownership. A decline from authorship to patents can therefore reflect the floor at zero. As an added analysis, H1 is also reported on data pooled over years, one value per country and virus.

## 6. Failed start

A first start of the collection driver on 21 December 2026 failed because of a file name conflict and retrieved no data. The log is kept.
