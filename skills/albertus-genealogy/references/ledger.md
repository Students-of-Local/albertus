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

**Record an observation.** Use one row per statement, even if a document supplies several. Preserve repository, series, jurisdiction, volume, image or page, line, stable link, access date and informant in citation. Keep the exact reading and uncertainty. Label the proposed claim and its stance as support, oppose or context. Use either an origin ID for the earliest known information source or copies listing prior observation IDs. Reuse an origin for the same informant repeating a story. Follow derivatives through multiple generations. A clerk's own observation and a copied birthplace on the same page can have different origins. Different IDs cannot establish independence. Verify the origin trail yourself.

**Keep hypotheses separate.** Use mother, father or parent for the biological claim under investigation, adoptive for adoption and guardian for guardianship. The shared branch participates in each alternative. Give mutually exclusive explanations different branch labels. Record one claim per child, parent and role in each effective branch and attach opposing observations to that same ID. A cycle, incompatible roles or a third proposed biological parent requires review. Check chronology across the entire branch. A plausible timeline alone never establishes kinship. Repeated ancestors on different paths can be legitimate. Namesakes are grouped by case-insensitive exact name only. Keep variants in the research log. No name or address automatically connects people.

**Compare dates.** Use Gregorian YYYY, YYYY-MM or YYYY-MM-DD strings or an inclusive pair of bounds. Preserve the original calendar and qualifiers in the citation log. Only enter converted dates with a defensible conversion or range. Enter an age only for completed years at the event while alive. February 29 birthdays advance on March 1 in non-leap years here. Recheck local practice. Use the census reference date where applicable. Age ranges are compatibility checks. Rounding, an informant error or a different namesake could explain a discrepancy.

**Weigh a missing entry.** List each volume actually checked, using precisely the same identifiers for the intended event, historic jurisdiction, series and target span. Record how you checked survival, coverage and indexing, including a known positive control. Use false for unknown. A page hit or search-engine result alone cannot clear a span. Only matching qualified intervals combine. Used row numbers start at zero. A null first gap means the stated intervals cover the target. It never proves an event did not occur. Without all three targeting fields, only individual search conditions are reported. Verify the event and jurisdiction by hand.

**Keep it private.** Full output contains user values. Use `python3 -IB scripts/evidence.py --summary family.json` for counts only. Even totals can identify a tiny group. Obtain consent before sharing. Never publish the source ledger. Only people are required. Other arrays may be omitted. Limit a file to 512 claims and 100,000 origin memberships summed over all observations after resolving copies. Keep files under 2 MB and split large projects by question, retaining complete dependencies for each question.
