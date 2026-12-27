"""Find candidate U.S. census Soundex rolls from a saved NARA catalog. Never infer identity."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unicodedata

MAX_CATALOG_BYTES = 2_000_000
DIGITS = {c: str(i) for i, group in enumerate(("BFPV", "CGJKQSXZ", "DT", "L", "MN", "R"), 1) for c in group}
CODE = r"[A-Z]-(?:000|[1-6]00|[1-6]{2}0|[1-6]{3})"


def soundex(name):
    letters = "".join(c for c in unicodedata.normalize("NFD", name)
                      if not unicodedata.combining(c) and c not in " '-.’").upper()
    if not re.fullmatch("[A-Z]+", letters):
        raise ValueError("Supply a documented Latin spelling or a transcription. Keep the original separately.")
    digits = ""
    previous = DIGITS.get(letters[0])
    for c in letters[1:]:
        if c in "HW":
            continue
        value = DIGITS.get(c)
        if value and value != previous:
            digits += value
        previous = value
    return letters[0] + "-" + (digits + "000")[:3]


class Catalog(HTMLParser):
    """Only accept the published pattern of a series heading followed by its own roll block."""
    def __init__(self, series):
        super().__init__()
        self.series, self.state = series, "idle"
        self.heading, self.rows = [], []
        self.found = False

    def handle_starttag(self, tag, attrs):
        if self.state == "heading" and tag in ("a", "span", "strong", "em"):
            return
        if self.state in ("heading", "block"):
            raise ValueError("Unsupported markup inside a catalog heading or list.")
        if self.state == "waiting":
            if tag != "pre":
                raise ValueError("Missing roll block after the selected heading.")
            self.state = "block"
        elif tag == "h2":
            self.state, self.heading = "heading", []
        elif tag == "pre" and self.state == "complete":
            raise ValueError("Multiple blocks for the selected publication.")

    def handle_data(self, data):
        if self.state == "heading":
            self.heading.append(data)
        elif self.state == "block":
            self.rows.append(data)
        elif self.state == "waiting" and data.strip():
            raise ValueError("Unexpected data before the roll list.")

    def handle_endtag(self, tag):
        if self.state == "waiting":
            raise ValueError("Publication ended before its roll block.")
        if self.state == "heading" and tag in ("a", "span", "strong", "em"):
            return
        if self.state == "heading":
            codes = re.findall(r"\b[A-Z]+[0-9]+\b", "".join(self.heading))
            if tag != "h2" or (self.series in codes and (self.found or codes != [self.series])):
                raise ValueError("Ambiguous catalog heading.")
            self.state = "idle"
            if self.series in codes:
                self.state, self.found = "waiting", True
        elif self.state == "block":
            if tag != "pre":
                raise ValueError("Unexpected end of roll list.")
            self.state = "complete"


def section(source, series):
    if not re.fullmatch(r"[A-Z]+[0-9]+", series):
        raise ValueError("Expected a publication identifier such as M1584.")
    parser = Catalog(series)
    try:
        parser.feed(source)
        parser.close()
    except (AssertionError, NotImplementedError):
        # Some HTMLParser versions include the private declaration in errors.
        raise ValueError("Invalid catalog markup.") from None
    if not parser.found or parser.state not in ("idle", "complete"):
        raise ValueError("Missing or incomplete publication. Check the archive and the saved page.")
    return [row.strip() for row in "".join(parser.rows).splitlines() if row.strip()]


def endpoint(parts):
    if not parts or not re.fullmatch(CODE, parts[0]):
        return False
    # These catalogs use given names, initials and parenthesized titles.
    # A detached question mark or damaged label leaves the whole range in doubt.
    group = False
    for word in parts[1:]:
        if word.startswith("(") and not group:
            group, word = True, word[1:]
        if word.endswith(")") and group:
            group, word = False, word[:-1]
        if not re.fullmatch(r"(?:[^\W\d_]+\.)*[^\W\d_]+\.?", word):
            return False
    return not group


def shortlist(rows, surnames):
    codes = sorted(set(map(soundex, surnames)))
    if not codes or not rows:
        raise ValueError("Need at least one spelling and a nonempty roll list.")
    candidates, issues, absent = [], [], []
    previous, last_number, last_end = (0, ""), None, None
    for line in rows:
        m = re.fullmatch(r"([0-9]+)([A-Za-z]?)\.\s+(.+)", line)
        if not m or (int(m[1]), m[2].lower()) <= previous:
            raise ValueError("Unparsed, repeated or out-of-order roll. Inspect the source manually.")
        index, suffix, label = int(m[1]), m[2].lower(), m[3]
        number = m[1] + m[2] if suffix else index
        if index > previous[0] + 1:
            issues.append([previous[0] + 1, index - 1, "unlisted numbers"])
        earlier = previous[1] if index == previous[0] else ""
        expected = chr(ord(earlier) + 1) if earlier else "a"
        if suffix and suffix != expected:
            issues.append([number, "check preceding lettered roll"])
        previous = index, suffix
        if label == "No roll exists for this number.":
            absent.append(number)
            continue
        endpoints = [part.split() for part in label.split("--")]
        if (len(endpoints) != 2 or not all(map(endpoint, endpoints))
                or endpoints[0][0] > endpoints[1][0]):
            issues.append([number, label, "check irregular endpoint on image"])
            last_end = None
            continue
        lo, hi = (part[0] for part in endpoints)
        if re.search(r"\bmixed\s+codes\b", label, re.IGNORECASE):
            issues.append([number, "inspect mixed codes beyond the endpoints"])
        if last_end is not None and lo < last_end:
            issues.append([last_number, number, "ranges overlap or reverse"])
        last_number, last_end = number, hi
        if any(lo <= code <= hi for code in codes):
            candidates.append([number, label])
    return dict(codes=codes, candidate_rolls=candidates, inspect_manually=issues,
                catalog_says_no_roll=absent, rows_examined=len(rows),
                status="Leads only. Check flagged ranges, given names, adjacent cards and original schedules.")


class LocalArgs(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Check the saved catalog, unique roll order, publication and Latin transcription.\n")


if __name__ == "__main__":
    parser = LocalArgs(description=__doc__, allow_abbrev=False)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("series")
    parser.add_argument("spellings", nargs="+")
    args = parser.parse_args()
    try:
        if not args.catalog.is_file():
            parser.error(None)
        with args.catalog.open("rb") as saved:
            data = saved.read(MAX_CATALOG_BYTES + 1)
        if len(data) > MAX_CATALOG_BYTES:
            parser.error(None)
        rows = section(data.decode("utf-8"), args.series)
        print(json.dumps(dict(series=args.series, **shortlist(rows, args.spellings)), indent=2))
    except (OSError, ValueError):
        parser.error(None)
