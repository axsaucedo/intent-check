# ref: program sh
# Feature 10: run the proof of an intent and keep when it last passed. The shell runs the same tests without the tool and says how
# each ends. Each test that passes writes the time by the shell's own clock, and each run leaves a line in ran.log.
import time
from collections import Counter
from datetime import UTC, datetime, timedelta

from helpers import HEAD, TESTS, ask, counts_first, finish, project, refused, run, same, write
from references import run_sh

# Only {name} and {path} are filled in. The other braces are the shell's.
RUN = r"""page = "intents.md"
tests = "tests/workflows/*.wf"
run = 'N={name}; sh {path} "${N}"'
"""
BODY = '''# ref: own
echo "$1" >> ran.log
echo "hello from $1"
echo "trouble in $1" >&2
'''
PASS = 'mkdir -p when\ndate -u +%Y-%m-%dT%H:%M:%S > "when/$1"\n'
FILES = {
    "d01": ("d01-pass.wf", BODY + PASS),
    "d02": ("d02-fail.wf", BODY + "exit 3\n"),
    "d03": ("d03-shared.wf", BODY + PASS),
    "d04": ("d04-needs-a-file.wf", BODY + "test -f there.txt || exit 1\n" + PASS),
    "d05": ("d05-it's \"odd\" $HOME; x.wf", BODY + PASS),
    "d'6": ("d'6.wf", BODY + PASS),
    "d 7": ("d 7.wf", BODY + PASS),
    "d08": ("d08-unlinked.wf", BODY + "exit 9\n"),
    "d09": ("d09-syntax.wf", BODY + "if then\n"),
}
PAGE = f"""## Things

{HEAD}| t-1 | Passes. | x | `d01`, `d03` |
| t-2 | One of two fails. | x | `d02`, `d03` |
| t-3 | Has no test. | x | None. |
| t-4 | Needs a file. | x | `d04`, `d01` |
| t-5 | Odd names. | x | `d05`, `d'6`, `d 7` |
| t-6 | Broken. | x | `d09` |
"""
folder = project("prove", {"intents.md": PAGE, "there.txt": "", "src/x.txt": ""} | {TESTS + f: t for f, t in FILES.values()}, RUN)
path = {name: TESTS + file for name, (file, _) in FILES.items()}


def by_shell():
    codes = run_sh(folder, [*path.values()])
    (folder / "ran.log").unlink()
    return {name: codes[p] for name, p in path.items()}


def ran():
    log = folder / "ran.log"
    lines = log.read_text().split("\n")[:-1] if log.exists() else []
    log.unlink(missing_ok=True)
    return Counter(lines)


def results(answer):
    same("each run says in seconds how long it took", all(0 <= r["seconds"] < 180 for r in answer["runs"]), True)
    return sorted((r["test"], r["exit"], r["passed"]) for r in answer["runs"])


def wanted(codes, *names):
    return sorted((n, codes[n], codes[n] == 0) for n in names)


def passed():
    return {t["name"]: t["passed"] for t in ask(folder, "tests")["tests"]}


# The tool notes the time at some moment from the end of the test to the end of the command, in UTC and to the second.
def noted(what, name, value, end):
    if value is None:
        return same(f"{what}: {name} has a time", value, "a time")
    at = datetime.fromisoformat(value)
    at = at if at.tzinfo else at.replace(tzinfo=UTC)
    wrote = datetime.fromisoformat((folder / "when" / name).read_text().strip()).replace(tzinfo=UTC)
    fine = wrote - timedelta(seconds=2) <= at <= end and at.utcoffset() == timedelta(0) and at.microsecond == 0
    same(f"{what}: {name} passed at {value}, the shell says {wrote}", fine, True)


codes = by_shell()
linked = [n for n in FILES if n != "d08"]
assert [n for n in FILES if codes[n]] == ["d02", "d08", "d09"], f"the check itself is wrong: {codes}"
same("nothing has passed yet", set(passed().values()), {None})

# One intent that passes, asked from a folder below: its two tests run once each, and no other.
same("prove t-1", results(ask(folder / "src", "prove", "t-1")), wanted(codes, "d01", "d03"))
same("prove t-1: what ran", ran(), Counter(["d01", "d03"]))

# All of them. Neither a failure nor an intent without a test stops the others, and a shared test runs once.
answer = ask(folder, "prove", "--all", exit=1)
end = datetime.now(UTC)
same("prove --all", results(answer), wanted(codes, *linked))
same("prove --all: what ran, with the names as the tool fills them in", ran(), Counter(linked))
same("prove --all: intents without a test", answer["unproved"], ["t-3"])
before = passed()
same("tests that never passed", {n for n, t in before.items() if t is None}, {n for n in FILES if n == "d08" or codes[n]})
for name in linked:
    if not codes[name]:
        noted("prove --all", name, before[name], end)
intents = {i["id"]: i for i in ask(folder, "list")["intents"]}
same("an intent has a time when all its tests have one", [i for i, x in intents.items() if x["passed"]], ["t-1", "t-4", "t-5"])
same("a pass does not mean that somebody looked", {x["looked"] for x in intents.values()}, {"never"})

# The file goes, so the shell says that d04 fails now. It keeps its old time, and so does its intent, though d01 passes again.
time.sleep(2.1)
(folder / "there.txt").unlink()
codes = by_shell()
assert codes["d04"] == 1, "the check itself is wrong"
same("prove t-4 t-3 after the file is gone", results(ask(folder, "prove", "t-3", "t-4", exit=1)), wanted(codes, "d01", "d04"))
end = datetime.now(UTC)
after = passed()
same("a test that fails keeps its time", after["d04"], before["d04"])
same("a test that passes again has a new time", after["d01"] > before["d01"], True)
noted("prove t-4", "d01", after["d01"], end)
same("a test that did not run keeps its time", after["d03"], before["d03"])
times = {i["id"]: i["passed"] for i in ask(folder, "list")["intents"]}
same("an intent has the oldest time of its tests", (times["t-4"], times["t-1"]), (before["d04"], before["d03"]))
write(folder, {"there.txt": ""})
ran()

# What a test prints goes to stderr, for a person and in JSON.
for args in (("prove", "t-1"), ("prove", "t-1", "--json")):
    done = run(folder, *args)
    same(f"{' '.join(args)}: exit", done.returncode, 0)
    same(f"{' '.join(args)}: what the test prints is on stderr", "hello from d01" in done.stderr and "trouble in d01" in done.stderr, True)
    same(f"{' '.join(args)}: and not on stdout", "hello from" in done.stdout or "trouble in" in done.stdout, False)
counts_first("prove", run(folder, "prove", "t-1"), 0, 5, 1)
same("an intent without a test fails alone", ask(folder, "prove", "t-3", exit=1)["runs"], [])
ran()
for args in (("prove",), ("prove", "t-9"), ("prove", "t-1", "t-9")):
    refused(" ".join(args), run(folder, *args))
same("nothing ran for an id that does not exist", ran(), Counter())
finish()
