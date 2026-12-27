"""Read a private evidence ledger. Report conflicts, dependencies and leads. Never assert a family link."""
from calendar import monthrange
from collections import defaultdict
from datetime import date, timedelta
from graphlib import TopologicalSorter
import json
from pathlib import Path
import re
import sys
import unicodedata


def require(ok):
    if not ok:
        raise ValueError("invalid evidence ledger")


def text(x):
    require(isinstance(x, str) and len(x) <= 4096 and x.strip() and x == x.strip() and not any(ord(c) < 32 for c in x))
    # Exclude spacing fillers even when Unicode classifies them as letters.
    visible = unicodedata.normalize("NFKC", x)
    require(any(unicodedata.category(c)[0] in "LNPS" and c not in "\u115f\u1160\u2800\u3164\uffa0"
                for c in visible))
    x.encode("utf-8")
    return x


def identifier(x):
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}", text(x)))
    return x


def fields(row, required, optional=""):
    keys = set(required.split())
    require(isinstance(row, dict) and keys <= row.keys() <= keys | set(optional.split()))


def interval(value):
    """Inclusive proleptic Gregorian bounds. Transcribe calendar and qualifiers separately."""
    if isinstance(value, list):
        require(len(value) == 2 and all(isinstance(x, str) for x in value))
        lo, hi = interval(value[0])[0], interval(value[1])[1]
        require(lo <= hi)
        return lo, hi
    require(re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?", text(value)))
    y, *more = map(int, value.split("-"))
    if not more:
        return date(y, 1, 1), date(y, 12, 31)
    if len(more) == 1:
        return date(y, more[0], 1), date(y, more[0], monthrange(y, more[0])[1])
    day = date(y, *more)
    return day, day


def age_window(on, age):
    """Birth interval if age is exact completed years on the stated date."""
    def earlier(day, years):
        y = day.year - years
        return date(y, day.month, min(day.day, monthrange(y, day.month)[1]))
    require(type(age) is int and age >= 0)
    first, last = interval(on)
    return earlier(first, age + 1) + timedelta(days=1), earlier(last, age)


def indexed(rows, required, optional=""):
    out = {}
    for row in rows:
        fields(row, required, optional)
        key = identifier(row["id"])
        require(key not in out)
        out[key] = row
    return out


def origins(observations, claims):
    graph = {}
    for key, o in observations.items():
        require(text(o["claim"]) in claims and o["stance"] in ("support", "oppose", "context"))
        text(o["citation"])
        text(o["reading"])
        require(("origin" in o) != ("copies" in o))
        links = o.get("copies", [])
        require(isinstance(links, list) and ("origin" in o or links))
        require(all(text(k) in observations for k in links) and len(set(links)) == len(links))
        graph[key] = links
    resolved, suspect, budget = {}, set(), 100_000
    for key in TopologicalSorter(graph).static_order():
        o = observations[key]
        roots = {identifier(o["origin"])} if not graph[key] else set()
        for other in graph[key]:
            # The same source can contain unrelated statements. Follow each cited
            # observation, including relabeling earlier in the chain.
            prior = observations[other]
            if other in suspect or (o["claim"], o["stance"]) != (prior["claim"], prior["stance"]):
                suspect.add(key)
            roots.update(resolved[other])
            require(len(roots) <= budget)
        budget -= len(roots)
        require(budget >= 0)
        resolved[key] = roots
    return resolved, suspect


def check_family(branch, rows, bounds, estimates, issues):
    graph, biological, roles = defaultdict(set), defaultdict(set), defaultdict(set)
    latest, specific = {}, defaultdict(set)
    for c in rows:
        child, parent, role = c["child"], c["parent"], c["role"]
        pair = roles[child, parent]
        require(role not in pair)  # Attach every statement to one claim per effective relationship.
        pair.add(role)
        if {"mother", "father"} <= pair:
            issues.append(["incompatible parental roles", branch, child, parent])
        if role != "guardian":
            graph[child].add(parent)
        if role in ("mother", "father", "parent"):
            biological[child].add(parent)
        if role in ("mother", "father"):
            specific[child, role].add(parent)
    for (child, role), group in specific.items():
        if len(group) > 1:
            issues.append(["multiple candidates for role", branch, child, role])
    for child, group in biological.items():
        if len(group) > 2:
            issues.append(["more than two proposed biological parents", branch, child])
        if len(group) == 2:
            # Fill only a uniquely determined position, within this branch.
            for named, vacant in (("mother", "father"), ("father", "mother")):
                occupied = specific.get((child, named), set())
                if len(occupied) == 1 and not specific.get((child, vacant)):
                    specific[child, vacant] = group - occupied
        for parent in specific.get((child, "mother"), ()):
            if "death" in bounds[parent]:
                latest[child] = min(latest.get(child, date.max), bounds[parent]["death"][1])
    try:
        TopologicalSorter(graph).prepare()
    except ValueError:
        issues.append(["ancestry cycle", branch])
    # A cycle through adoption does not remove biological date constraints.
    sorter = TopologicalSorter(biological)
    try:
        sorter.prepare()
    except ValueError:
        pass  # Already reported above. Keep every orderable component.
    order = []
    while sorter.is_active():
        ready = sorter.get_ready()
        order.extend(ready)
        sorter.done(*ready)
    # Earliest feasible placement minimizes every descendant's lower bound.
    # If even that exceeds an upper bound, no placement works in this branch.
    blocked = sorted(set(biological) - set(order))

    def conflicts(use_ages):
        earliest = {}

        def lower(p):
            span = bounds[p].get("birth", (date.min, date.max))
            return (estimates.get(p, span) if use_ages else span)[0].toordinal()

        for person in order + blocked:
            birth = bounds[person].get("birth", (date.min, date.max))
            lo, hi = estimates.get(person, birth) if use_ages else birth
            cap = min(hi, latest.get(person, date.max), bounds[person].get("death", (None, date.max))[1])
            # Check direct edges even if a cycle prevents a joint placement.
            # No date inferred through a cycle may constrain another person.
            previous = max((earliest[k] if k in earliest else lower(k)
                            for k in biological[person]), default=0)
            first = max(lo.toordinal(), previous + 1)
            if person not in blocked:
                earliest[person] = first
            if first > cap.toordinal():
                yield person

    recorded = list(conflicts(False))
    issues.extend(["ancestry dates incompatible", branch, p] for p in recorded)
    if estimates:
        issues.extend(["check reported ages against ancestry", branch, p]
                      for p in conflicts(True) if p not in recorded)
    return biological, specific


def rival(a, b, families):
    """Compare placements within a proposal and alternatives across proposals."""
    child = a["child"]
    x, y = a.get("branch", "shared"), b.get("branch", "shared")

    def placement(c, branch):
        if c["role"] != "parent":
            return c["role"]
        _, assignments = families[branch]
        for role in ("mother", "father"):
            if c["parent"] in assignments.get((child, role), ()):
                return role
        return "parent"

    # A person can recur in both proposals in different positions. Compare
    # explicit roles before excluding a repeated generic parent as an anchor.
    if "parent" not in (a["role"], b["role"]):
        return a["role"] == b["role"]
    left, right = families[x][0][child], families[y][0][child]
    if x != y and "shared" not in (x, y) and (a["parent"] in right or b["parent"] in left):
        return False  # Repeating a common parent in both branches cannot make it a rival.
    first = placement(a, y if x == "shared" else x)
    second = placement(b, x if y == "shared" else y)
    if "parent" not in (first, second):
        return first == second
    if x == y == "shared":
        return any(len(row.get(child, ())) > 2 for row, _ in families.values())
    if x == y or "shared" in (x, y):
        return max(len(left), len(right)) > 2
    return len(left | right) > 2


def audit(data, *, summary=False):
    fields(data, "people", "claims observations ages searches")
    require(all(isinstance(a, list) for a in data.values()) and data["people"])
    people = indexed(data["people"], "id name", "birth death")
    claims = indexed(data.get("claims", []), "id child parent role", "branch")
    require(len(claims) <= 512)
    obs = indexed(data.get("observations", []), "id claim stance citation reading", "origin copies")
    roots, suspect = origins(obs, claims)
    issues, ages, searches, branches = [], [], [], {}
    names, bounds, by_child = defaultdict(list), {}, defaultdict(list)
    for key, person in people.items():
        names[text(person["name"]).casefold()].append(key)
        bounds[key] = {f: interval(person[f]) for f in ("birth", "death") if f in person}
        if "birth" in bounds[key] and "death" in bounds[key]:
            if bounds[key]["birth"][0] > bounds[key]["death"][1]:
                issues.append(["death before birth", key])
    windows, estimates = defaultdict(list), {}
    for row in data.get("ages", []):
        fields(row, "person on age citation")
        key = text(row["person"])
        require(key in people)
        text(row["citation"])
        span = age_window(row["on"], row["age"])
        ages.append(dict(person=key, birth=[x.isoformat() for x in span]))
        # Keep the recorded bounds visible. For consistency only, test
        # whether that age was possible while this candidate was alive.
        if "death" in bounds[key]:
            lo, hi = interval(row["on"])
            hi = min(hi, bounds[key]["death"][1])
            if lo > hi:
                issues.append(["age observation after death", key])
                continue
            span = age_window([lo.isoformat(), hi.isoformat()], row["age"])
        windows[key].append(span)
    for key, spans in windows.items():
        if "birth" in bounds[key]:
            spans.append(bounds[key]["birth"])
        lo, hi = max(x[0] for x in spans), min(x[1] for x in spans)
        if lo > hi:
            issues.append(["birth and age disagree", key])
        else:
            estimates[key] = lo, hi

    for key, c in claims.items():
        parent, child = text(c["parent"]), text(c["child"])
        require(parent in people and child in people and parent != child)
        require(c["role"] in ("mother", "father", "parent", "adoptive", "guardian"))
        by_child[child].append(key)
        branches.setdefault(identifier(c.get("branch", "shared")), []).append(key)
        if c["role"] in ("mother", "father", "parent"):
            if "birth" in bounds[parent] and "birth" in bounds[child]:
                if bounds[parent]["birth"][0] >= bounds[child]["birth"][1]:
                    issues.append(["parent chronology", key])
            if c["role"] == "mother" and "death" in bounds[parent] and "birth" in bounds[child]:
                if bounds[parent]["death"][1] < bounds[child]["birth"][0]:
                    issues.append(["maternal death before birth", key])
    families = {}
    for branch in sorted(set(branches) | {"shared"}):
        keys = branches.get("shared", []) + ([] if branch == "shared" else branches[branch])
        families[branch] = check_family(branch, (claims[k] for k in keys), bounds, estimates, issues)

    coverage = defaultdict(list)
    for row in data.get("searches", []):
        fields(row, "claim series place target span pages expected survives examined control",
               "target_place target_event event")
        key = text(row["claim"])
        require(key in claims)
        for k in ("series", "place", "pages"):
            text(row[k])
        a, b = interval(row["target"])
        lo, hi = interval(row["span"])
        flags = ("expected", "survives", "examined", "control")
        require(all(type(row[k]) is bool for k in flags))
        gaps = [k for k in flags if not row[k]]
        if any(k in row for k in ("target_place", "target_event", "event")):
            place, event = text(row["target_place"]), text(row["target_event"])
            if row["place"] != place:
                gaps.append("jurisdiction")
            if text(row["event"]) != event:
                gaps.append("event")
            group = (key, row["series"], place, event, a, b)
            coverage[group].append((lo, hi, not gaps, len(searches)))
        if not lo <= a <= b <= hi:
            gaps.append("range")
        searches.append(dict(claim=key, gaps=gaps, eligible_for_review=not gaps))

    ranges = []
    for (key, series, place, event, a, b), parts in coverage.items():
        cursor = a.toordinal()
        used = []
        for lo, hi, valid, index in sorted(parts):
            if valid and lo.toordinal() <= cursor <= min(b, hi).toordinal():
                cursor = hi.toordinal() + 1
                used.append(index)
        ranges.append(dict(claim=key, series=series, event=event, place=place,
                           target=[a.isoformat(), b.isoformat()], used=used,
                           first_gap=date.fromordinal(cursor).isoformat() if cursor <= b.toordinal() else None))

    reports = {}
    direct = defaultdict(lambda: defaultdict(set))
    records, challenges = defaultdict(list), defaultdict(set)
    for k, o in obs.items():
        records[o["claim"]].append(k)
        if "origin" in o:
            direct[o["claim"]][o["stance"]].add(o["origin"])
        if o["stance"] == "oppose":
            challenges[o["claim"]].update(roots[k])
    issues.extend(["check attribution of derived statement", k] for k in obs if k in suspect)

    biological = {"mother", "father", "parent"}
    remaining = 100_000
    for key, c in claims.items():
        rivals, local, inherited = [], {}, set()
        branch = c.get("branch", "shared")
        for k in by_child[c["child"]] if c["role"] in biological else ():
            other = claims[k]
            if other["role"] not in biological or k == key:
                continue
            if c["parent"] != other["parent"]:
                if rival(c, other, families):
                    rivals.append(k)
            elif {c["role"], other["role"]} == {"mother", "father"}:
                rivals.append(k)
            elif other["role"] == "parent" and challenges[k]:
                origin = other.get("branch", "shared")
                if origin in ("shared", branch):
                    # Exact duplicate relationships in this scope were rejected.
                    inherited = challenges[k]
                elif branch == "shared":
                    local[origin] = k
                    issues.append(["branch-specific opposition", origin, key, k])
        # Different roles for one person can be rival hypotheses without
        # making either separate branch internally inconsistent.
        competing = any(claims[k]["parent"] != c["parent"] for k in rivals)
        if challenges[key] or inherited or (competing and c["role"] in ("mother", "father")):
            issues.append(["competing evidence or candidates", key])
        if summary:
            continue
        # An origin may challenge many specific roles through one shared claim.
        # Check the remaining allowance before constructing any inherited list.
        own = challenges[key]
        require(max(len(own), len(inherited)) <= remaining)
        remaining -= len(own) + sum(root not in own for root in inherited)
        require(remaining >= 0)
        sources = {s: sorted(direct[key][s]) for s in ("support", "context")}
        sources["oppose"] = sorted(own | inherited)
        action = ("compare a record distinguishing the candidates" if rivals else
                  "reconcile opposing statements" if sources["oppose"] else
                  "check opposition in its own branch" if local else
                  "seek another origin" if len(sources["support"]) < 2 else
                  "review citations, independence and unresolved alternatives")
        reports[key] = dict(origins=sources, direct_opposition=sorted(direct[key]["oppose"]),
                            branch_opposition=local, observations=records[key], rivals=rivals,
                            next=action, status="unresolved")
    result = dict(claims=claims if summary else reports, issues=issues, ages=ages, searches=searches, coverage=ranges,
                  namesakes=[ids for ids in names.values() if len(ids) > 1], provenance=roots)
    if summary:
        return {key: len(values) for key, values in result.items()}
    result["provenance"] = {k: sorted(v) for k, v in roots.items()}
    return result


def unique(pairs):
    require(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def main(args):
    brief = args[:1] == ["--summary"]
    try:
        if brief:
            args = args[1:]
        require(len(args) == 1 and not args[0].startswith("-"))
        path = Path(args[0])
        require(path.is_file() and path.stat().st_size <= 2_000_000)
        with path.open("rb") as file:
            raw = file.read(2_000_001)
        require(len(raw) <= 2_000_000)
        result = audit(json.loads(raw.decode(), object_pairs_hook=unique), summary=brief)
        print(json.dumps(result, sort_keys=True))
    except (ValueError, KeyError, OSError, TypeError, OverflowError, RecursionError):
        print("Cannot audit. Check the ledger schema, dates, identifiers and source references.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
