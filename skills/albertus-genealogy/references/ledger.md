# Trace one proposed relationship

Use a new local UTF-8 JSON file. Each ID in a list must be unique. Use short local codes for IDs, origins and branches. Begin with an ASCII letter or digit and use only letters and digits in that alphabet plus dot, underscore, colon or hyphen. Limit codes to 64 characters. Preserve names and readings in their original script. Keep the full images and citation log outside any shared folder. This synthetic file is a working example.

~~~json
{
  "people": [
    {"id":"c","name":"J. Reed","birth":"1881-07"},
    {"id":"a","name":"M. Reed","death":"1878"},
    {"id":"b","name":"M. Reed"}
  ],
  "claims": [
    {"id":"A","child":"c","parent":"a","role":"mother","branch":"east"},
    {"id":"B","child":"c","parent":"b","role":"mother","branch":"west"}
  ],
  "observations": [
    {"id":"entry","claim":"A","stance":"support","origin":"R1","citation":"Town register 4, page 31, line 8","reading":"M. Reed"},
    {"id":"index","claim":"A","stance":"support","copies":["entry"],"citation":"Town index R, card 6","reading":"M Reed"},
    {"id":"note","claim":"B","stance":"context","origin":"R2","citation":"School register 2, page 16","reading":"guardian M. Reed"}
  ],
  "ages": [{"person":"c","on":"1891-06-01","age":9,"citation":"Register 3, folio 10"}],
  "searches": [{"claim":"B","target_place":"East","place":"East","target_event":"birth","event":"birth","series":"Civil births","target":["1880","1882"],"span":["1880","1881"],"pages":"Vol. 1, pages 1 to 97","expected":true,"survives":true,"examined":true,"control":true}]
}
~~~

From the skill folder run `python3 -IB scripts/evidence.py family.json`. Use Python 3.10 or newer. The command reports the conflicting chronology for A, one supporting origin for A and the first uncovered day of 1882. B remains open. A guardian's name does not establish motherhood. Exit 0 means the ledger parsed. Exit 2 needs a schema, date, file or reference correction. No network or tree writes.

**Record an observation.** Use one row per statement, even if a document supplies several. Preserve repository, series, jurisdiction, volume, image or page, line, stable link, access date and informant in citation. Keep the exact reading and uncertainty. Label the proposed claim and its stance as support, oppose or context. Use either an origin ID for the earliest known information source or copies listing prior observation IDs. Reuse an origin for the same informant repeating a story. Follow derivatives through multiple generations. A clerk's own observation and a copied birthplace on the same page can have different origins. Only direct observations contribute supporting origins. For safety, origins.oppose tracks the provenance of every challenge, including an opposing reading of the same document. Consult direct_opposition before attributing a denial to the original. A challenge is not another independent witness. A derivative keeps its provenance. If its source observations do not supply the same stance on the same claim, check the inference separately. A denial of biological parentage also bears on specific biological roles in compatible branches. Different IDs cannot establish independence. Verify the origin trail yourself.

**Keep hypotheses separate.** Use mother, father or parent for the biological claim under investigation, adoptive for adoption and guardian for guardianship. The shared branch participates in each alternative. Give mutually exclusive explanations different branch labels. Record one claim per child, parent and role in each effective branch and attach opposing observations to that same ID. A cycle, incompatible roles or a third proposed biological parent requires review. Check chronology across the entire branch. A plausible timeline alone never establishes kinship. Repeated ancestors on different paths can be legitimate. Namesakes are grouped by case-insensitive exact name only. Keep variants in the research log. No name or address automatically connects people.

**Compare dates.** Use Gregorian YYYY, YYYY-MM or YYYY-MM-DD strings or an inclusive pair of bounds. Preserve the original calendar and qualifiers in the citation log. Only enter converted dates with a defensible conversion or range. Enter an age only for completed years at the event while alive. February 29 birthdays advance on March 1 in non-leap years here. Recheck local practice. Use the census reference date where applicable. Age ranges are compatibility checks. Rounding, an informant error or a different namesake could explain a discrepancy.

**Weigh a missing entry.** List each volume actually checked, using precisely the same identifiers for the intended event, historic jurisdiction, series and target span. Record how you checked survival, coverage and indexing, including a known positive control. Use false for unknown. A page hit or search-engine result alone cannot clear a span. Only matching qualified intervals combine. Used row numbers start at zero. A null first gap means the stated intervals cover the target. It never proves an event did not occur. Without all three targeting fields, only individual search conditions are reported. Verify the event and jurisdiction by hand.

**Keep it private.** Full output contains user values. Use `python3 -IB scripts/evidence.py --summary family.json` for counts only. Even totals can identify a tiny group. Obtain consent before sharing. Never publish the source ledger. Only people are required. Other arrays may be omitted. Limit a file to 512 claims and 100,000 origin memberships summed over all observations after resolving copies. Keep files under 2 MB and split large projects by question, retaining complete dependencies for each question.

## Recheck a real case

Open the public images below and compare their readings before looking at a published tree. The scans and catalog records were checked on December 26, 2026. These are historical records of enslavement. Transcribe the record's distinctions without equating an allocation with a personal relationship.

1. In the Maryland State Archives, Talbot County Register of Wills [October 1827 distribution, folio 59, PDF page 2](https://msa.maryland.gov/msa/speccol/sc5500/sc5572/000001/000000/000181/pdfs/mdsa_c1860_7.pdf#page=2), a Harriott precedes Frederick in Thomas Auld’s allocation. Record adjacency as context. There is no kinship field.
2. The [January 13 inventory, folio 9, page 5](https://msa.maryland.gov/msa/speccol/sc5500/sc5572/000001/000000/000181/pdfs/mdsa_c1872_35.pdf#page=5) lists Frederick aged nine in the left column and a Harriott aged one in the right. Keep the child, his mother and the October entry separate. The October entry might be the younger namesake or another individual.
3. In [Aaron Anthony’s Ledger A](https://msa.maryland.gov/msa/speccol/sc5500/sc5572/000001/000000/000181/images/douglass_anthony_ledger_a.jpg), the entry for Frederick Augustus names Harriott as mother and gives February 1818. The [item 94 description](https://speccol.msa.maryland.gov/pages/speccol/unit.aspx?speccol=564&serno=1&item=94&subitem=-1) identifies this ledger. A catalog notice and the image belong to one trail. Nine completed years in January would imply a birth from January 14, 1817 through January 13, 1818. Record the conflict and investigate age rounding. Keep the month resolution.
4. Compare Douglass’s account of Harriet Bailey in [the 1845 Narrative, chapter I](https://web.english.upenn.edu/~cavitch/pdf-library/Douglass_Narrative_1845_edition.pdf#page=25) with the [1846 name bridge, folio 36](https://msa.maryland.gov/msa/speccol/sc5500/sc5572/000001/000000/000181/images/jp60_36.jpg). These help identify the family. They do not identify October's Harriott. Seek later accounts with ages and groupings before joining the entries.

Run the evidence tests to repeat the date check. For comparison we also ran the [reference tree tool at its inspected revision](https://github.com/ItIsCuthNotCup/genealogy-agent-skills/tree/93eff598aca24e8cc8f39fcd3db21fddf6bf1483/interactive-family-tree-builder) offline on fabricated people. Try a November birth and a March death in the same year, then move the death to the previous year. Its audit flagged the second chronology only. The ledger flags both. The reference tool offers tree rendering and GEDCOM exchange. This tool does neither. These checks do not compare end-to-end research quality, authenticated collections or real family trees.
