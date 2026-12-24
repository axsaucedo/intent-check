# ref: own
# README, "Commands" and "Set up": exit codes, and what the tool says when it cannot do what it is asked.
import json

from helpers import HEAD, TOML, ask, counts_first, finish, project, refused, run, same, write

PAGE = f"## Tabs\n\n{HEAD}| tabs-1 | Open. | x | `d01` |\n| tabs-2 | Close. | x | None. |\n"
folder = project("refusals", {"intents.md": PAGE, "tests/workflows/d01.wf": "ref: tmux\ntmuxcopy\n", "src/deep/x.txt": ""})

# An intent that nothing proves is not a mistake, and listing it is not a failure.
for args in ((), ("check",), ("list",), ("list", "--unproved"), ("tests",), ("tests", "--unlinked"), ("print",), ("print", "--plain")):
    done = run(folder, *args)
    same(f"intents {' '.join(args)}: exit and stderr", (done.returncode, done.stderr), (0, ""))
    if "print" not in args:
        counts_first(f"intents {' '.join(args)}", done, 1, 0, 1)
said = run(folder, "list", "--unproved").stdout
same("list for a person", ("tabs-1" in said, "tabs-2" in said), (False, True))
same("ids and a filter together", [i["id"] for i in ask(folder, "list", "tabs-1", "tabs-2", "--unproved")["intents"]], ["tabs-2"])
same("an id the filter drops is no error", ask(folder, "list", "tabs-1", "--unproved")["intents"], [])

# From a folder below, with paths still seen from the folder of intents.toml.
below = folder / "src/deep"
same("asked from a folder below", ask(below, "list"), ask(folder, "list"))
write(folder, {"intents.md": PAGE.replace("d01", "d09")})
same("path of a mistake, asked from a folder below", [m["path"] for m in ask(below, "check", exit=1)["mistakes"]], ["intents.md"])
same("a mistake fails check alone", [run(folder, *args).returncode for args in ((), ("list",), ("tests",))], [0, 0, 0])
write(folder, {"intents.md": PAGE})

for args in (("list", "tabs-9"), ("list", "tabs-1", "nope"), ("tests", "d09"), ("nonsense",), ("list", "--nonsense")):
    refused(f"intents {' '.join(args)}", run(folder, *args))
refused("an error with --json", run(folder, "list", "tabs-9", "--json"))
for what, toml in {
    "an empty marker": TOML.replace('"tmuxcopy"', '""'),
    "a broken intents.toml": TOML + "[[[\n",
    "a page that does not exist": TOML.replace("intents.md", "gone.md"),
}.items():
    write(folder, {"intents.toml": toml})
    refused(what, run(folder, "list"))
write(folder, {"intents.toml": TOML})
same("after all that the page is as it was", json.loads(run(folder, "print", "--json").stdout)["page"], PAGE)
finish()
