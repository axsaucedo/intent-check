# ref: own
# README, "What is kept": never, current and changed, what is dropped, and a file that cannot be read is never overwritten.
from helpers import HEAD, TESTS, ask, finish, project, refused, run, same, write

ROWS = {n: f"| t-{n} | Do {n}. | x | `d0{n}` |\n" for n in range(1, 5)}
folder = project("state", {f"{TESTS}d0{n}.wf": "ref: own\n" for n in ROWS} | {"src/x.txt": ""})
state = folder / "intents-state.json"


def page(rows):
    write(folder, {"intents.md": f"## Things\n\n{HEAD}{''.join(rows.values())}"})


def looked():
    return {int(i["id"][2:]): i["looked"] for i in ask(folder, "list")["intents"]}


def changed():
    return [i["id"] for i in ask(folder, "list", "--changed")["intents"]]


page(ROWS)
same("before anybody looked", looked(), dict.fromkeys(ROWS, "never"))
for args in ((), ("check",), ("list", "--changed"), ("tests",)):
    run(folder, *args)
same("reading writes nothing", state.exists(), False)

# Asked from a folder below. The file lies beside intents.toml all the same.
answer = ask(folder / "src", "looked", "t-2", "t-1", "t-3")["intents"]
same("looked says what it noted", {i["id"]: i["looked"] for i in answer}, dict.fromkeys(["t-1", "t-2", "t-3"], "current"))
same("after a look", looked(), {1: "current", 2: "current", 3: "current", 4: "never"})
page(ROWS | {1: ROWS[1].replace("Do 1", "Do one"), 4: ROWS[4].replace("Do 4", "Do four")})
same("one changed, and one that nobody looked at is not", looked(), {1: "changed", 2: "current", 3: "current", 4: "never"})
same("list --changed leaves never out", changed(), ["t-1"])
same("filters together", ask(folder, "list", "--changed", "--unproved")["intents"], [])
same("an id and the filter", ask(folder, "list", "t-2", "--changed")["intents"], [])

# One intent or test on a line, so that two people can change the file beside each other.
page(ROWS)
ask(folder, "prove", "--all")
lines = state.read_text().split("\n")
all_names = ("t-1", "t-2", "t-3", "d01", "d02", "d03", "d04")
places = {name: [n for n, line in enumerate(lines) if f'"{name}"' in line] for name in all_names}
same("each stands once", {name: len(at) for name, at in places.items()}, dict.fromkeys(places, 1))
for names in (("t-1", "t-2", "t-3"), ("d01", "d02", "d03", "d04")):
    order = [places[name] for name in names]
    same("each on a line of its own, sorted", order, [[n] for n in sorted({n for at in order for n in at})])
same("running the tests leaves the looks alone", looked(), {1: "current", 2: "current", 3: "current", 4: "never"})
held = state.read_bytes()
ask(folder, "looked", "t-3", "t-1")
same("a look at what is current changes nothing", state.read_bytes(), held)

# A row that goes and comes back is kept until the next write, and a refusal is no write.
page({n: r for n, r in ROWS.items() if n != 2})
same("the file while a row is gone", state.read_bytes(), held)
refused("looked at an id that is gone", run(folder, "looked", "t-2"))
refused("looked at one that is there and one that is not", run(folder, "looked", "t-4", "t-9"))
refused("looked without an id", run(folder, "looked"))
same("the file after refusals", state.read_bytes(), held)
page(ROWS)
same("a row that is back is as it was", looked()[2], "current")
page({n: r for n, r in ROWS.items() if n != 2})
(folder / TESTS / "d03.wf").rename(folder / "d03.wf")
ask(folder, "looked", "t-4")
text = state.read_text()
kept = {n for n in (*all_names, "t-4") if f'"{n}"' in text}
same("the next write drops what is gone and nothing else", kept, {*all_names, "t-4"} - {"t-2", "d03"})
page(ROWS)
(folder / "d03.wf").rename(folder / TESTS / "d03.wf")
same("after it is dropped nobody has looked", looked(), {1: "current", 2: "never", 3: "current", 4: "current"})
same("nor has the test passed", [t["name"] for t in ask(folder, "tests")["tests"] if not t["passed"]], ["d03"])

# Two branches that both changed it leave marks in it. That work must not be wiped.
marks = f"<<<<<<< ours\n{text}=======\n>>>>>>> theirs\n"
for what, broken in {"marks of a merge": marks, "JSON of another shape": "[]\n", "half a file": text[:40]}.items():
    write(folder, {"intents-state.json": broken})
    for args in (("list",), ("list", "--changed"), ("looked", "t-1"), ("prove", "t-1")):
        refused(f"{what}: {' '.join(args)}", run(folder, *args))
    same(f"{what}: the file is as it was", state.read_text(), broken)
write(folder, {"intents-state.json": text})
same("and after it is mended all is there", looked()[1], "current")
finish()
