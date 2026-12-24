# ref: program openfasttrace
# Features 2, 3, 5 and 6 against OpenFastTrace: double ids, names of tests that do not exist, intents nothing proves, tests
# that prove no intent, and the intents a test belongs to. Random pages, one start of the jar. known.md has what differs by design.
import sys
from collections import Counter

from helpers import ask, differences, finish, project, run, same, write
from pages import files, plan, rounds
from references import run_openfasttrace

FACTS = ("double", "unknown", "unproved", "unlinked", "links")
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20261224
both = rounds(seed, 260, without=("empty text",))
pages = [files(cases) for cases in both]
folder = project("openfasttrace", {})
answers = run_openfasttrace(both, folder / "reference")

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
    at = {kind: Counter(m["line"] for m in mistakes if m["kind"] == kind) for kind in ("double-id", "unknown-test", "missing-field")}
    doubled = Counter({rows[line]["id"]: 0 for line in at["double-id"] if line in rows})
    for line, count in at["double-id"].items():
        doubled[rows[line]["id"] if line in rows else line] += count
    intents = ask(folder, "list")["intents"]
    unproved = [i["id"] for i in ask(folder, "list", "--unproved")["intents"]]
    tests = ask(folder, "tests")["tests"]
    ours = {
        "double": doubled,
        "unknown": at["unknown-test"],
        "empty": set(at["missing-field"]),
        "unproved": set(unproved) - doubled.keys(),
        "unlinked": {t["name"] for t in ask(folder, "tests", "--unlinked")["tests"]},
        "links": {(t["name"], i) for t in tests for i in t["intents"]},
    }
    for fact in FACTS:
        same(f"round {number}, {fact}: the tool against the reference", ours[fact], answer[fact])
    same(f"round {number}, links seen from the intents", {(t, i["id"]) for i in intents for t in i["tests"]}, answer["links"])
    same(f"round {number}, mistakes nobody planted", [m for m in mistakes if m["kind"] not in ("double-id", "unknown-test")][:5], [])
    # One question about one test, as a person asks it.
    test, intent = sorted(answer["links"])[0]
    one = ask(folder, "tests", test)["tests"]
    same(f"round {number}, tests {test}", [(t["name"], intent in t["intents"]) for t in one], [(test, True)])
    same(f"round {number}, tests {test}, for a person", intent in run(folder, "tests", test).stdout, True)
finish()
