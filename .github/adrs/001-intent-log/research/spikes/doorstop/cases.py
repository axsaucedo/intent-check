"""Build small Doorstop projects by hand, run the real program on them, compare with its documentation.

Usage: python3 cases.py PATH_TO_DOORSTOP SCRATCH_DIR
Every project is a throwaway git repository inside SCRATCH_DIR. Standard library only.
"""

import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

DOORSTOP = str(Path(sys.argv[1]).absolute())
SCRATCH = Path(sys.argv[2]).absolute()
FINDING = re.compile(r"^(INFO|WARNING|ERROR): (.*)$", re.M)
WHERE = {"INT": "intents", "TST": "tests"}
results = []


def document(root, folder, prefix, parent=None):
    (root / folder).mkdir(parents=True)
    line = f"  parent: {parent}\n" if parent else ""
    (root / folder / ".doorstop.yml").write_text(
        f"settings:\n  digits: 3\n{line}  prefix: {prefix}\n  sep: '-'\n"
    )


def item(root, uid, text, links=(), extra="", path=None):
    path = path or f"{WHERE[uid[:3]]}/{uid}.yml"
    listed = "".join(f"- {link}\n" for link in links)
    links = f"links:\n{listed}" if listed else "links: []\n"
    (root / path).parent.mkdir(exist_ok=True)
    (root / path).write_text(f"{links}text: |\n  {text}\n{extra}" if text else f"{links}text: ''\n{extra}")


def project(name):
    """One linked pair that has nothing wrong. Each case then breaks one thing."""
    root = SCRATCH / name
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    document(root, "intents", "INT")
    document(root, "tests", "TST", "INT")
    item(root, "INT-one", "First intent.")
    item(root, "TST-a", "Test a.", ["INT-one"])
    return root


def change(root, path, old, new):
    text = (root / path).read_text()
    assert old in text, (path, old)
    (root / path).write_text(text.replace(old, new))


def files(root):
    return {p.relative_to(root): p.read_text() for p in root.rglob("*.yml")}


# The documented scripting interface, run by Doorstop's own Python. The command line adds a search for cycles, this does not.
SCRIPT = """
import doorstop
names = {"DoorstopInfo": "INFO", "DoorstopWarning": "WARNING", "DoorstopError": "ERROR"}
for issue in doorstop.build().get_issues():
    if "duplicate level" not in str(issue):  # what -L does on the command line
        print(f"{names[type(issue).__name__]}: {issue}")
"""


def doorstop(root, *flags):
    before = files(root)
    # -L: level is print order, which our data does not have.
    command = [DOORSTOP, "-L", *flags]
    if flags == ("levels",):
        command = [DOORSTOP]
    if flags == ("script",):
        command = [str(Path(DOORSTOP).parent / "python"), "-c", SCRIPT]
    done = subprocess.run(command, cwd=root, capture_output=True, text=True)
    found = sorted(f"{level} {rest}" for level, rest in FINDING.findall(done.stdout + done.stderr))
    changed = sorted(str(p) for p, text in files(root).items() if before.get(p) != text)
    return done, found, changed


def case(name, root, documented, *flags):
    """documented is None where the documentation says nothing about the case."""
    done, found, changed = doorstop(root, *flags)
    verdict = "not documented" if documented is None else "as documented" if found == sorted(documented) else "DIFFERS"
    results.append((name, verdict))
    print(f"\n## {name}: {verdict}")
    print(f"exit {done.returncode}, files rewritten: {', '.join(changed) or 'none'}")
    for line in found:
        print(f"  {line}")
    if verdict == "DIFFERS":
        print(f"  documented: {sorted(documented)}")


# --- links ---------------------------------------------------------------
root = project("clean")
case("clean pair", root, [])
case("clean pair, second run", root, [])

root = project("unknown")
item(root, "TST-b", "Test b.", ["INT-nope"])
UNKNOWN = ["ERROR TST: TST-b: linked to unknown item: INT-nope"]
case("link to an unknown item", root, UNKNOWN)

root = project("unknown_hides")
item(root, "INT-two", "Nothing proves this.")
item(root, "TST-b", "Test b.", ["INT-nope"])
item(root, "TST-c", "Test c.")
item(root, "TST-d", "Test d.", ["INT-gone"])
ALL = [
    *UNKNOWN,
    "ERROR TST: TST-d: linked to unknown item: INT-gone",
    "WARNING INT: INT-two: no links from child document: TST",
    "WARNING TST: TST-c: no links to parent document: INT",
]
case("two unknown links and two other mistakes, command line", root, ALL)
case("the same through the scripting interface", root, ALL, "script")

root = project("uncovered")
item(root, "INT-two", "Nothing proves this.")
case("intent nothing links to", root, ["WARNING INT: INT-two: no links from child document: TST"])

root = project("orphan")
item(root, "TST-b", "Test b.")
case("test that links to nothing", root, ["WARNING TST: TST-b: no links to parent document: INT"])

root = project("notext")
item(root, "INT-one", "")
case("item with no text", root, ["WARNING INT: INT-one: no text"])

root = project("two_intents")
item(root, "INT-two", "Second intent.")
item(root, "TST-a", "Test a.", ["INT-one", "INT-two"])
case("one test linked to two intents", root, [])

root = project("inactive")
item(root, "INT-two", "Second intent.", extra="active: false\n")
item(root, "TST-b", "Test b.", ["INT-two"])
case("link to an inactive intent", root, ["ERROR TST: TST-b: linked to inactive item: INT-two"])
case("the same through the scripting interface", root, ["ERROR TST: TST-b: linked to inactive item: INT-two"], "script")

root = project("levels")
item(root, "INT-two", "Second intent.")
item(root, "TST-b", "Test b.", ["INT-two"])
case("two items at the same level, without -L", root, [
    "WARNING INT: duplicate level: 1.0 (INT-one, INT-two)",
    "WARNING TST: duplicate level: 1.0 (TST-a, TST-b)",
], "levels")

# --- a double id. The documentation makes the file name the id and names no finding for a double. ---
root = project("double_folder")
item(root, "INT-one", "Same id, other text.", path="intents/more/INT-one.yml")
case("double id: same file name in a subfolder", root, None)

root = project("double_document")
document(root, "again", "INT")
item(root, "INT-one", "Same id, other text.", path="again/INT-one.yml")
case("double id: two documents with one prefix", root, None)

root = project("double_number")
item(root, "INT-001", "Number one.")
item(root, "INT-1", "Number one again.")
item(root, "TST-b", "Test b.", ["INT-001"])
case("double id: INT-001 and INT-1", root, None)

root = project("double_key")
item(root, "INT-one", "First intent.", extra="text: Another text.\n")
case("double field in one file", root, None)
print("  text kept:", (root / "intents/INT-one.yml").read_text().split("text:")[1].strip())

# --- review and changed text --------------------------------------------
root = project("never_reviewed")
# -v prints INFO lines without their level, so -w is the way to see them.
case("never reviewed, -w", root, [
    "WARNING INT: INT-one: needs initial review",
    "WARNING TST: TST-a: needs initial review",
], "-w")

root = project("never_reviewed_F")
case("never reviewed, -F should not touch files", root, [], "-F")
print("  link after -F:", (root / "tests/TST-a.yml").read_text().split("links:")[1].split("normative")[0].strip())
change(root, "intents/INT-one.yml", "First intent.", "First intent, now different.")
case("first run with -F, then the intent text changes, -F", root, [
    "WARNING INT: INT-one: unreviewed changes", "WARNING TST: TST-a: suspect link: INT-one",
], "-F")

CHANGED = ["WARNING INT: INT-one: unreviewed changes", "WARNING TST: TST-a: suspect link: INT-one"]
root = project("changed")
doorstop(root)
change(root, "intents/INT-one.yml", "First intent.", "First intent, now different.")
case("intent text changes and nothing else", root, CHANGED)
case("the same, second run", root, CHANGED)
case("the same, -F", root, CHANGED, "-F")
case("the same through the scripting interface", root, CHANGED, "script")
case("the same, -e makes warnings errors", root, [c.replace("WARNING", "ERROR") for c in CHANGED], "-e")
subprocess.run([DOORSTOP, "review", "INT-one"], cwd=root, capture_output=True, check=True)
case("after review of the intent only", root, CHANGED[1:])
subprocess.run([DOORSTOP, "clear", "TST-a"], cwd=root, capture_output=True, check=True)
case("after review and clear", root, [])

root = project("changed_first")
change(root, "intents/INT-one.yml", "First intent.", "First intent, now different.")
case("text changed before the first run", root, [])

root = project("changed_test")
doorstop(root)
change(root, "tests/TST-a.yml", "Test a.", "Test a, now different.")
case("test text changes", root, ["WARNING TST: TST-a: unreviewed changes"])

root = project("link_added")
item(root, "INT-two", "Second intent.")
item(root, "TST-b", "Test b.", ["INT-two"])
doorstop(root)
change(root, "tests/TST-a.yml", "links:\n", "links:\n- INT-two\n")
case("a reviewed test gains a link", root, ["WARNING TST: TST-a: unreviewed changes"])

for name, old, new in [
    ("only a line break is added", "First intent.", "First\n  intent."),
    ("only a double space is added", "First intent.", "First  intent."),
    ("only the case of a letter changes", "First intent.", "first intent."),
]:
    root = project("small_change")
    doorstop(root)
    change(root, "intents/INT-one.yml", old, new)
    case(name, root, CHANGED)

root = project("header")
item(root, "INT-one", "First intent.", extra="header: Title\n")
doorstop(root)
change(root, "intents/INT-one.yml", "Title", "Other title")
case("only the header changes", root, [])

# --- shape of names ------------------------------------------------------
# The documentation forbids a separator inside a name. Our real test names have dashes, like d14-log.
root = project("dash_name")
item(root, "INT-core-12", "Id with a dash and a number.")
item(root, "TST-d14-log", "Test with a dash.", ["INT-core-12"])
case("a dash inside a name, -w", root, None, "-w")

root = project("dash_collision")
item(root, "INT-core-12", "Twelve.")
item(root, "INT-core-012", "Another twelve.")
item(root, "TST-d14-log", "Test.", ["INT-core-12"])
case("INT-core-12 and INT-core-012, only the first is linked", root, None)

root = project("case_names")
item(root, "INT-abc", "Lower.")
item(root, "INT-Abd", "Mixed.")
item(root, "TST-b", "Test.", ["INT-ABC", "INT-abd"])
case("links that differ from the id only in case", root, None)

root = project("extra_field")
item(root, "INT-one", "First intent.", extra="why: [a, b]\n")
case("an extra field of our own", root, [])
print("  kept:", "why:" in (root / "intents/INT-one.yml").read_text())

# --- git and time --------------------------------------------------------
root = project("staged")
doorstop(root)
staged = subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=root, capture_output=True, text=True).stdout.split()
print(f"\n## one plain check staged by itself: {staged or 'nothing'}")

print("\n## 146 intents and 203 tests")
for label, new, *flags in (
    ["plain, first run", True], ["plain, second run", False],
    ["-F, first run", True, "-F"], ["-F, second run", False, "-F"], ["script, third run", False, "script"],
):
    if new:
        root = project("size")
        for n in range(1, 146):
            item(root, f"INT-{n:03}", f"Intent {n}.")
        for n in range(1, 203):
            item(root, f"TST-{n:03}", f"Test {n}.", [f"INT-{(n - 1) % 145 + 1:03}"])
    start = time.time()
    done, found, changed = doorstop(root, *flags)
    print(f"  {label}: {time.time() - start:.1f} s, {len(found)} findings, {len(changed)} files rewritten")

print()
for verdict in ("as documented", "not documented", "DIFFERS"):
    names = [name for name, v in results if v == verdict]
    print(f"{len(names)} {verdict}" + ("" if verdict == "as documented" else ": " + "; ".join(names)))
