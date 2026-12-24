# ref: spec https://json-schema.org/draft/2020-12/json-schema-validation section 6, and section 10 of its core part
# Feature 12: every answer of phase 1 is one JSON object as schema.json says. The jsonschema package applies the specification.
import json

from helpers import HEAD, ROOT, ask, finish, git, project, run, same, write
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

schema = json.loads((ROOT / "schema.json").read_text())
Draft202012Validator.check_schema(schema)
answer_is_valid = Draft202012Validator(schema)

# One of everything an answer can hold: each mistake, each verdict, each claim.
page = f"""# Page

## Tabs

{HEAD}| tabs-1 | Copy `a \\| b`. | x | `d01`, `d02` |
| tabs-2 | Leave. | x | `d02` |
| tabs-2 | Leave again. | x | `d99` |
| nonsense | Nobody proves this. |  | None. |
| tabs-3 | Three cells. |
"""
steps = {
    "d01": "ref: own\n", "d01-again": "ref: tmux\ntmuxcopy T\n", "d02": "x\n", "d03": "ref: owner 2026-12-24 \"yes\"\n",
    "d04": "ref: somebody\n", "d05": "ref: recording gone.txt\n", "d06": "ref: spec https://example.org section 1\n", "d07": "ref: own\n",
}
folder = project("schema", {"intents.md": page, "plain.md": page} | {f"tests/workflows/{n}.wf": t for n, t in steps.items()})
git(folder, "init")
commands = {
    "report": [()],
    "check": [("check",)],
    "list": [("list",), ("list", "tabs-1"), ("list", "--unproved"), ("list", "--own")],
    "tests": [("tests",), ("tests", "d01"), ("tests", "--unlinked"), ("tests", "--unbacked")],
    "add": [("add", "--section", "Tabs", "--what", "Add a | b.", "--how", "x"),
            ("add", "--section", "Tabs", "--what", "Add another.", "--how", "x", "--proof", "`d07`")],
    "print": [("print",), ("print", "--plain")],
}


def valid(said, args, exit, command):
    done = run(folder, *args)
    same(f"{said}: exit", done.returncode, exit)
    try:
        answer = json.loads(done.stdout)
    except ValueError:
        same(f"{said}: is JSON", (done.stdout or done.stderr)[-300:], "one JSON object")
        return None
    # The whole schema judges. The part for this command only says what is wrong in words that help.
    part = next(p for p in schema["oneOf"] if p["properties"]["command"]["const"] == command)
    error = best_match(Draft202012Validator(part | {"$defs": schema["$defs"]}).iter_errors(answer))
    same(f"{said}: by the schema", (answer_is_valid.is_valid(answer), error and f"{error.json_path}: {error.message[:300]}"), (True, None))
    same(f"{said}: names its command", answer.get("command"), command)
    return answer


for command, calls in commands.items():
    if command == "add":
        # Whether a page with a broken row can be added to is left open, so it is mended first.
        kinds = {m["kind"] for m in ask(folder, "check", exit=1)["mistakes"]}
        same("kinds of mistakes that went through the schema", kinds, set(schema["$defs"]["mistake"]["properties"]["kind"]["enum"]))
        write(folder, {"intents.md": page.replace("| tabs-3 | Three cells. |\n", "")})
    for args in calls:
        exit = 1 if command == "check" else 0
        for placed in ((*args, "--json"), ("--json", *args)):
            answer = valid(f"intents {' '.join(placed)}", placed, exit, command)
            # An empty list would be valid without saying anything.
            if answer and command in ("list", "tests"):
                same(f"intents {' '.join(placed)}: is not empty", bool(answer["intents" if command == "list" else "tests"]), True)

claims = {t["claims"] for t in ask(folder, "tests")["tests"]}
same("claims that went through the schema", claims, set(schema["$defs"]["test"]["properties"]["claims"]["enum"]))
same("print --json holds the page", ask(folder, "print")["page"] == run(folder, "print").stdout, True)

(folder / "intents.toml").write_text((folder / "intents.toml").read_text().replace("intents.md", "loaded.md"))
(folder / "plain.md").write_text("## Tabs\n\n| What | How | Proof |\n|---|---|---|\n| Leave. | x | None. |\n")
valid("intents load plain.md --json", ("load", "plain.md", "--json"), 0, "load")
(folder / "loaded.md").unlink()
valid("intents --json load plain.md", ("--json", "load", "plain.md"), 0, "load")
finish()
