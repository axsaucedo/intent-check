# ref: program doorstop
# Features 2, 3 and 5 against Doorstop: names of tests that do not exist, rows without a text, intents nothing proves and
# tests that prove no intent. Random pages, one Doorstop process. known.md says why double ids are not sent.
import sys
from collections import Counter

from helpers import ask, differences, finish, project, same, write
from pages import files, plan, rounds
from references import run_doorstop

FACTS = ("unknown", "empty", "unproved", "unlinked")
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20261225
both = rounds(seed, 130, without=("double id",))
pages = [files(cases) for cases in both]
folder = project("doorstop", {})
answers = run_doorstop(both, folder / "reference")

# The reference and the plan must agree first. If they do not, the converter or the reference is wrong and not the tool.
for number, (cases, answer) in enumerate(zip(both, answers, strict=True), 1):
    for fact in FACTS:
        same(f"round {number}, {fact}: the reference against the plan", answer[fact], plan(cases)[fact])
if differences:
    finish()
print("the reference agrees with the plan")

for number, (cases, answer) in enumerate(zip(both, answers, strict=True), 1):
    for old in (folder / "tests").rglob("*.wf"):
        old.unlink()
    write(folder, pages[number - 1])
    rows = {row["line"]: row for case in cases for row in case.rows}
    mistakes = ask(folder, "check", exit=1)["mistakes"]
    at = {kind: Counter(m["line"] for m in mistakes if m["kind"] == kind) for kind in ("unknown-test", "missing-field")}
    unproved = [i["id"] for i in ask(folder, "list", "--unproved")["intents"]]
    ours = {
        "unknown": at["unknown-test"],
        "empty": set(at["missing-field"]),
        "unproved": set(unproved),
        "unlinked": {t["name"] for t in ask(folder, "tests", "--unlinked")["tests"]},
    }
    for fact in FACTS:
        same(f"round {number}, {fact}: the tool against the reference", ours[fact], answer[fact])
    same(f"round {number}, mistakes nobody planted", [m for m in mistakes if m["kind"] not in ("unknown-test", "missing-field")][:5], [])
finish()
