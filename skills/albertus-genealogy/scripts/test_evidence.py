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

    def test_role_bounds_are_local_to_each_branch(self):
        people = [dict(id="z", name="Z", birth="1910"), dict(id="a", name="A", death="1901"),
                  dict(id="b", name="B"), dict(id="c", name="C")]
        for common in (True, False):
            for roles in (("father", "mother"), ("mother", "father")):
                rows = [dict(id=k, parent=k, child="z", role=r, branch=k) for k, r in zip("bc", roles)]
                rows.extend(dict(id="a"+x, parent="a", child="z", role="parent", branch=x)
                            for x in (["shared"] if common else ["b", "c"]))
                for order in (rows, rows[::-1]):
                    result = ev.audit(dict(people=people, claims=order))
                    self.assertEqual(result["issues"], [
                        ["ancestry dates incompatible", "bc"[roles.index("father")], "z"]])
                    self.assertFalse(any(r["rivals"] for r in result["claims"].values()))
        rows = [dict(id=k, parent=k, child="z", role="parent") for k in "ab"]
        self.assertFalse(ev.audit(dict(people=people, claims=rows))["issues"])

    def test_role_alternatives(self):
        people = [dict(id=k, name=k) for k in "az"]
        a = dict(id="a", parent="a", child="z", role="mother", branch="west")
        for role in ("mother", "father", "parent", "guardian", "adoptive"):
            b = dict(a, id="b", role=role, branch="east")
            result = ev.audit(dict(people=people, claims=[a, b]))
            for key, other in (("a", "b"), ("b", "a")):
                self.assertEqual(result["claims"][key]["rivals"], [other] if role == "father" else [])

    def test_pedigree_collapse(self):
        people = [dict(id=k, name=k, birth=y) for k, y in zip("abcd", ["1820", "1850", "1854", "1882"])]
        links = [dict(id=p+c, parent=p, child=c, role="parent") for p, c in ("ab", "ac", "bd", "cd")]
        self.assertFalse(ev.audit(dict(people=people, claims=links))["issues"])

    def test_bound_unicode_before_normalization(self):
        self.assertEqual(ev.text("e\u0301" * 2048), "e\u0301" * 2048)
        with self.assertRaises(ValueError):
            ev.text("A" + "\u0315\u0300" * 2048)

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

    def test_separate_components(self):
        people = [dict(id=k, name=k) for k in "abcd"]
        people[2]["birth"], people[3]["death"] = "1900", "1890"
        links = [dict(id=a, parent=a, child=b, role="parent") for a, b in ("ab", "ba", "cd")]
        for subset in (links, links[1:]):
            issues = ev.audit(dict(people=people, claims=subset))["issues"]
            self.assertIn(["ancestry dates incompatible", "shared", "d"], issues)
            self.assertEqual(["ancestry cycle", "shared"] in issues, subset == links)

    def test_generic_parents(self):
        people = [dict(id=k, name=k) for k in "abcd"]
        links = [dict(id=k, parent=k, child="d", role="parent", branch=k) for k in "abc"]
        links[0]["branch"] = "shared"
        self.assertEqual(ev.audit(dict(people=people, claims=links))["claims"]["b"]["rivals"], ["c"])
        self.assertFalse(ev.audit(dict(people=people, claims=links[1:]))["claims"]["b"]["rivals"])

    def test_overlapping_opposition(self):
        a, b = self.data["claims"]
        b.update(parent=a["parent"], role="parent")
        self.data["observations"][-1]["stance"] = "oppose"
        for branch, expected in [("west", []), ("east", ["R2"]), ("shared", ["R2"])]:
            b["branch"] = branch
            self.assertEqual(ev.audit(self.data)["claims"]["A"]["origins"]["oppose"], expected)

    def test_copy_is_not_a_vote(self):
        entry, index, note = self.data["observations"]
        note["claim"] = "A"
        index["copies"].append("note")
        for stance, expected in [("context", []), ("support", ["R1"])]:
            entry["stance"] = stance
            report = ev.audit(self.data)
            self.assertEqual(report["claims"]["A"]["origins"]["support"], expected)
            self.assertEqual(report["provenance"]["index"], ["R1", "R2"])
            self.assertIn(["check attribution of derived statement", "index"], report["issues"])
        index["reading"] = "양"
        for field in ("citation", "reading"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                ev.audit(dict(self.data, observations=[entry, note, dict(index, **{field: "\u3164"})]))

    def test_dated_readings(self):
        self.assertEqual([d.isoformat() for d in ev.age_window("1827-01-13", 9)], ["1817-01-14", "1818-01-13"])
        p = dict(id="F", name="Frederick", birth="1818-02")
        row = dict(person="F", on="1827-01-13", age=9, citation="Talbot County inventory, folio 9")
        self.assertTrue(ev.audit(dict(people=[p], ages=[row]))["issues"])
        for death, conflict in [("1901-03", True), ("1900-03", True), ("1901-12", False)]:
            p.update(birth="1901-11", death=death)
            self.assertEqual(bool(ev.audit(dict(people=[p]))["issues"]), conflict)

    def test_copy_path_controls_attribution(self):
        entry, index, note = self.data["observations"]
        note.update(origin=entry["origin"], stance="support")
        later = dict(index, id="later", copies=["index"])
        for source, stance, suspect in [("entry", "support", False), ("note", "support", True),
                                         ("entry", "context", True)]:
            with self.subTest(source=source, stance=stance):
                index.update(copies=[source], stance=stance)
                data = dict(self.data, observations=[later, note, index, entry])
                out = ev.audit(data)
                self.assertEqual(out["provenance"]["later"], ["R1"])
                flagged = {i[1] for i in out["issues"] if i[0] == "check attribution of derived statement"}
                self.assertEqual(flagged, {"index", "later"} if suspect else set())

    def test_local_opposition(self):
        a, b = self.data["claims"]
        a.update(branch="shared")
        b.update(parent=a["parent"], role="parent", branch="east")
        self.data["observations"][-1]["stance"] = "oppose"
        self.data["claims"].append(dict(b, id="C", branch="west"))
        report = ev.audit(self.data)["claims"]
        self.assertEqual(report["A"]["origins"]["oppose"], [])
        self.assertEqual(report["A"]["branch_opposition"], {"east": "B"})
        self.assertEqual(report["B"]["origins"]["oppose"], ["R2"])
        self.assertEqual(report["C"]["origins"]["oppose"], [])

    def test_parent_sets(self):
        people = [dict(id=k, name=k) for k in "abcd"]
        a, b, c = [dict(id=k, parent=k, child="d", role="parent") for k in "abc"]
        for branch in ("shared", "east"):
            report = ev.audit(dict(people=people, claims=[dict(x, branch=branch) for x in (a, b, c)]))
            for key in "abc":
                with self.subTest(branch=branch, key=key):
                    self.assertEqual(set(report["claims"][key]["rivals"]), set("abc") - {key})
        for role in ("father", "parent"):
            repeated = [dict(a, role=role, branch=k, id=k) for k in ("east", "west")]
            for anchor in (repeated, [dict(a, role=role)]):
                claims = anchor + [dict(b, branch="east"), dict(c, branch="west")]
                report = ev.audit(dict(people=people, claims=claims))
                for key, other in ("bc", "cb"):
                    with self.subTest(role=role, anchor=anchor, key=key):
                        self.assertEqual(report["claims"][key]["rivals"], [other])
                self.assertFalse(report["issues"])

    def test_explicit_competitors_survive_a_repeated_generic_parent(self):
        people = [dict(id=k, name=k) for k in "abcz"]
        for role, other in (("mother", "father"), ("father", "mother")):
            rows = [dict(id="a", child="z", parent="a", role=role, branch="west"),
                    dict(id="b", child="z", parent="b", role=other, branch="west"),
                    dict(id="repeat", child="z", parent="a", role="parent", branch="east"),
                    dict(id="c", child="z", parent="c", role=role, branch="east")]
            for order in (rows, rows[::-1]):
                report = ev.audit(dict(people=people, claims=order))
                self.assertEqual({k: v["rivals"] for k, v in report["claims"].items()},
                                 {"a": ["c"], "b": [], "repeat": [], "c": ["a"]})
                self.assertCountEqual(report["issues"], [["competing evidence or candidates", k] for k in "ac"])

    def test_rivalry_respects_roles_and_shared_placements(self):
        people = [dict(id=k, name=k) for k in "abcdz"]
        rows = [dict(id=k, parent=k, child="z", role=role, branch=branch)
                for k, role, branch in zip("abcd", ("mother", "father") * 2, ("x", "x", "y", "y"))]
        for candidate in (rows, rows[::-1]):
            report = ev.audit(dict(people=people, claims=candidate))
            self.assertEqual({k: v["rivals"] for k, v in report["claims"].items()},
                             {"a": ["c"], "b": ["d"], "c": ["a"], "d": ["b"]})
        for labels in [("shared", "shared", "x"), ("x", "shared", "x"), ("x",) * 3]:
            mixed = [dict(row, role="parent", branch=b) for row, b in zip(rows, labels)]
            report = ev.audit(dict(people=people, claims=mixed))
            for key in "abc":
                self.assertEqual(set(report["claims"][key]["rivals"]), set("abc") - {key})

    def test_generic_roles_inherit_the_unfilled_position(self):
        people = [dict(id=k, name=k) for k in "abcdz"]
        for roles in (("mother", "father"), ("father", "mother")):
            for explicit in (0, 1):
                for named in (0, 1):
                    rows = [dict(id=k, parent=k, child="z", role=roles[i % 2] if
                                 i // 2 == explicit or i % 2 == named else "parent",
                                 branch=("one", "two")[i // 2]) for i, k in enumerate("abcd")]
                    for order in (rows, rows[::-1]):
                        report = ev.audit(dict(people=people, claims=order))
                        self.assertEqual({k: v["rivals"] for k, v in report["claims"].items()},
                                         {"a": ["c"], "b": ["d"], "c": ["a"], "d": ["b"]})

    def test_adoption_cycle_does_not_hide_independent_dates(self):
        people = [dict(id=k, name=k) for k in "abc"]
        people[0]["death"] = "1900"
        links = [dict(id=k, parent=k, child=v, role="adoptive") for k, v in ("ab", "ba")]
        links.append(dict(id="z", parent="a", child="c", role="mother"))
        age = dict(person="c", on="1910-01-01", age=8, citation="Public example")
        for value in (8, 13):
            age["age"] = value
            issues = ev.audit(dict(people=people, claims=links, ages=[age]))["issues"]
            self.assertIn(["ancestry cycle", "shared"], issues)
            self.assertEqual(["check reported ages against ancestry", "shared", "c"] in issues, value == 8)

    def test_biological_cycle_does_not_hide_independent_dates(self):
        people = [dict(id=k, name=k) for k in "abc"]
        people[0]["death"] = "1900"
        links = [dict(id=k, parent=k, child=v, role="parent") for k, v in ("ab", "ba")]
        links.append(dict(id="z", parent="a", child="c", role="mother"))
        age = dict(person="c", on="1910-01-01", age=8, citation="Public example")
        for value in (8, 13):
            age["age"] = value
            issues = ev.audit(dict(people=people, claims=links, ages=[age]))["issues"]
            self.assertIn(["ancestry cycle", "shared"], issues)
            self.assertEqual(["check reported ages against ancestry", "shared", "c"] in issues, value == 8)

    def test_role_conflict_in_branch(self):
        a, b = self.data["claims"]
        for role in ("mother", "father"):
            for branch, conflict in [("west", False), ("east", True), ("shared", True)]:
                a.update(role=role)
                b.update(role=role, branch=branch)
                report = ev.audit(self.data)
                with self.subTest(role=role, branch=branch):
                    self.assertIn("B", report["claims"]["A"]["rivals"])
                    self.assertEqual(["multiple candidates for role", "east", "c", role] in report["issues"], conflict)

    def test_conditional_age(self):
        people = [dict(id=k, name=k) for k in "pc"]
        p, c = people
        link = dict(id="A", child="c", parent="p", role="mother")
        for person, other, field in [(p, c, "birth"), (c, p, "death")]:
            for row in people:
                row.pop("birth", None)
            other[field] = "1900"
            age = dict(person=person["id"], on="1910-01-01", age=8, citation="Schedule 4")
            data = dict(people=people, claims=[link], ages=[age])
            with self.subTest(subject=person["id"]):
                self.assertEqual(ev.audit(data)["issues"], [["check reported ages against ancestry", "shared", "c"]])
                person["birth"] = "1901-09"
                report = ev.audit(data)
                self.assertIn(["ancestry dates incompatible", "shared", "c"], report["issues"])
                self.assertNotIn(["check reported ages against ancestry", "shared", "c"], report["issues"])

    def test_inherited_opposition_budget(self):
        people = [dict(id=k, name=k) for k in "pc"]
        link = dict(id="A", child="c", parent="p", role="parent")
        claims = [link] + [dict(link, id=str(i), role="mother", branch=str(i)) for i in range(100)]
        entry = self.data["observations"][0]
        obs = [dict(entry, id=str(i), origin=str(i), stance="oppose") for i in range(1000)]
        data = dict(people=people, observations=obs, claims=claims)
        self.assertEqual(len(ev.audit(dict(data, claims=claims[:-1]))["claims"]["98"]["origins"]["oppose"]), 1000)
        self.assertRaises(ValueError, ev.audit, data)
        self.assertEqual(ev.audit(data, summary=True)["issues"], 101)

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
