# Trace one proposed relationship

Use a new local UTF-8 JSON file. Each ID in a list must be unique. Use short local codes for IDs, origins and branches. Begin with an ASCII letter or digit and use only letters and digits in that alphabet plus dot, underscore, colon or hyphen. Limit codes to 64 characters. Keep each text field within 4,096 Unicode code points. Preserve longer passages in a private transcript and cite the relevant excerpt. Preserve names and readings in their original script. Keep the full images and citation log outside any shared folder. This synthetic file is a working example.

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

**Record each statement.** Link it to one claim with a stance of support, oppose or context. Record repository, series, jurisdiction, volume, image or page, line, stable link, access date and informant in the citation. Preserve the exact wording, script and uncertain readings. Use an origin ID for the earliest known information source or list the observation IDs copied in the field called `copies`. Use the same origin for a repeated story from one informant. A clerk's firsthand observation and an account copied on the same page can have different origins. Different IDs alone cannot establish independence.

**Trace the actual copy chain.** Only direct observations supply supporting origins. A derivative keeps the origins of the entries it cites. If any step changes the claim or stance, the audit flags the derivative and copies downstream for an attribution check. A second statement on the same page cannot supply the missing link. Preserve conflicting readings and check the image.

**Trace a long chain in short turns.** Read one statement, its citation and the available IDs. Ask which record it cites directly. Offer the IDs and an unknown option. In a separate pass, ask whether the account is firsthand, copied or unclear. Do not guess from the document type. Require both readings to agree and check the actual words. A record that names no source does not automatically count as independent. Reuse one origin ID when the same person supplied the same information.

Keep unverified rows in your private notes. Resolve each citation separately if a row has several. Never put a guessed origin or a shared placeholder for unknown sources in the ledger. Trace only verified links. Count the distinct roots behind one claim and stance and show their IDs. Leave the total open if any relevant trail is still unknown. For instance, an entry, an index citing it and a note citing the index trace to one account. Another register with no identified informant leaves the total open.

**Compare branches.** Use mother, father or parent for a biological proposal, adoptive for adoption and guardian for guardianship. Every alternative includes the shared branch. Within a branch, give each distinct child, parent and role one claim ID and attach all supporting and opposing observations there. Compare the rivals listed for each claim. If two proposals name different mothers or different fathers, compare those identities even when a proposal also lists one of them as an unspecified parent. Two proposals can share one parent and differ on the other, whether the common parent is recorded once or repeated in each branch. A third biological parent, multiple candidates for one specific role, incompatible roles for one person or a cycle within a branch calls for review. With exactly two proposed biological parents and one specified role, the audit tests the other person in the remaining role only within that branch. Check the premise against the original record. This inference does not establish a role. Repeated ancestors on different paths can be legitimate. A namesake group uses case-insensitive exact names only. Check spelling variants separately.

**Read challenges in context.** `origins.oppose` lists the origins behind challenges, including a contrary interpretation of a copy. Check `direct_opposition` before attributing a denial to the original. A denial of generic parentage also bears on a specific biological role for the same pair in the same branch. On a shared role, `branch_opposition` maps each affected alternative to its generic claim ID. Read that claim's observations before weighing the denial. Keep unaffected branches separate.

**Compare dates.** Use Gregorian YYYY, YYYY-MM or YYYY-MM-DD strings, or a pair of inclusive bounds. Record the original calendar and qualifiers in the citation log. Enter an age only for completed years while alive, using the census reference day where applicable. The calculator advances February 29 birthdays on March 1 in ordinary years. Check local practice. The audit checks each branch against recorded birth and death bounds first. It then tries exact reported ages. A warning to check reported ages against ancestry depends on that assumption. Revisit the reference date, age rounding, informant and namesakes before drawing any conclusion. A feasible timeline by itself cannot establish kinship.

**Weigh a missing entry.** List each volume actually checked, using precisely the same identifiers for the intended event, historic jurisdiction, series and target span. Record how you checked survival, coverage and indexing, including a known positive control. Use false for unknown. A page hit or search-engine result alone cannot clear a span. Only matching qualified intervals combine. Used row numbers start at zero. A null first gap means the stated intervals cover the target. It never proves an event did not occur. Without all three targeting fields, only individual search conditions are reported. Verify the event and jurisdiction by hand.

**Keep it private.** Full output contains user values. Use `python3 -IB scripts/evidence.py --summary family.json` for counts only. Even totals can identify a tiny group. Obtain consent before sharing. Never publish the source ledger. Only people are required. Other arrays may be omitted. Limit a file to 512 claims and 100,000 origin memberships summed over all observations after resolving copies. A full report also allows 100,000 opposing origin references across all claims after inheritance. Summary mode counts issues and claims without expanding those lists. Keep the input at or below 2,000,000 bytes. Split larger projects by question while retaining complete dependencies for each question.

## Recheck a real case

Open the public images below and compare their readings before looking at a published tree. The scans and catalog records were checked on December 26, 2026. These are historical records of enslavement. Transcribe the record's distinctions without equating an allocation with a personal relationship.

1. In the Maryland State Archives, Talbot County Register of Wills [October 1827 distribution, folio 59, PDF page 2](https://msa.maryland.gov/msa/speccol/sc5500/sc5572/000001/000000/000181/pdfs/mdsa_c1860_7.pdf#page=2), a Harriott precedes Frederick in Thomas Auld’s allocation. Record adjacency as context. There is no kinship field.
2. The [January 13 inventory, folio 9, page 5](https://msa.maryland.gov/msa/speccol/sc5500/sc5572/000001/000000/000181/pdfs/mdsa_c1872_35.pdf#page=5) lists Frederick aged nine in the left column and a Harriott aged one in the right. Keep the child, his mother and the October entry separate. The October entry might be the younger namesake or another individual.
3. In [Aaron Anthony’s Ledger A](https://msa.maryland.gov/msa/speccol/sc5500/sc5572/000001/000000/000181/images/douglass_anthony_ledger_a.jpg), the entry for Frederick Augustus names Harriott as mother and gives February 1818. The [item 94 description](https://speccol.msa.maryland.gov/pages/speccol/unit.aspx?speccol=564&serno=1&item=94&subitem=-1) identifies this ledger. A catalog notice and the image belong to one trail. Nine completed years in January would imply a birth from January 14, 1817 through January 13, 1818. Record the conflict and investigate age rounding. Keep the month resolution.
4. Compare Douglass’s account of Harriet Bailey in [the 1845 Narrative, chapter I](https://web.english.upenn.edu/~cavitch/pdf-library/Douglass_Narrative_1845_edition.pdf#page=25) with the [1846 name bridge, folio 36](https://msa.maryland.gov/msa/speccol/sc5500/sc5572/000001/000000/000181/images/jp60_36.jpg). These help identify the family. They do not identify October's Harriott. Seek later accounts with ages and groupings before joining the entries.

Run the evidence tests to repeat the date check. For comparison we also ran the [reference tree tool at its inspected revision](https://github.com/ItIsCuthNotCup/genealogy-agent-skills/tree/93eff598aca24e8cc8f39fcd3db21fddf6bf1483/interactive-family-tree-builder) offline on fabricated people. Try a November birth and a March death in the same year, then move the death to the previous year. Its audit flagged the second chronology only. The ledger flags both. The reference tool offers tree rendering and GEDCOM exchange. This tool does neither. These checks do not compare end-to-end research quality, authenticated collections or real family trees.
