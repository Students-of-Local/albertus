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

    def test_feasible_chain(self):
        a = dict(id="a", name="A", birth="1900", death="1910")
        b = dict(id="b", name="B", birth=["1890", "1920"])
        first = dict(id="A", child="b", parent="a", role="mother")
        second = dict(id="B", child="c", parent="b", role="parent", branch="one")
        for year, branch, conflict in [("1895", "shared", True), ("1912", "shared", False), ("1895", "two", False)]:
            first.update(branch=branch)
            c = dict(id="c", name="C", birth=year)
            with self.subTest(year=year, branch=branch):
                self.assertEqual(bool(ev.audit(dict(people=[a, b, c], claims=[second, first]))["issues"]), conflict)
        del b["birth"]
        for year in ("1899", "1908"):
            b.update(death=year)
            with self.subTest(death=year):
                self.assertEqual(bool(ev.audit(dict(people=[a, b], claims=[first]))["issues"]), year == "1899")

    def test_effective_branch(self):
        people = [dict(id=i, name=i) for i in "ab"]
        a = dict(id="A", child="b", parent="a", role="mother")
        b = dict(a, id="B", branch="one")
        data = dict(people=people, claims=[a, b])
        for role, branch, conflict in [("father", "shared", True), ("father", "two", False), ("parent", "one", False)]:
            a.update(branch=branch)
            b.update(role=role)
            with self.subTest(role=role, branch=branch):
                self.assertEqual(bool(ev.audit(data)["issues"]), conflict)
        b.update(role="mother")
        data["observations"] = self.data["observations"]
        data["observations"][-1]["stance"] = "oppose"
        for branch in ("shared", "one"):
            with self.subTest(branch=branch), self.assertRaises(ValueError):
                ev.audit(dict(data, claims=[dict(a, branch=branch), b]))
        self.assertEqual(len(ev.audit(dict(data, claims=[dict(a, branch="two"), b]))["claims"]), 2)
        claims = [dict(a, id=f"C{i}", branch=f"b{i}") for i in range(513)]
        self.assertEqual(len(ev.audit(dict(people=people, claims=claims[:512]))["claims"]), 512)
        self.assertRaises(ValueError, ev.audit, dict(people=people, claims=claims))

    def test_visible_records(self):
        item = dict(self.data["observations"][0], reading="می\u200cروم")
        ev.audit(dict(self.data, observations=[item]))
        for change in [dict(origin="R1\u200b"), dict(id="a\u202e"), dict(reading="\u200b"),
                       dict(citation="\u200b"), dict(citation=""), dict(copies=["entry"])]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                ev.audit(dict(self.data, observations=[dict(item, **change)]))

    def test_expansion(self):
        item = self.data["observations"][0]
        ids = [f"r{i:03}" for i in range(1000)]
        entries = [dict(item, id=k, origin=k) for k in ids]
        clone = dict(self.data["observations"][1], id="all", copies=ids)
        entries += [clone] + [dict(clone, id=f"x{i}", copies=["all"]) for i in range(98)]
        ledger = dict(self.data, observations=entries)
        self.assertEqual(ev.audit(ledger)["provenance"]["x97"], ids)
        entries.append(dict(item, id="extra"))
        with self.subTest(operation="audit"), self.assertRaises(ValueError):
            ev.audit(ledger)
        self.summary(json.dumps(ledger), 2)

    def test_private(self):
        people = [dict(id=i, name=f"private{i}") for i in "ac"]
        note = dict(self.data["observations"][0], id="privateID", citation="privatePage", reading="privateText")
        valid = json.dumps(dict(people=people, claims=self.data["claims"][:1], observations=[note]))
        counts = dict(ages=0, claims=1, coverage=0, issues=0, namesakes=0, provenance=1, searches=0)
        self.summary(valid, 0, counts)
        self.summary('{"people":[],' + valid[1:], 2)

    def summary(self, text, code, counts=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private.json"
            path.write_text(text)
            r = subprocess.run([sys.executable, "-IB", ev.__file__, "--summary", path], capture_output=True)
            self.assertEqual(r.returncode, code)
            self.assertNotIn(b"private", r.stdout + r.stderr)
            if not code:
                self.assertEqual(json.loads(r.stdout), counts)
                self.assertTrue(all(type(v) is int for v in json.loads(r.stdout).values()))
            else:
                self.assertEqual(r.stdout, b"")
                self.assertTrue(r.stderr.strip())
            self.assertEqual(path.read_text(), text)


if __name__ == "__main__":
    unittest.main()
