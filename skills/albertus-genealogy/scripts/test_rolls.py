import subprocess
import tempfile
import unittest
from unittest.mock import patch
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
        rows = ["1a. A-000--J-250", "1b. J-250--K-500", "2. K-600--Y-000"]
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

    def test_out_of_sequence_cards_need_inspection_even_outside_range(self):
        for gap in (" ", "  ", "\t", "&nbsp;", "&#x2003;"):
            rows = section(f"<h2>M1</h2><pre>1. J-000 Adam--M-000 W. (Mixed{gap}CODES)</pre>", "M1")
            for name in ("Lee", "Smith"):
                with self.subTest(name=name, gap=gap):
                    result = shortlist(rows, [name])
                    self.assertEqual(len(result["candidate_rolls"]), int(name == "Lee"))
                    self.assertEqual(result["inspect_manually"], [[1, "inspect mixed codes beyond the endpoints"]])

    def test_names_titles_and_initials(self):
        row = "1. A-000 G.A.--Z-000 (Sister) Winifred M."
        result = shortlist([row], ["Smith"])
        self.assertFalse(result["inspect_manually"])
        self.assertEqual(result["candidate_rolls"], [[1, row[3:]]])

    def test_damaged_ranges_do_not_create_candidates(self):
        for label in ("A-000--B-234--Z-000", "A-000?--Z-000",
                      "A-000 --Z-000 ?", "A-000 --Z-000 ?Ann", "A-000 ?--Z-000",
                      "A-000--Z-000 Jan...", "A-000--Z-000 (John", "A-000--Z-000 ()", "A-000--Z-000.1",
                      "A-000 Smith--Z-000 B-200", "A-000----Z-000"):
            with self.subTest(label=label):
                result = shortlist(["1. " + label], ["Abbott"])
                self.assertEqual(result["candidate_rolls"], [])
                self.assertEqual(result["inspect_manually"][0][:2], [1, label])

    def test_series_and_roll_block_must_stay_together(self):
        start, block = "<section><h2>M1</h2>", "<pre>1. A-000--Z-600</pre>"
        self.assertEqual(section(start + block + "</section>", "M1"), ["1. A-000--Z-600"])
        with self.assertRaises(ValueError):
            section(start + "</section>" + block, "M1")

    def test_private_arguments_on_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "private-input"
            page.write_text("<h2>M1</h2><pre>1. A-000--Z-600</pre>", encoding="utf-8")
            cmd = [sys.executable, "-IB", str(Path(__file__).with_name("rolls.py")), str(page), "M1"]
            for args in (["Smith", "--PrivateSurname"], ["PrivateSurname1"], ["--PrivateSurname"]):
                result = subprocess.run(cmd + args, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(result.stdout)
                self.assertNotIn(b"PrivateSurname", result.stderr)
                self.assertNotIn(b"private-input", result.stderr)
            self.assertEqual(subprocess.run(cmd + ["Lee"], capture_output=True).returncode, 0)

    def test_catalog_limit_and_private_parser_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "private-input"
            cmd = [sys.executable, "-IB", str(Path(__file__).with_name("rolls.py")), str(page), "M1", "Lee"]
            valid = "<h2>M1</h2><pre>1. A-000 André--Z-000</pre>".encode().ljust(2_000_000)
            page.write_bytes(valid)
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            for data in (valid + b" ", b"<![PrivateSurname]>", b"\xff"):
                page.write_bytes(data)
                result = subprocess.run(cmd, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(result.stdout)
                self.assertEqual(result.stderr.splitlines(), [
                    b"Check the saved catalog, unique roll order, publication and Latin transcription."])
        # Parser versions differ in their handling of invalid marked sections.
        for failure in (AssertionError, NotImplementedError):
            with patch("rolls.Catalog.feed", side_effect=failure("PrivateSurname")):
                with self.assertRaisesRegex(ValueError, "^Invalid catalog markup"):
                    section("<![PrivateSurname]>", "M1")

    def test_gap_and_explicit_absence(self):
        rows = ["1. A-000--B-200", "2. C-000--E-400", "3. F-000--X-600"]
        for middle, warnings, absent in ((rows[1:2], [], []), ([], [[2, 2, "unlisted numbers"]], []),
                                         (["2. No roll exists for this number."], [], [2])):
            result = shortlist(rows[:1] + middle + rows[2:], ["Lee"])
            self.assertEqual(result["inspect_manually"], warnings)
            self.assertEqual(result["catalog_says_no_roll"], absent)
            self.assertEqual(result["candidate_rolls"][0][0], 3)

    def test_code_digits_and_trailing_padding(self):
        for hi in ("S-539", "T-705", "K-050", "K-060", "T-206", "W-008", "S-053"):
            with self.subTest(code=hi):
                result = shortlist(["1. A-000--" + hi], ["Smith"])
                self.assertFalse(result["candidate_rolls"])
                self.assertEqual(len(result["inspect_manually"]), 1)
        self.assertTrue(shortlist(["1. A-000--S-530"], ["Smith"])["candidate_rolls"])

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
