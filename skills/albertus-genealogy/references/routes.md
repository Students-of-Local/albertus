# Archive routes for a stalled search

Choose by missing fact. The [source post](https://x.com/ItsCuthulhu/status/2136583701379338464) suggested these avenues. Its family examples are not evidence for another family.

| Block | Search | What to check before concluding |
| --- | --- | --- |
| Ambiguous identity | Build the [family, associates and neighbors network](https://cms-z-assets.familysearch.org/c2/50/170880cb940e230e4a88c839bf3e/your-ancestors-fan-club.pdf). Read preceding and following households, baptism sponsors, marriage witnesses, travel contacts and boarders. | Track people across dates. Shared origin, employment or lodging can also explain proximity. |
| Missing index hit | Look up collection scope, roll boundaries, guide cards, corrections and institutional sections. Use [NARA's 1920 card arrangement](https://www.archives.gov/research/census/publications-microfilm-catalogs-census/1920/part-01.html). | Bisect only a verified ordered segment. Sample its beginning, middle and end. Scan around boundaries, gaps and restarts. Follow the card to the schedule and cite both. |
| Bad name OCR | In [Chronicling America](https://www.loc.gov/collections/chronicling-america/), vary house number, abbreviated street, employer, occupation, union, church and nearby crossings. Try street and year without the name. | Confirm historical numbering and any street rename in directories. Inspect the page and adjacent columns. OCR can misread numbers too. |
| Later marks on a ship list | Transcribe the mark exactly, with column, date, port, vessel and line. Consult the [period-specific manifest guide](https://www.jewishgen.org/infofiles/Manifests/occ/). | District numbers changed. Verification does not establish completed naturalization. Form 505 can occur without a certificate of arrival. Search petitions and court indexes separately. |
| Unknown parents or birthplace | Compare application, claim and death entries in [NUMIDENT](https://www.archives.gov/research/genealogy/electronic-records). Trace siblings and their civil records. Check [SSA options](https://www.ssa.gov/foia/request.html) before requesting an original SS-5. | An extract may omit parents and birthplace. Note redactions and who supplied each name. No universal coverage. |
| Missing origin for a U.S. resident | Check the [1942 fourth registration](https://www.archives.gov/files/research/military/ww2/draft-cards-fourth-registration.pdf) for eligible men and [historical passport applications](https://www.archives.gov/research/passport) for travelers. Read the reverse and enclosures. | Check local survival, date eligibility and actual granularity of birthplace. Registration does not establish service. Many people traveled without passports. |
| Family members disappear | Compare [cemetery records](https://www.familysearch.org/en/fieldops/article/cemetery-records), plot owners, burial registers, funeral notices and fraternal benefit or membership lists. | Separate purchaser, grave occupant and beneficiary. Verify relationships elsewhere. |
| No will | Search administrations, petitions, bonds, receipts, partitions and deeds in the correct jurisdiction. Compare [probate access in Philadelphia](https://www.phila.gov/services/birth-marriage-life-events/death-probate-and-inheritances/request-probate-records/) or [PRONI revision books](https://www.proni.gov.uk/valuation-revision-books) where applicable. | Trace the parcel across revisions. A change in occupier alone establishes neither death nor inheritance. Check omitted heirs and remarriages. |
| Discovery stalls | Use the [Library of Congress API guide](https://www.loc.gov/apis/additional-apis/chronicling-america-api/) or the relevant archive's documented public search. Save query, filters, collection ID, page cursor, hits examined and unsearched pages. | Verify access, rate limits, digitization and OCR coverage. Switch to the public catalog or finding aid if needed. Never infer no records from an access failure. |
| Several possible villages | Reconstruct households across a bounded parish or townland and one neighboring jurisdiction. Compare sponsors, repeated names and outgoing migrants. Only with consent, use [documentary and genetic evidence together](https://cms-b-assets.familysearch.org/f0/87/fa2ef5c748799bdf5f3fb0cc4034/a-beginners-guide-to-using-dna-to-build-your-family-tree-stoddard.pdf). | DNA groupings can suggest a line to investigate. Shared ancestors through multiple paths can mislead. A cluster or surname cannot identify an exact village by itself. |

Keep original forms and plausible phonetic variants. The [National Park Service](https://www.nps.gov/elis/learn/historyculture/trace-ancestors.htm) explains the ship manifest workflow. Avoid assuming an inspector renamed the family.

## Offline roll lookup

Save the appropriate NARA catalog HTML from the [1920 index](https://www.archives.gov/research/census/publications-microfilm-catalogs-census/1920/part-02.html). Select its state publication number. From the kit directory run the following example with [part 5](https://www.archives.gov/research/census/publications-microfilm-catalogs-census/1920/part-05.html) saved as `catalog.html`.

```sh
python3 -B scripts/rolls.py catalog.html M1584 Smith Smyth
python3 -B scripts/test_rolls.py
```

Use the [NARA Soundex rules](https://www.archives.gov/research/census/soundex). Supply each plausible Latin transcription separately, including appropriate versions with and without a surname particle. Preserve the original. The helper folds ordinary diacritics. Avoid speculative transliterations. The tool reads local HTML only. It reports candidate ranges and catalog anomalies separately. It does not search within film images.

For Pennsylvania, Smith and Smyth produce S-530. Check rolls 606 through 614 before using the relevant given name to narrow the range. At the John boundary inspect both 610 and 611. A household card may be indexed under another person's first name. Record the enumeration district, sheet, line and image from the actual return. If the page layout is unsupported or the result is empty, inspect the catalog directly.
