"""Spike 3: read the features page into fields, print it back, expand proof names.

Usage: page.py roundtrip | edit | ids | odd | names
"""
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
PAGE = ROOT / "tests/real/adrs/features.md"
WORKFLOWS = ROOT / "tests/real/tests/workflows"
FIELDS = ("what", "how", "proof")


def cells(line):
    # Only a backslash right before a pipe is an escape. The page also has the key C-\ in a code span.
    parts = re.split(r"(?<!\\)\|", line)
    if len(parts) != 5 or parts[0] or parts[4]:
        raise ValueError(f"not a row of three cells: {line}")
    return [p.strip().replace(r"\|", "|") for p in parts[1:4]]


def parse(text):
    """Blocks in page order: ('text', line), ('head', cells), ('row', dict). Section is the last ## heading."""
    blocks, section, in_table = [], "", False
    for number, line in enumerate(text.split("\n"), 1):
        if line.startswith("## "):
            section = line[3:]
        if not line.startswith("|"):
            in_table = False
            blocks.append(("text", line))
        elif line == "|---|---|---|":
            continue  # printed again after every head
        elif not in_table:
            in_table = True
            blocks.append(("head", cells(line)))
        else:
            row = dict(zip(FIELDS, cells(line)), section=section, line=number)
            blocks.append(("row", row))
    return blocks


def show(blocks):
    def row(values):
        return "| " + " | ".join(v.replace("|", r"\|") for v in values) + " |"

    out = []
    for kind, value in blocks:
        if kind == "text":
            out.append(value)
        elif kind == "head":
            out += [row(value), "|---|---|---|"]
        else:
            out.append(row([value[f] for f in FIELDS]))
    return "\n".join(out)


def rows():
    return [v for k, v in parse(PAGE.read_text()) if k == "row"]


def files():
    """Workflow name to path. The name is the part of the file name before the first dash."""
    return {p.name.split("-")[0]: p for p in sorted(WORKFLOWS.glob("*.wf"))}


def names(proof):
    """Workflow names in a proof cell, ranges expanded."""
    name = r"`([a-z]\d+[a-z]?)`"
    found = []
    for first, last in re.findall(name + r"(?: to " + name + ")?", proof):
        found.append(first)
        if last:
            assert first[0] == last[0], proof
            width = len(first) - 1
            found += [f"{first[0]}{n:0{width}}" for n in range(int(first[1:]) + 1, int(last[1:]) + 1)]
    return found


def roundtrip():
    old = PAGE.read_bytes()
    new = show(parse(old.decode())).encode()
    print(f"rows {len(rows())}, bytes in {len(old)}, bytes out {len(new)}, same {old == new}")
    print("differing bytes:", sum(a != b for a, b in zip(old, new)) + abs(len(old) - len(new)))


def edit():
    old = PAGE.read_text()
    blocks = parse(old)
    row = next(v for k, v in blocks if k == "row" and "|" in v["how"])
    row["proof"] = "`d09`. A new | proof."
    for line in difflib.unified_diff(old.split("\n"), show(blocks).split("\n"), "before", "after", "", "", 0, ""):
        print(line)
    before, after = cells(old.split("\n")[row["line"] - 1]), cells(show(blocks).split("\n")[row["line"] - 1])
    print("cells changed:", [f for f, a, b in zip(FIELDS, before, after) if a != b])


def ids():
    """Try an id column: put one in front of every row, take it out again, and see what is left."""
    old = PAGE.read_text().split("\n")
    new, number = [], 0
    for line in old:
        if line == "|---|---|---|":
            line = "|---" + line
        elif line.startswith("| What you"):
            line = "| Id " + line
        elif line.startswith("|"):
            number += 1
            line = f"| i{number} " + line
        new.append(line)
    back = [re.sub(r"^\|[^|]*(?=\|)", "", l) if l.startswith("|") else l for l in new]
    print(f"ids given {number}, lines changed {sum(a != b for a, b in zip(old, new))} of {len(old)}, same after taking them out {back == old}")
    try:
        parse("\n".join(new))
    except ValueError as error:
        print("the parser for three cells says:", str(error)[:60])


def odd():
    all_rows = rows()
    raw = PAGE.read_text().split("\n")
    print("rows with an escaped pipe", [r["line"] for r in all_rows if r"\|" in raw[r["line"] - 1]])
    print("rows with a backslash that is no escape", [r["line"] for r in all_rows if re.search(r"\\(?!\|)", raw[r["line"] - 1])])
    print("rows with a Markdown link", [r["line"] for r in all_rows if "](" in raw[r["line"] - 1]])
    print("ranges", [(r["line"], m) for r in all_rows for m in re.findall(r"`\w+` to `\w+`", r["proof"])])
    print("a remark in brackets right after a name", [r["line"] for r in all_rows if re.search(r"`[a-z]\d+[a-z]?` \(", r["proof"])])
    print("table heads", {tuple(v) for k, v in parse(PAGE.read_text()) if k == "head"})
    text = [v for k, v in parse(PAGE.read_text()) if k == "text"]
    print("text lines", len(text), "of", len(raw), "and those that speak of proof:", [t[:150] for t in text if re.search("fakes only", t)])
    auto = [r for r in all_rows if r["section"] == "Automations"]
    print("rows under Automations", len(auto), "and those that say Fakes only", sum("Fakes only" in r["proof"] for r in auto))
    plain = [r for r in all_rows if not re.search(r"Real:|\bYou\b|tmux", r["proof"])]
    print("rows with no Real:, no You and no tmux in the proof", len(plain))
    print("same 'what' twice", len(all_rows) - len({r["what"] for r in all_rows}))


def count():
    all_rows, known = rows(), files()
    named = [set(names(r["proof"])) for r in all_rows]
    used = set().union(*named)
    print("sections with a table", len({r["section"] for r in all_rows}))
    print("rows", len(all_rows))
    print("workflow files", len(known), "of", len(list(WORKFLOWS.glob("*.wf"))))
    print("rows that name a workflow", sum(map(bool, named)))
    print("rows that name none:")
    for r, n in zip(all_rows, named):
        if not n:
            print(f"  line {r['line']}: {r['proof']}")
    for label in ("No workflow", "Real:", "You:", "Fakes only", "fakes only", "Test terminal only", "make shader-check"):
        print(f"rows with '{label}'", sum(label in r["proof"] for r in all_rows))
    print("rows with You in any form", sum(bool(re.search(r"\bYou\b", r["proof"])) for r in all_rows))
    print("rows with 'Real:' followed by a no", [r["line"] for r in all_rows if re.search(r"Real: not yet", r["proof"])])
    print("workflows no row names", sorted(known.keys() - used))
    print("names that match no file", sorted(used - known.keys()))
    print("most rows for one workflow", sorted(((sum(k in n for n in named), k) for k in used), reverse=True)[:5])
    print("other code spans in proof:", sorted({s for r in all_rows for s in re.findall("`([^`]+)`", r["proof"]) if not re.fullmatch(r"[a-z]\d+[a-z]?", s)}))


if __name__ == "__main__":
    {"roundtrip": roundtrip, "edit": edit, "ids": ids, "odd": odd, "names": count}[sys.argv[1]]()
