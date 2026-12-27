#!/usr/bin/env python3
"""Run the Albertus skill and verifier checks offline."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import json
from hill import climb
from verify_chem_step import verify_reaction


def test_skill_files():
    expected = [
        "albertus",
        "albertus-chem",
        "albertus-genealogy",
        "albertus-bio",
        "albertus-hillclimb",
        "albertus-discovery",
        "albertus-tutor-pack",
    ]
    for name in expected:
        p = ROOT / "skills" / name / "SKILL.md"
        assert p.is_file(), f"Missing {p}"
        txt = p.read_text()
        assert f"name: {name}\n" in txt, f"Frontmatter name mismatch in {p}"
        assert "description:" in txt, f"Missing description in {p}"
        assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {p}"


def test_chem_verifier():
    # Valid SN2 substitution
    r1 = verify_reaction("C2H5Br + OH- -> C2H5OH + Br-")
    assert r1["ok"], r1

    # Valid E2 elimination with tert-butoxide
    r2 = verify_reaction("(CH3)3CBr + CH3O- -> C4H8 + CH3OH + Br-")
    assert r2["ok"], r2

    # Unbalanced atom count must fail
    r3 = verify_reaction("C2H5Br + OH- -> CH3OH + Br-")
    assert not r3["ok"] and not r3["atom_balanced"], r3

    # Unbalanced charge must fail
    r4 = verify_reaction("C2H5Br + OH- -> C2H5OH + Br")
    assert not r4["ok"] and not r4["charge_balanced"], r4


def test_hill_climber():
    table = json.loads((ROOT / "examples" / "hill_example_table.json").read_text())
    res = climb(table)
    assert res["scores"]["E"]["feasible"] and res["scores"]["E"]["margin"] == 1.0
    assert not res["scores"]["C"]["feasible"]
    assert "E" in res["pareto_ids"]
    assert any(path[-1] == "E" for path in res["climbs"])


def test_transfer():
    from transfer import score

    manifest = {"train": ["practice"], "eval": ["pair"], "seeds": ["s1", "s2"]}

    def outcome(ok):
        return dict(first=ok, final=ok, policy=8, executed=12)

    # Complementary successes across references do not make any one reference reliable.
    rows = [dict(family="pair", side=side, setting=setting, base=outcome(side == "a"),
                 parent=outcome(setting == "greedy"), uniform=outcome(side == "b"),
                 candidate=outcome(True))
            for setting in ["greedy", "s1", "s2"] for side in ["a", "b"]]
    report = score(manifest, rows[::-1])
    assert report["new_reliable"] == 1 and report["regressed_rows"] == 0
    assert report["roles"]["candidate"]["greedy_first"] == 2
    assert report["roles"]["candidate"]["sampled_final"] == 4

    def change(index, role, **fields):
        edited = rows.copy()
        edited[index] = dict(rows[index], **{role: dict(rows[index][role], **fields)})
        return edited

    flat = [dict(r, uniform=outcome(True)) for r in rows]
    assert score(manifest, flat)["new_reliable"] == 0
    assert score(manifest, change(5, "candidate", first=False, final=False))["new_reliable"] == 0
    assert score(manifest, change(1, "candidate", first=False))["regressed_rows"] == 1
    recovery = change(2, "parent", first=False, final=True)
    recovery[2]["base"] = outcome(False)
    recovery[2]["candidate"] = outcome(False)
    mixed = rows + [dict(r, family="other") for r in recovery]
    report = score(dict(manifest, eval=["pair", "other"]), mixed)
    assert report["new_reliable"] == 1 and report["regressed_rows"] == 1
    for field in ("executed", "policy"):
        charged = change(3, "candidate", **{field: rows[3]["candidate"][field] + 1})
        charged[4] = dict(rows[4], candidate=dict(first=True, final=True, policy=4, executed=6))
        assert score(manifest, charged)["regressed_rows"] == 1

    for plan, data in [
        (dict(manifest, seeds=[]), rows[:2]), (dict(manifest, train=["pair"]), rows),
        (dict(manifest, seeds=["greedy", "s1"]), rows), (dict(manifest, seeds=["s1", "s1"]), rows),
        (manifest, rows[:-1]), (manifest, rows[:-1] + rows[:1]),
        (manifest, [dict(rows[0], family="unknown")] + rows[1:]),
        (manifest, [dict(rows[0], setting="s3")] + rows[1:]),
        (manifest, [dict(rows[0], side="c")] + rows[1:]),
        (manifest, [{k: v for k, v in rows[0].items() if k != "uniform"}] + rows[1:]),
        (manifest, change(0, "candidate", first=1)), (manifest, change(2, "base", final=False)),
        (manifest, change(0, "parent", executed=7)), (manifest, change(0, "uniform", policy=True)),
        (manifest, change(0, "base", policy=0)), (manifest, change(0, "candidate", executed=12.0)),
    ]:
        try:
            score(plan, data)
        except ValueError:
            continue
        raise AssertionError("Accepted an invalid transfer comparison")

    with tempfile.TemporaryDirectory() as tmp:
        plan, data = Path(tmp) / "plan.json", Path(tmp) / "rows.json"
        plan.write_text(json.dumps(manifest))
        for code, raw in enumerate([json.dumps(rows), json.dumps(change(1, "candidate", first=False)),
                                    json.dumps(rows).replace('"first": true', '"first": false, "first": true', 1)]):
            data.write_text(raw)
            result = subprocess.run([sys.executable, ROOT / "scripts/transfer.py", plan, data], capture_output=True)
            assert result.returncode == code, result.stderr
        data.write_text(json.dumps(flat))
        result = subprocess.run([sys.executable, ROOT / "scripts/transfer.py", plan, data], capture_output=True)
        report = json.loads(result.stdout)
        assert (result.returncode, report["new_reliable"], report["regressed_rows"]) == (1, 0, 0)


if __name__ == "__main__":
    test_skill_files()
    subprocess.run([sys.executable, "-IB", ROOT / "skills/albertus-genealogy/scripts/test_evidence.py"], check=True)
    subprocess.run([sys.executable, "-IB", ROOT / "skills/albertus-genealogy/scripts/test_rolls.py"], check=True)
    test_chem_verifier()
    test_hill_climber()
    test_transfer()
    print("ALBERTUS_TESTS_PASS: all skill, chemistry, hill-climbing and transfer checks passed.")
