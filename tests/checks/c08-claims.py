# ref: own
# ADR-002 and README, "Claims": what a test claims, whether something is behind it, and what that makes of an intent.
from helpers import HEAD, TESTS, ask, counts_first, finish, project, run, same, write

# name: (file, claims, backed, the text after ref:)
CASES = {
    "p01": ("ref: program tmux\ntmuxcopy T 5\n", "program", True, "program tmux"),
    "p02": ("ref: tmux\nkeys a\nx=$(tmuxcopy T)\n", "program", True, "tmux"),
    "p03": ("# Why.\n  # ref: program tmux\ntmuxcopy T\n", "program", True, "program tmux"),
    "p04": ("// ref: program tmux\ntmuxcopy T\n", "program", True, "program tmux"),
    "p05": ("ref: program tmux\nexpect tmux=1\n", "program", False, "program tmux"),
    "p06": ("ref: program tmux\n# tmuxcopy T\n  // tmuxcopy T\n", "program", False, "program tmux"),
    "p07": ("ref: program redis\nredis ping\n", "program", False, "program redis"),
    "p08": ("open href: own\nsee ref: own\nref: tmux\nref: own\ntmuxcopy T\n", "program", True, "tmux"),
    "r01": ("ref: recording data/log.txt\ncat data/log.txt\n", "recording", True, "recording data/log.txt"),
    "r02": ("ref: recording data/log.txt\nopen(HERE / 'log.txt')\n", "recording", True, "recording data/log.txt"),
    "r03": ("ref: recording data/log.txt\n# log.txt\nexpect a\n", "recording", False, "recording data/log.txt"),
    "r04": ("ref: recording data/gone.txt\ncat data/gone.txt\n", "recording", False, "recording data/gone.txt"),
    "r05": ("ref: recording data\ncat data\n", "recording", False, "recording data"),
    "s01": ("ref: spec https://example.org/spec section 4\n", "spec", True, "spec https://example.org/spec section 4"),
    "s02": ("ref: spec https://example.org/spec\n", "spec", False, "spec https://example.org/spec"),
    "s03": ("ref: spec the book, section 4\n", "spec", False, "spec the book, section 4"),
    "w01": ('ref: owner 2026-12-24 "floating is the one"\n', "owner", False, 'owner 2026-12-24 "floating is the one"'),
    "w02": ("ref: the owner, who saw tmuxcopy\ntmuxcopy\n", "owner", False, "the owner, who saw tmuxcopy"),
    "o01": ("ref: own\ntmuxcopy T\n", "own", True, "own"),
    "n01": ("tmuxcopy T\n", "none", False, None),
    "u01": ("ref: redis\nredis\n", "unclear", False, "redis"),
    "u02": ("ref: the real tmux, seen once\ntmuxcopy T\n", "unclear", False, "the real tmux, seen once"),
}
OUTSIDE = {"p01", "p02", "p03", "p04", "p08", "r01", "r02", "s01"}
PAGE = f"""## Things

{HEAD}| things-1 | Outside, by one of three. | x | `o01`, `r01`, `n01` |
| things-2 | Claims with nothing behind them. | x | `p05`, `r04`, `s02` |
| things-3 | The owner's word. Real: tmux. | x | `w01`. Real: tmux. You: works. |
| things-4 | The agent's own. | x | `o01` |
| things-5 | Words are no proof. | x | Real: tmux. You: works. |
| things-6 | Nothing. | x | None. |
"""
folder = project("claims", {"intents.md": PAGE, "data/log.txt": "recorded\n"} | {f"{TESTS}{n}-x.wf": c[0] for n, c in CASES.items()})
tests = {t["name"]: t for t in ask(folder, "tests")["tests"]}
same("all tests are there", tests.keys(), CASES.keys())
for name, (_, claims, backed, claim) in CASES.items():
    t = tests.get(name, {})
    got = {k: t.get(k) for k in ("claims", "backed", "ref", "verdict")}
    same(f"test {name}", got, {"claims": claims, "backed": backed, "ref": claim, "verdict": "outside" if name in OUTSIDE else "own"})
unbacked = {t["name"] for t in ask(folder, "tests", "--unbacked")["tests"]}
same("tests --unbacked", unbacked, {n for n, c in CASES.items() if not c[2]})


def proved_by():
    return [i["proved_by"] for i in ask(folder, "list")["intents"]]


same("who proved each intent", proved_by(), ["outside", "own", "own", "own", "nothing", "nothing"])
report = ask(folder)
same("the counts", report["summary"], {"intents": 6, "outside": 1, "own": 3, "nothing": 2})
wanted = {}
for _, claims, backed, _ in CASES.values():
    tried, behind = wanted.get(claims, (0, 0))
    wanted[claims] = (tried + 1, behind + backed)
same("tests by claim", {k: (n["tests"], n["backed"]) for k, n in report["claims"].items() if n["tests"]}, wanted)
for args in ((), ("list",), ("tests",), ("check",), ("list", "--own")):
    counts_first(f"intents {' '.join(args)}", run(folder, *args), 1, 3, 2)
same("list --own", [i["id"] for i in ask(folder, "list", "--own")["intents"]], ["things-2", "things-3", "things-4"])
same("list --own --unproved is empty", ask(folder, "list", "--own", "--unproved")["intents"], [])
said = run(folder, "tests", "p05").stdout
same("a person sees the claim beside the verdict", "tmux" in said and "own" in said.split("\n", 1)[-1], True)

# The recording goes, and what it proved is the agent's own again. Then somebody lets another test ask tmux.
(folder / "data/log.txt").unlink()
same("after the recording is gone", proved_by()[0], "own")
write(folder, {f"{TESTS}o01-x.wf": "ref: tmux\ntmuxcopy T\n"})
same("after a test asks tmux", proved_by(), ["outside", "own", "own", "outside", "nothing", "nothing"])
finish()
