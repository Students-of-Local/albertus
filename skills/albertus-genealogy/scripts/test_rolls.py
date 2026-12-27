import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rolls import section, shortlist, soundex


class Rolls(unittest.TestCase):
    def test_examples(self):
        for name, expected in {"Washington":"W-252", "Pfister":"P-236", "Jackson":"J-250",
                               "Tymczak":"T-522", "Ashcraft":"A-261", "Lee":"L-000",
                               "Van Deusen":"V-532", "Deusen":"D-250"}.items():
            with self.subTest(name=name):
                self.assertEqual(soundex(name), expected)

    def test_multiple_rolls_and_aliases(self):
        rows = ["1. B-100--S-530 Amy", "2. S-530 Bea--S-530 Zoe", "3. S-530 Zoe--Z-550"]
        for name in ("Smith", "Smyth", "SMÍTH"):
            result = shortlist(rows, [name])
            self.assertEqual([n for n, _ in result["candidate_rolls"]], [1, 2, 3])

    def test_unsearchable_is_not_absent(self):
        result = shortlist(["1. B-620--C-500", "2. B-500--D-200", "3. Y-520--A-000",
                            "4. No roll exists for this number.", "5. W-600--Institutions"], ["Zane"])
        self.assertEqual(result["candidate_rolls"], [])
        self.assertEqual(len(result["inspect_manually"]), 3)
        self.assertEqual(result["catalog_says_no_roll"], [4])
        self.assertIn("Leads only", result["status"])

    def test_lettered_rolls_keep_the_full_identifier(self):
        rows = ["1a. A-000--J-250", "1b. J-250--K-050", "2. K-060--Y-000"]
        hits = shortlist(rows, ["Jackson"])
        self.assertEqual([n for n, _ in hits["candidate_rolls"]], ["1a", "1b"])
        self.assertFalse(hits["inspect_manually"])
        self.assertTrue(shortlist(rows[1:], ["Jackson"])["inspect_manually"])

    def test_do_not_borrow_another_series(self):
        for html in ("<h2>One M1</h2><h2>Two M2</h2><pre>1. A-000--Z-000</pre>",
                     "<!-- <h2>One M1</h2><pre>1. A-000--Z-000</pre> -->",
                     "<h2>M1 M2</h2><pre>1. A-000--Z-000</pre>"):
            with self.subTest(html=html), self.assertRaises(ValueError):
                section(html, "M1")

    def test_damaged_ranges_do_not_create_candidates(self):
        for label in ("A-000--B-234--Z-000", "A-000?--Z-000", "A-000--Z-000.1",
                      "A-000 Smith--Z-000 B-200", "A-000----Z-000"):
            with self.subTest(label=label):
                result = shortlist(["1. " + label], ["Abbott"])
                self.assertEqual(result["candidate_rolls"], [])
                self.assertEqual(result["inspect_manually"][0][:2], [1, label])

    def test_missing_data(self):
        raw = "<h2>Test. M202</h2><pre>1. A-000--Z-600</pre>"
        self.assertEqual(len(section(raw, "M202")), 1)
        for source in ("", raw + raw, raw.replace("M202", "M2020")):
            with self.assertRaises(ValueError):
                section(source, "M202")
        for name in ("", "漢", "Mr8", "Øst"):
            with self.assertRaises(ValueError):
                soundex(name)
        with self.assertRaises(ValueError):
            shortlist(["1. A-000--B-000", "1. B-000--C-000"], ["West"])


if __name__ == "__main__":
    unittest.main()
