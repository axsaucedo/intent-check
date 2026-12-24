# ref: own
# README, "Tables" and "Mistakes": what is an intent, what is only text, and each mistake at its line.
from helpers import HEAD, ask, counts_first, finish, line_of, project, run, same, write

ROWS = r"""| tabs-1 | Open a tab \| a window. | `C-\` or `a \| b` | None. |
| tabs-2 | First of two. | x | None. |
| tabs-2 | Second of two. | x | None. |
| tabs-2 | Third of two. | x | None. |
| Tabs-3 | A capital. | x | None. |
| tabs-04 | A zero in front. | x | None. |
|  | No id. | x | None. |
| tabs-5 | Three cells. | None. |
| tabs-6 | Five cells, by a bare | pipe. | x | None. |
| tabs-7 |   Spaces to spare. | x | None. |
| tabs-8 |  |  |  |
"""
BAD = f"""# Project

| Name | Value |
|---|---|
| tabs-90 | A table of something else. |

## Tabs and panes

```sh
# install
```

{HEAD}{ROWS}
### The deep one

{HEAD}| deep-1 | Stand under a deeper heading. | x | None. |

````markdown
```
{HEAD}| fence-1 | In a fence with a shorter fence in it. | x |
```
````

~~~
{HEAD}| fence-2 | In the other fence. |
~~~

| ID | Misspelled head | How | Proof |
|---|---|---|---|
| lost-1 | Hidden by its head. | x | `d99` |

| Head without an id | How | Proof |
|---|---|---|
| Hidden too. | x | None. |

| Id | Other last heads | Proof | How |
|---|---|---|---|
| other-1 | Only text. | None. | x |
"""
folder = project("tables", {"intents.md": BAD})
wanted = sorted([
    (line_of(BAD, "Second of two"), "double-id"), (line_of(BAD, "Third of two"), "double-id"),
    (line_of(BAD, "A capital"), "bad-id"), (line_of(BAD, "A zero in front"), "bad-id"), (line_of(BAD, "No id."), "bad-id"),
    (line_of(BAD, "Three cells"), "bad-row"), (line_of(BAD, "Five cells"), "bad-row"), (line_of(BAD, "Spaces to spare"), "bad-row"),
    *[(line_of(BAD, "tabs-8"), "missing-field")] * 3,
    (line_of(BAD, "Misspelled head"), "bad-row"), (line_of(BAD, "Head without an id"), "bad-row"),
])
mistakes = ask(folder, "check", exit=1)["mistakes"]
same("mistakes", sorted((m["line"], m["kind"]) for m in mistakes), wanted)
same("mistakes come in the order of their lines", [m["line"] for m in mistakes], sorted(m["line"] for m in mistakes))
same("mistakes are in the page", {m["path"] for m in mistakes}, {"intents.md"})
said = run(folder, "check")
same("check for a person: exit", said.returncode, 1)
counts_first("check", said, 0, 0, 10)
for m in mistakes:
    text = f"intents.md:{m['line']}: {m['kind']}: {m['message']}"
    same(f"check for a person says {text!r}", text in said.stdout.split("\n"), True)

# Every row with four cells is an intent, also a bad one. The others are not.
intents = ask(folder, "list")["intents"]
ids = ["tabs-1", "tabs-2", "tabs-2", "tabs-2", "Tabs-3", "tabs-04", "", "tabs-7", "tabs-8", "deep-1"]
same("rows that are intents", [i["id"] for i in intents], ids)
first, last = intents[0], intents[-1]
same("an escaped pipe is a pipe, another backslash stays", (first["what"], first["how"]), ("Open a tab | a window.", r"`C-\` or `a | b`"))
same("the section is the heading, not a line in a fence", (first["section"], last["section"]), ("Tabs and panes", "The deep one"))
same("line of an intent", (first["line"], last["line"]), (line_of(BAD, "tabs-1"), line_of(BAD, "deep-1")))

# Nothing rewrites a broken row in silence. The tool may refuse to add here, but it may not touch the row.
run(folder, "add", "--section", "The deep one", "--what", "One more.", "--how", "x")
same("add leaves the broken rows alone", ROWS in (folder / "intents.md").read_text(), True)

# Somebody mends the page. Now all is well and it prints back.
mended = BAD
for old, new in {
    "| tabs-2 | Second": "| tabs-12 | Second", "| tabs-2 | Third": "| tabs-13 | Third", "Tabs-3": "tabs-3", "tabs-04": "tabs-4",
    "|  | No id. |": "| tabs-14 | No id. |", "| Three cells. |": "| Three cells. | x |", "by a bare | pipe": r"by a bare \| pipe",
    "|   Spaces": "| Spaces", "| tabs-8 |  |  |  |": "| tabs-8 | Full. | x | None. |", "| ID |": "| Id |", "`d99`": "None.",
    "| Head without an id |": "| Id | Head without an id |", "|---|---|---|\n| Hidden too.": "|---|---|---|---|\n| lost-2 | Hidden too.",
}.items():
    assert mended.count(old) == 1, f"the check itself is wrong: {old!r}"
    mended = mended.replace(old, new)
write(folder, {"intents.md": mended})
same("mistakes after the page is mended", ask(folder, "check")["mistakes"], [])
same("check for a person: exit after the page is mended", run(folder, "check").returncode, 0)
same("intents after the page is mended", ask(folder)["summary"]["intents"], 14)
same("print gives the page back", run(folder, "print").stdout, mended)

# Written out by hand: the ids, their head and one separator go. A fence and other tables stay.
small = {
    "with": f"# P\n\n{HEAD}| a-1 | One \\| two. | x | None. |\n\n```\n{HEAD}```\n\n| Id | V |\n|---|---|\n| a-2 | b |\n",
    "plain": "# P\n\n| What you can do, and why | How | Proof |\n|---|---|---|\n| One \\| two. | x | None. |\n\n"
             f"```\n{HEAD}```\n\n| Id | V |\n|---|---|\n| a-2 | b |\n",
}
write(folder, {"intents.md": small["with"]})
same("print --plain", run(folder, "print", "--plain").stdout, small["plain"])
# A page may end without a line end.
write(folder, {"intents.md": small["with"].rstrip("\n")})
same("print of a page without a last line end", run(folder, "print").stdout, small["with"].rstrip("\n"))
finish()
