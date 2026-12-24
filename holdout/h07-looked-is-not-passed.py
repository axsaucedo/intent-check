# ref: program sh
# The proof is run, breaks and is repaired, while the text changes. The shell, asked directly, says which test passes.
import re
import subprocess
import time
from datetime import datetime, timedelta, timezone

from common import HEAD, Project, counts, done, expect, numbers

# A folder with a space and a quote in it. README: "with {name} and {path} quoted".
p = Project(tests="Bo's tests/*.sh", run="echo {name} >> runs.log; sh {path}")
p.write("intents.md", "## Shop\n\n" + HEAD + "| shop-1 | Open the door, to let people in. | `open` | `t01` |\n"
        "| shop-2 | Sell bread, to live. | `sell` | `t01`, `t02` |\n| shop-3 | Sell hope. | `hope` | None. |\n")
p.write("Bo's tests/t01-door.sh", "# ref: own\necho the door talks\n")
p.write("Bo's tests/t02-bread.sh", "# ref: own\ntest ! -e burnt || exit 3\n")
p.write("deep/er/x", "x")
p.commit("chore: start")


def shell(name):
    # The reference. It is first shown to tell a pass from a failure, below.
    path = next(p.dir.glob(f"Bo's tests/{name}-*"))
    return subprocess.run(["/bin/sh", str(path)], cwd=p.dir, capture_output=True).returncode


def prove(*ids, tests, code, unproved=(), **more):
    p.write("runs.log", "")
    found = p.json("prove", *ids, code=code, **more)
    # README: "Run the tests of these intents, each once".
    expect(f"prove {ids} runs each test once", sorted(p.read("runs.log").split()), tests)
    expect(f"prove {ids} says what the shell says", {r["test"]: (r["exit"], r["passed"]) for r in found["runs"]},
           {t: (shell(t), shell(t) == 0) for t in tests})
    expect(f"prove {ids} names the intents without a test", found["unproved"], list(unproved))
    return found


def when(text):
    # README: "Times are in UTC, to the second." schema.json: "in ISO 8601 and UTC".
    if not text:
        expect("a test that passed has a time", text, "a time")
        return datetime.min.replace(tzinfo=timezone.utc)
    stamp = datetime.fromisoformat(text)
    expect(f"{text} is in UTC, to the second", (stamp.utcoffset(), stamp.microsecond), (timedelta(0), 0))
    return stamp


def looked():
    return {i: row["looked"] for i, row in p.intents().items()}


expect("nobody looked yet and nothing passed", [(i["looked"], i["passed"]) for i in p.intents().values()], [("never", None)] * 3)
start = datetime.now(timezone.utc).replace(microsecond=0)
# README: "1 when ... prove has ... an intent without one". "An intent without a test does not stop the others from running."
prove("--all", tests=["t01", "t02"], code=1, unproved=["shop-3"])
passed = p.intents()
expect("the time is when it ran", start <= when(passed["shop-1"]["passed"]) <= datetime.now(timezone.utc), True)
expect("an intent without a test never passed", passed["shop-3"]["passed"], None)
# README: "A test that passes does not mark an intent as looked at." ADR-001: "The tool never marks an intent as looked at by itself".
expect("a passing test is not a look", set(looked().values()), {"never"})
p.write("runs.log", "")
ran = p.run("prove", "shop-1")
expect("prove of a good intent is well", ran.returncode, 0)
# README: "What it prints goes to stderr."
expect("the talk of a test is on stderr only", ("the door talks" in ran.err, "the door talks" in ran.out), (True, False))
expect("prove counts in its first line", counts(ran.out), numbers(p.json()["summary"]))

old = {t["name"]: t["passed"] for t in p.json("tests")["tests"]}
time.sleep(1.1)
p.write("burnt", "")
expect("the shell sees the break", (shell("t01"), shell("t02")), (0, 3))
prove("shop-2", tests=["t01", "t02"], code=1, cwd="deep/er")
now = {t["name"]: t["passed"] for t in p.json("tests")["tests"]}
# README: "A test that fails keeps the time it last passed."
expect("a failure keeps the old time", now["t02"], old["t02"])
expect("a pass gets a new time", when(now["t01"]) > when(old["t01"]), True)
# schema.json: "When the test that passed longest ago last passed."
expect("an intent is as old as its oldest pass", p.intents()["shop-2"]["passed"], old["t02"])
(p.dir / "burnt").unlink()
prove("shop-2", tests=["t01", "t02"], code=0)

# README: "Note that somebody looked at the proof of these intents as their text is now."
expect("looked names what it noted", [i["id"] for i in p.json("looked", "shop-1", "shop-3")["intents"]], ["shop-1", "shop-3"])
expect("only the two are looked at", looked(), {"shop-1": "current", "shop-2": "never", "shop-3": "current"})
p.commit("docs: looked")


def changed():
    ids = list(p.intents("--changed"))
    text = re.findall(r"^([\w-]+): ", p.run("list", "--changed").out.split("\n", 1)[-1], re.M)
    # README: "--changed lists only changed and not never."
    want = [i for i, state in looked().items() if state == "changed"]
    expect("--changed is what the list says, in JSON and in text", (ids, text), (want, want))
    return ids


expect("nothing changed", changed(), [])
# README: "Only its text and its how count, to the letter."
for old_text, new_text, want in (("Open the door", "Open the Door", ["shop-1"]), ("`open`", "`open -v`", ["shop-1"]),
                                 ("`t01` |", "`t02` |", []), ("## Shop", "Some words.\n\n## Our shop", []),
                                 ("Sell bread", "Sell more bread", [])):
    p.change(old_text, new_text)
    expect(f"after {old_text!r} became {new_text!r}", changed(), want)
    p.change(new_text, old_text)
    expect(f"after {new_text!r} went back to {old_text!r}", changed(), [])
p.change("Open the door", "Open all doors")
prove("shop-1", tests=["t01"], code=0)
expect("a passing test does not hide a changed text", changed(), ["shop-1"])
p.run("looked", "shop-1")
expect("a new look does", changed(), [])

# README: "What is kept about an intent or a test that is gone is dropped at the next write."
row = "| shop-3 | Sell hope. | `hope` | None. |\n"
p.change(row, "")
p.run("looked", "shop-1")
expect("the state forgets an intent that is gone", "shop-3" in p.read("intents-state.json"), False)
p.write("intents.md", p.read() + row)
expect("an intent that comes back starts anew", looked()["shop-3"], "never")
expect("the state knows a test that is there", "t02" in p.read("intents-state.json"), True)
(p.dir / "Bo's tests/t02-bread.sh").unlink()
p.run("looked", "shop-1")
expect("a test that is gone is forgotten", "t02" in p.read("intents-state.json"), False)
done()
