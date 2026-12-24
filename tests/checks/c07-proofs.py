# ref: own
# README, "Tests in a proof" and "Mistakes": which code spans are links, what a range takes, and two files with one name.
from helpers import HEAD, TESTS, ask, finish, line_of, project, same, write

PAGE = f"""## Tabs

{HEAD}| tabs-1 | A range takes what lies between, in text order. | like `e09` | `d1` to `d3`. Real: tmux. |
| tabs-2 | A path is a name too. | x | `{TESTS}e01-one-two.wf` (left only), and `e02`. |
| tabs-3 | Prose is no link. | x | `make test`, `full`, `D12`, `~/.claude`, `utf-8`, `notes/x.md`, `tests/other.md`, e02. |
| tabs-4 | Both at once. | x | History: `e02`, `f01` to `f02`, `e01`. |
| tabs-10 | Two spans with nothing between them. | x | `e02``make test` and `d98``make bench` |
"""
names = ["d1", "d10-x", "d2-a-b", "d2c", "d3", "d4", "e01-one-two", "e02.old", "e09", "f01", "f02"]
# tabs-10 names nothing. By CommonMark 6.1 a code span ends at as many code marks as it began with, so the two in the middle are
# text, and each pair is one span such as e02``make test.
folder = project("proofs", {"intents.md": PAGE} | {f"{TESTS}{n}.wf": "ref: own\n" for n in names})


def links():
    return {i["id"]: sorted(i["tests"]) for i in ask(folder, "list")["intents"]}


same("mistakes", ask(folder, "check")["mistakes"], [])
wanted = {"tabs-1": ["d1", "d10", "d2", "d2c", "d3"], "tabs-2": ["e01", "e02"], "tabs-3": [], "tabs-4": ["e01", "e02", "f01", "f02"]}
wanted["tabs-10"] = []
same("tests of each intent", links(), wanted)
same("tests no intent names", sorted(t["name"] for t in ask(folder, "tests", "--unlinked")["tests"]), ["d4", "e09"])
tests = {t["name"]: (t["path"], sorted(t["intents"])) for t in ask(folder, "tests", "e02", "d2")["tests"]}
same("two tests by name", tests, {"e02": (f"{TESTS}e02.old.wf", ["tabs-2", "tabs-4"]), "d2": (f"{TESTS}d2-a-b.wf", ["tabs-1"])})
both = ask(folder, "tests", "e02", "e09", "--unlinked")["tests"]
same("names and a filter together", [t["name"] for t in both], ["e09"])

# A new file inside a range becomes proof, though nobody touched the page.
write(folder, {f"{TESTS}d25-new.wf": "ref: own\n"})
same("a new file in a range", links()["tabs-1"], ["d1", "d10", "d2", "d25", "d2c", "d3"])

# Broken links: a name, a path, both ends of a range, and a range that runs backwards.
BROKEN = PAGE + f"""| tabs-5 | Two names that are none. | x | `d98`, `e02`, `f2c9` |
| tabs-6 | A path that is none. | x | `{TESTS}gone.wf` |
| tabs-7 | A range without its end. | x | `d1` to `d99` |
| tabs-8 | A range without both. | x | `g1` to `g9` |
| tabs-9 | A range backwards. | x | `d3` to `d1` |
"""
write(folder, {"intents.md": BROKEN})
wanted = [line_of(BROKEN, f"| tabs-{n} ") for n in (5, 5, 6, 7, 8, 8, 9)]
mistakes = ask(folder, "check", exit=1)["mistakes"]
same("links to nothing", [(m["kind"], m["path"], m["line"]) for m in mistakes], [("unknown-test", "intents.md", n) for n in wanted])
found = links()
same("a good name beside a bad one is a link, a bad one is none", [found[f"tabs-{n}"] for n in (5, 6, 8)], [["e02"], [], []])
unproved = [i["id"] for i in ask(folder, "list", "--unproved")["intents"]]
same("a link to nothing proves nothing", {"tabs-3", "tabs-6", "tabs-8"} <= set(unproved) and "tabs-5" not in unproved, True)

# Two files with one name. The later path is the mistake, the first is the test. A dash sorts before a dot.
write(folder, {"intents.md": PAGE, f"{TESTS}e01.wf": "ref: tmux\ntmuxcopy\n"})
mistakes = ask(folder, "check", exit=1)["mistakes"]
same("two files with one name", [(m["kind"], m["path"], m["line"]) for m in mistakes], [("double-test", f"{TESTS}e01.wf", 1)])
tests = [(t["path"], t["claims"]) for t in ask(folder, "tests", "e01")["tests"]]
same("the first file is the test", tests, [(f"{TESTS}e01-one-two.wf", "own")])
write(folder, {"intents.md": PAGE + "| tabs-1 | Again. | x | None. |\n"})
mistakes = ask(folder, "check", exit=1)["mistakes"]
same("mistakes go by path, then line", [m["kind"] for m in mistakes], ["double-id", "double-test"])
(folder / TESTS / "e01.wf").unlink()
write(folder, {"intents.md": PAGE})
same("mistakes after all is mended", ask(folder, "check")["mistakes"], [])
finish()
