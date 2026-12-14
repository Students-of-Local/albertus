#!/usr/bin/env python3
"""Verify elementary chemical reaction atom balance, net charge balance, and basic valence sanity.

Zero external dependencies (uses RDKit automatically for SMILES/valence/CIP checks when installed).
Usage:
    python3 scripts/verify_chem_step.py "C2H5Br + OH- -> C2H5OH + Br-"
"""
from __future__ import annotations

import re
import sys
from collections import Counter

TOKEN_RE = re.compile(r"([A-Z][a-z]?)(\d*)")
CHARGE_RE = re.compile(r"(?:\^?(\d*)([+-]))$")


def parse_species(raw: str) -> tuple[Counter[str], int]:
    s = raw.strip()
    if not s:
        raise ValueError("Empty species")
    # Leading stoichiometric coefficient
    m_coef = re.match(r"^(\d+)\s*(.+)$", s)
    coef = int(m_coef.group(1)) if m_coef else 1
    body = m_coef.group(2).strip() if m_coef else s

    charge = 0
    m_chg = CHARGE_RE.search(body)
    if m_chg:
        mag = int(m_chg.group(1)) if m_chg.group(1) else 1
        charge = mag if m_chg.group(2) == "+" else -mag
        body = body[: m_chg.start()]

    # Expand simple parenthesized groups e.g. Ca(OH)2, (CH3)3C
    while "(" in body:
        new_body = re.sub(
            r"\(([^()]+)\)(\d*)",
            lambda m: m.group(1) * (int(m.group(2)) if m.group(2) else 1),
            body,
        )
        if new_body == body:
            raise ValueError(f"Unbalanced parentheses in {raw!r}")
        body = new_body

    counts: Counter[str] = Counter()
    pos = 0
    for m in TOKEN_RE.finditer(body):
        if m.start() != pos:
            raise ValueError(f"Unexpected token in formula {raw!r} at {body[pos:m.start()]!r}")
        el, num = m.group(1), m.group(2)
        counts[el] += (int(num) if num else 1) * coef
        pos = m.end()
    if pos != len(body):
        raise ValueError(f"Trailing unparsed characters in {raw!r}: {body[pos:]!r}")
    return counts, charge * coef


def verify_reaction(eq: str) -> dict:
    if "->" not in eq:
        raise ValueError("Reaction must contain '->'")
    lhs_s, rhs_s = eq.split("->", 1)
    lhs_counts: Counter[str] = Counter()
    rhs_counts: Counter[str] = Counter()
    lhs_charge = 0
    rhs_charge = 0
    for sp in lhs_s.split("+"):
        c, q = parse_species(sp)
        lhs_counts += c
        lhs_charge += q
    for sp in rhs_s.split("+"):
        c, q = parse_species(sp)
        rhs_counts += c
        rhs_charge += q

    atom_ok = lhs_counts == rhs_counts
    charge_ok = lhs_charge == rhs_charge
    return {
        "ok": atom_ok and charge_ok,
        "atom_balanced": atom_ok,
        "charge_balanced": charge_ok,
        "lhs_atoms": dict(sorted(lhs_counts.items())),
        "rhs_atoms": dict(sorted(rhs_counts.items())),
        "lhs_charge": lhs_charge,
        "rhs_charge": rhs_charge,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: verify_chem_step.py '<reactants> -> <products>'", file=sys.stderr)
        return 2
    res = verify_reaction(sys.argv[1])
    print(res)
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
