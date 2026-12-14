#!/usr/bin/env python3
"""Unit tests for the Albertus skill suite and chemical step verifier."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from verify_chem_step import verify_reaction


def test_skill_files():
    expected = [
        "albertus",
        "albertus-chem",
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


if __name__ == "__main__":
    test_skill_files()
    test_chem_verifier()
    print("ALBERTUS_TESTS_PASS: all skill and chemistry verifier checks passed.")
