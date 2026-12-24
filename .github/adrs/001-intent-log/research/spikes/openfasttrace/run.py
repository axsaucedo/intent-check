"""Run OpenFastTrace on every case and compare with the expected findings below.

    python3 run.py path/to/openfasttrace-4.12.1.jar

Exit 0 when OFT differs from them only where KNOWN says so.
"""
import re
import subprocess
import sys
from pathlib import Path

ADD, LIST, A01, A02 = "intent~add~1", "intent~list~1", "test~a01~1", "test~a02~1"
OLD, NEW = "intent~add~1", "intent~add~2"
LINKED = {f"{A01} covers {ADD}"}

# Our reading of the 4.12.1 user guide. The table was written after OFT had been run on
# most of these cases, so it is not a blind prediction. Check it against the guide.
# "X misses test" is the guide's "-test", "X extra test" its "+test".
GUIDE = {
    "covered": LINKED,
    "uncovered": {f"{ADD} misses test"},
    "orphaned": LINKED | {f"{A02} orphaned intent~gone~1"},
    "one-good-one-gone": LINKED | {f"{A01} orphaned intent~gone~1"},
    "duplicate": {f"{ADD} duplicate {ADD}", f"{A01} ambiguous {ADD}"},
    "duplicate-test": LINKED | {f"{A01} duplicate {A01}"},
    "duplicate-other-revision": LINKED | {f"{NEW} misses test"},
    "outdated": {f"{NEW} misses test", f"{A01} outdated {NEW}"},
    "outdated-and-good": {f"{A01} outdated {NEW}", f"{A02} covers {NEW}"},
    "predated": {f"{ADD} misses test", f"{A01} predated {ADD}"},
    "one-test-two-intents": LINKED | {f"{A01} covers {LIST}"},
    "text-changed": LINKED,
    "test-without-link": LINKED,
    "intent-asks-nothing": set(),
    "unwanted": {f"{ADD} extra test", f"{A01} unwanted {ADD}"},
    "tag": LINKED | {f"{A01} covers {LIST}", "test~gone~0 orphaned intent~gone~1"},
}

# The guide does not settle these. What we expect is only our own wish.
OURS = {
    "missing-text": LINKED | {"some message about the missing text"},
    # The guide forbids a name that starts with a digit, but not what OFT does with one.
    "bad-name": LINKED | {"some message about 1list"},
    "bad-reference": LINKED | {"some message about 1gone"},
    "id-in-text": LINKED | {f"{A01} covers {LIST}"},
    "heading-in-text": LINKED,
}

# Seen when running OFT 4.12.1: (missing from OFT, only in OFT).
KNOWN = {
    "duplicate": (set(), {f"{ADD} misses test"}),
    "outdated": (set(), {f"{A01} orphaned {OLD}"}),
    "outdated-and-good": (set(), {f"{A01} orphaned {OLD}"}),
    "predated": (set(), {f"{A01} orphaned {NEW}"}),
    "missing-text": ({"some message about the missing text"}, set()),
    "bad-name": ({"some message about 1list"}, set()),
    "bad-reference": ({"some message about 1gone"}, set()),
    "id-in-text": (LINKED, {f"{ADD} extra test", f"{A01} unwanted {ADD}", "intent~old~1 misses test"}),
    "heading-in-text": (LINKED, {f"{ADD} extra test", f"{A01} unwanted {ADD}"}),
}

ITEM = re.compile(r"^(?:not )?ok(?: \(transitive\))? \[.*?\] (\S+) \((.*?)\)")
LINK = re.compile(r"^  \[(\w+) *\] → (\S+)$")


def trace(jar, folder):
    # "overview" leaves out descriptions, so intent text cannot look like a finding.
    done = subprocess.run(
        ["java", "-jar", jar, "trace", "-c", "black_and_white", "-v", "overview", str(folder)],
        capture_output=True, encoding="utf-8")
    findings, item = set(), None
    for line in done.stdout.splitlines():
        if found := ITEM.match(line):
            # A tag without a name gets a generated number, which is noise here.
            item = re.sub(r"-\d+(~0)$", r"\1", found[1])
            for kind in found[2].split(", "):
                if kind.startswith(("+", "-")):
                    findings.add(f"{item} {'extra' if kind[0] == '+' else 'misses'} {kind[1:]}")
        elif found := LINK.match(line):
            findings.add(f"{item} {found[1]} {found[2]}")
    return done.returncode, findings, done.stderr.strip()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cases = Path(__file__).parent / "cases"
    expected = GUIDE | OURS
    surprises = {p.name for p in cases.iterdir()} ^ expected.keys()
    for name, want in expected.items():
        code, found, err = trace(sys.argv[1], cases / name)
        missing, extra = want - found, found - want
        if (missing, extra) != KNOWN.get(name, (set(), set())) or err:
            surprises.add(name)
        source = "guide" if name in GUIDE else "our own wish"
        print(f"{name}: exit {code}, {'same as' if want == found else 'DIFFERS from'} {source}")
        for sign, lines in (("=", want & found), ("- not said by OFT:", missing), ("+ only OFT:", extra)):
            for line in sorted(lines):
                print(f"    {sign} {line}")
        if err:
            print(f"    stderr: {err}")
    print(f"{len(expected)} cases, {len(KNOWN)} known differences, surprises: {sorted(surprises) or 'none'}")
    return bool(surprises)


if __name__ == "__main__":
    sys.exit(main())
