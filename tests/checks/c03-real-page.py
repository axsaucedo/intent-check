# ref: recording tests/real/adrs/features.md
# Features 3, 5 and 11 on the real page and its 220 real workflows: nothing is lost, nothing is called a mistake, ids stay.
# The counts are taken from the recorded files by the few lines below, which share nothing with the tool.
import re
import shutil

from helpers import ROOT, ask, finish, project, run, same

REAL = ROOT / "tests" / "real"
folder = project("real-page", {})
shutil.copytree(REAL / "tests", folder / "tests")
shutil.copytree(REAL / "adrs", folder / "adrs")
recorded = (REAL / "adrs/features.md").read_bytes()

rows = [line for line in recorded.decode().split("\n") if re.match(r"\| (?!What you( or an agent)? can do)", line)]
cells = [re.split(r"(?<!\\)\|", line)[1:-1] for line in rows]
whats = [row[0].strip().replace("\\|", "|") for row in cells]
files = {re.split("[-.]", path.name)[0] for path in (REAL / "tests/workflows").glob("*.wf")}
named = []
for row in cells:
    spans = set(re.findall(r"`([^`]+)`", row[2])) & files
    for first, last in re.findall(r"`(\w+)` to `(\w+)`", row[2]):
        spans |= {name for name in files if first <= name <= last}
    named.append(spans)
assert len(cells) == 161 and len(files) == 220, "the recorded page changed"

loaded = ask(folder, "load", "adrs/features.md")
same("load: rows that got an id", loaded["added"], len(cells))
same("load: the page it wrote", loaded["page"], "intents.md")
same("load leaves its source alone", (folder / "adrs/features.md").read_bytes(), recorded)
same("print --plain gives the recorded bytes back", run(folder, "print", "--plain").stdout.encode() == recorded, True)
page = (folder / "intents.md").read_text(encoding="utf-8")
same("print gives the page back", run(folder, "print").stdout == page, True)

same("mistakes on the real page", ask(folder, "check")["mistakes"], [])
intents = ask(folder, "list")["intents"]
same("texts, in page order", [i["what"] for i in intents], whats)
same("every id stands once", len({i["id"] for i in intents}), len(cells))
same("tests of each row", {i["what"]: sorted(i["tests"]) for i in intents}, {w: sorted(n) for w, n in zip(whats, named, strict=True)})
unproved = [w for w, n in zip(whats, named, strict=True) if not n]
same("rows without a workflow", [i["what"] for i in ask(folder, "list", "--unproved")["intents"]], unproved)
unlinked = {t["name"] for t in ask(folder, "tests", "--unlinked")["tests"]}
same("workflows no row names", unlinked, files - set().union(*named))

# Somebody rewords a row and moves another. Every id stays with its row.
lines = page.split("\n")
row = next(n for n, line in enumerate(lines) if "Copy by selecting" in line)
lines[row] = lines[row].replace("Copy by selecting", "Copy with the mouse")
lines.insert(row + 2, lines.pop(row - 1))
(folder / "intents.md").write_text("\n".join(lines), encoding="utf-8")
before = {i["id"]: i["what"].replace("Copy by selecting", "Copy with the mouse") for i in intents}
same("ids after an edit", {i["id"]: i["what"] for i in ask(folder, "list")["intents"]}, before)
finish()
