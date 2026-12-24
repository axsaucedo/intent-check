# ref: recording tests/real/adrs/features.md
# The same question by two ways has one answer, on the frozen real page and on that page after a bad week.
import re
import shutil

from common import ROOT, Project, counts, done, expect, numbers

REAL = ROOT / "tests" / "real"
original = (REAL / "adrs" / "features.md").read_bytes().decode()
p = Project(tests="tests/workflows/*.wf", programs='tmux = "tmuxcopy"')
shutil.copytree(REAL / "tests" / "workflows", p.dir / "tests" / "workflows")
p.write("features.md", original)


def named(text):
    # In the text form an answer begins a line with the id or name.
    return re.findall(r"^([\w-]+): ", text.split("\n", 1)[1], re.M)


def agree(when):
    report, listed, tests = p.json(), p.json("list")["intents"], p.json("tests")["tests"]
    summary = report["summary"]
    # README: "Print the counts: intents by who proved them, tests by kind of claim and by whether something is behind it."
    by = [sum(i["proved_by"] == v for i in listed) for v in ("outside", "own", "nothing")]
    expect(f"{when}: the counts are those of the list", numbers(summary), [len(listed), *by])
    kinds = {}
    for t in tests:
        kind = kinds.setdefault(t["claims"], {"tests": 0, "backed": 0})
        kind["tests"] += 1
        kind["backed"] += t["backed"]
        # ADR-002: "A test is outside when its claim is a program, a recording or a specification, and something is behind it."
        real = t["claims"] in ("program", "recording", "spec") and t["backed"]
        expect(f"{when}: the verdict of {t['name']} follows from its claim", t["verdict"], "outside" if real else "own")
    expect(f"{when}: the claims are those of the tests", {k: v for k, v in report["claims"].items() if v["tests"]}, kinds)
    verdict = {t["name"]: t["verdict"] for t in tests}
    for i in listed:
        # ADR-002: "An intent is outside when at least one of its tests is. It is own when it has tests and none is outside."
        want = "nothing" if not i["tests"] else "outside" if "outside" in [verdict[t] for t in i["tests"]] else "own"
        expect(f"{when}: {i['id']} is proved as its tests are", i["proved_by"], want)
    # intents.md, links-4: "Ask which intents a test belongs to." It is the other side of the list.
    forward = {(i["id"], t) for i in listed for t in i["tests"]}
    expect(f"{when}: links read the same from both ends", {(i, t["name"]) for t in tests for i in t["intents"]} ^ forward, set())
    asks = {("list", "--unproved"): [i for i in listed if i["proved_by"] == "nothing"],
            ("list", "--own"): [i for i in listed if i["proved_by"] == "own"],
            ("tests", "--unlinked"): [t for t in tests if not t["intents"]],
            ("tests", "--unbacked"): [t for t in tests if not t["backed"]],
            ("tests", "--unlinked", "--unbacked"): [t for t in tests if not t["intents"] and not t["backed"]],
            ("list",): listed, ("tests",): tests}
    for ask, want in asks.items():
        answer, text = p.json(*ask), p.run(*ask).out
        key = "id" if ask[0] == "list" else "name"
        rows = answer["intents" if ask[0] == "list" else "tests"]
        # README: the filters list "the ones no test proves", "the ones no intent names", and together mean "and".
        expect(f"{when}: {ask} keeps the right ones", rows, want)
        expect(f"{when}: {ask} says the same as text", named(text), [r[key] for r in want])
        # README: "Every command but print begins with one line that counts the intents".
        expect(f"{when}: {ask} counts the same in its first line", counts(text), numbers(summary))
        expect(f"{when}: {ask} has the same summary", answer["summary"], summary)
    text = p.mistakes()
    found = p.json("check", code=int(bool(text)))["mistakes"]
    expect(f"{when}: check says the same as text", text, [(m["path"], m["line"], m["kind"]) for m in found])
    # README: "Mistakes are sorted by path, then line."
    expect(f"{when}: mistakes are in order", [m[:2] for m in text], sorted(m[:2] for m in text))
    return {i["line"]: i for i in listed}


rows, inside = 0, False
for text in original.split("\n"):
    inside = text.startswith("|") and (inside or text.endswith("| How | Proof |"))
    rows += inside and not re.search(r"\| How \| Proof \|$|^\|---", text)
# README: "Read a page whose tables have no ids, give each row one, and write it to page."
expect("load gives an id to every row", p.json("load", "features.md")["added"], rows)
# intents.md, page-3: "print it again without losing anything".
expect("the real page comes back to the byte", p.run("print", "--plain").out == original, True)
expect("print gives the page as it is", p.run("print").out == p.read(), True)
listed = agree("the real page")

page = p.read().split("\n")
for i in listed.values():
    expect(f"{i['id']} is at the line list says", page[i["line"] - 1].startswith(f"| {i['id']} |"), True)
proofs = {i["id"]: page[i["line"] - 1].split(" | ")[-1] for i in listed.values()}
for t in p.json("tests")["tests"]:
    plain = {i for i, proof in proofs.items() if f"`{t['name']}`" in proof}
    ranged = {i for i, proof in proofs.items() if "` to `" in proof}
    # README: "A code span names a test when it is the name or the path of one." Only a range may add to what the eye finds.
    found = set(t["intents"])
    expect(f"the links of {t['name']} are those of the page", (plain - found, found - plain - ranged), (set(), set()))

# The bad week. A test is deleted, a row is copied, a row loses a cell, a row gets another alphabet.
gone = "d12"
next((p.dir / "tests/workflows").glob(f"{gone}-*")).unlink()
broken = [("intents.md", n, "unknown-test") for n, text in enumerate(page, 1) if n in listed and f"`{gone}`" in text.split(" | ")[-1]]
expect("the check has rows to break", len(broken) > 1, True)
expect("every row that names the deleted test is reported", p.mistakes(), broken)
expect("asking for the deleted test is an error", p.run("tests", gone).returncode, 2)
agree("a test deleted")
free = [i["line"] for i in listed.values() if gone not in page[i["line"] - 1]]
short, copied, foreign = free[1], free[5], free[-1]
page[short - 1] = " | ".join(page[short - 1].split(" | ")[:-1]) + " |"
page[foreign - 1] = f"| {listed[foreign]['id']} | Открыть вкладку, 新しい窓, مرحبا. | `ф` | None. |"
page.insert(copied, page[copied - 1])
p.write("intents.md", "\n".join(page))
moved = [(path, n + (n > copied), kind) for path, n, kind in broken]
want = sorted([*moved, ("intents.md", short, "bad-row"), ("intents.md", copied + 1, "double-id")])
expect("each mistake of the bad week is at its line", sorted(p.mistakes()), want)
after = agree("the bad week")
# README: "A row with another number of cells is only a bad-row and is not counted."
expect("one row less and one more", len(after), len(listed))
expect("the other alphabets are read as written", after[foreign + 1]["what"], "Открыть вкладку, 新しい窓, مرحبا.")
expect("a damaged page is still printed as it is", p.run("print").out == p.read(), True)
done()
