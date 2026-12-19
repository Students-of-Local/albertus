#!/usr/bin/env python3
"""Check development transfer on independently verified, paired outcomes.

Manifest example: {"train":["practice"], "eval":["pair"], "seeds":["s1","s2"]}
Rows are a JSON array. For each evaluation family, cross sides a and b with
greedy and every sampled seed. Each row has family, side, setting and four
outcome objects named base, parent, uniform and candidate. Each outcome uses
{"first":false, "final":true, "policy":18, "executed":25}. Count prompt and
output tokens, including all speculative or unused retries in executed.
Use case-sensitive IDs containing only ASCII letters, digits, dots, _ or -.
Exit 0 for a development gain, 1 for no gain or regression, 2 for bad data.
"""
import argparse
import json
import re
from pathlib import Path

REFERENCES = ("base", "parent", "uniform")
ROLES = (*REFERENCES, "candidate")


def fields(record, expected):
    if not isinstance(record, dict) or record.keys() != expected:
        raise ValueError("unexpected or missing fields")


def ids(items):
    if (not isinstance(items, list) or not items
            or not all(isinstance(s, str) and re.fullmatch(r"[A-Za-z0-9_.-]+", s) for s in items)
            or len(set(items)) != len(items)):
        raise ValueError("expected distinct nonempty IDs")
    return set(items)


def score(manifest, rows):
    fields(manifest, {"train", "eval", "seeds"})
    train, families, seeds = (ids(manifest[key]) for key in ("train", "eval", "seeds"))
    if train & families or "greedy" in seeds:
        raise ValueError("overlapping families or reserved seed")
    settings = seeds | {"greedy"}
    if not isinstance(rows, list) or len(rows) != len(families) * 2 * len(settings):
        raise ValueError("incomplete comparison")

    totals = {role: dict(greedy_first=0, greedy_final=0, sampled_first=0, sampled_final=0,
                         policy=0, executed=0) for role in ROLES}
    reliable = {role: families.copy() for role in ROLES}
    seen = set()
    regressions = 0
    for row in rows:
        fields(row, {"family", "side", "setting", *ROLES})
        key = row["family"], row["side"], row["setting"]
        family, side, setting = key
        if (not all(isinstance(x, str) for x in key) or family not in families
                or side not in ("a", "b") or setting not in settings or key in seen):
            raise ValueError("unknown or repeated trial")
        seen.add(key)
        mode = "greedy" if setting == "greedy" else "sampled"
        for role in ROLES:
            outcome = row[role]
            fields(outcome, {"first", "final", "policy", "executed"})
            first, final = outcome["first"], outcome["final"]
            policy, executed = outcome["policy"], outcome["executed"]
            if (type(first) is not bool or type(final) is not bool or first > final
                    or type(policy) is not int or type(executed) is not int or not 0 < policy <= executed):
                raise ValueError("invalid outcome or token cost")
            totals[role][mode + "_first"] += first
            totals[role][mode + "_final"] += final
            totals[role]["policy"] += policy
            totals[role]["executed"] += executed
            if mode == "sampled" and not final:
                reliable[role].discard(family)

        candidate = row["candidate"]
        for role in REFERENCES:
            ref = row[role]
            if (candidate["first"] < ref["first"] or candidate["final"] < ref["final"]
                    or candidate["policy"] > ref["policy"] or candidate["executed"] > ref["executed"]):
                regressions += 1
                break

    for role in ROLES:
        totals[role]["reliable"] = len(reliable[role])
    new = reliable["candidate"].difference(*(reliable[role] for role in REFERENCES))
    return dict(roles=totals, new_reliable=len(new), regressed_rows=regressions, rows=len(rows))


def unique_object(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("duplicate JSON field")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("rows", type=Path)
    args = parser.parse_args()
    try:
        result = score(*(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
                         for path in (args.manifest, args.rows)))
        output = json.dumps(result, sort_keys=True)
    except (OSError, ValueError, RecursionError):
        parser.error("invalid transfer inputs, see --help for the schema")
    print(output)
    return 0 if result["new_reliable"] and not result["regressed_rows"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
