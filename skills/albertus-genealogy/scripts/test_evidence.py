"""Offline controls. The example is read directly from the guide."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evidence as ev


class Evidence(unittest.TestCase):
    def setUp(self):
        doc = Path(__file__).resolve().parents[1] / "references/ledger.md"
        self.data = json.loads(doc.read_text().split("~~~json")[1].split("~~~")[0])

    def test_ledger(self):
        report = ev.audit(self.data)
        self.assertEqual(report["claims"]["A"]["origins"]["support"], ["R1"])
        self.assertIn(["maternal death before birth", "A"], report["issues"])
        self.assertEqual(report["namesakes"], [["a", "b"]])
        self.assertEqual(report["coverage"][0]["first_gap"], "1882-01-01")
        row, = self.data["searches"]
        second = dict(row, span="1882", place="West")
        self.data["searches"].append(second)
        self.assertIsNotNone(ev.audit(self.data)["coverage"][0]["first_gap"])
        second["place"] = row["place"]
        self.assertIsNone(ev.audit(self.data)["coverage"][0]["first_gap"])

    def test_sources(self):
        entry, index, note = self.data["observations"]
        note.update(citation=entry["citation"], claim="A", stance="oppose")
        report = ev.audit(self.data)
        self.assertEqual(report["claims"]["A"]["origins"]["oppose"], ["R2"])
        del entry["origin"]
        for ref in (index["id"], entry["id"], "unknown"):
            entry["copies"] = [ref]
            with self.assertRaises(ValueError):
                ev.audit(self.data)

    def test_branches(self):
        claims = self.data["claims"]
        claims.append(dict(id="C", child="b", parent="c", role="parent", branch="east"))
        self.assertNotIn(["ancestry cycle", "east"], ev.audit(self.data)["issues"])
        claims[-1]["branch"] = "shared"
        self.assertIn(["ancestry cycle", "west"], ev.audit(self.data)["issues"])

    def test_joint_dates(self):
        self.assertEqual(str(ev.age_window("1900-02-28", 3)[0]), "1896-02-29")
        row = dict(person="p", on=["1783", "1800"], age=7, citation="Roll 1")
        p = dict(id="p", name="A", birth="1781", death="1786")
        self.assertTrue(ev.audit(dict(people=[p], ages=[row]))["issues"])
        p["death"] = "1789"
        self.assertFalse(ev.audit(dict(people=[p], ages=[row]))["issues"])

    def test_private(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private.json"
            for text, code in [(json.dumps(self.data), 0), ('{"private":1,"private":2}', 2)]:
                path.write_text(text)
                r = subprocess.run([sys.executable, "-IB", ev.__file__, "--summary", path], capture_output=True)
                self.assertEqual(r.returncode, code)
                self.assertNotIn(b"private", r.stdout + r.stderr)
                if not code:
                    self.assertTrue(all(type(v) is int for v in json.loads(r.stdout).values()))
                self.assertEqual(path.read_text(), text)


if __name__ == "__main__":
    unittest.main()
