# ref: own
# Feature 1 and README, "Ids": an added intent stands in its table, and an id is never given twice, also not after its row is gone.
from helpers import HEAD, TOML, ask, finish, git, project, refused, run, same, write

PAGE = f"""# Project

## Tabs and panes

{HEAD}| tabs-1 | Open a tab. | x | `d01` |
| tabs-2 | Close a tab. | x | None. |

Text after the table stays.

## The palette, and more

{HEAD}
## A plain section

Only words here.

## Old names

{HEAD}| tabs-7 | An old word lives on. | x | None. |
"""
# The page is in a folder of its own, so its path in git and its path here differ.
folder = project("add", {"docs/intents.md": PAGE, "tests/workflows/d01.wf": "ref: own\n"}, TOML.replace("intents.md", "docs/intents.md"))
page = folder / "docs/intents.md"


def add(section, *more, what="Do it.", at=folder):
    return ask(at, "add", "--section", section, "--what", what, "--how", "`x`", *more)["intent"]


git(folder, "init")
first = add("Tabs and panes", "--proof", "`d01`", what="Copy a | b.")
same("the number is one above the highest in the page", first["id"], "tabs-8")
shown = [first[k] for k in ("what", "how", "proof", "tests", "section")]
same("what was added", shown, ["Copy a | b.", "`x`", "`d01`", ["d01"], "Tabs and panes"])
after = PAGE.replace("Close a tab. | x | None. |\n", "Close a tab. | x | None. |\n| tabs-8 | Copy a \\| b. | `x` | `d01` |\n")
same("the row stands at the end of its table and nothing else changed", page.read_text(), after)
same("list shows it as add did", ask(folder, "list", "tabs-8")["intents"], [first])
second = add("The palette, and more")
same("an empty table takes the first word of its heading", (second["id"], second["proof"]), ("palette-1", "None."))
said = run(folder, "add", "--section", "Old names", "--what", "For a person.", "--how", "x")
same("a table goes on with the word of its last id", (said.returncode, "tabs-9" in said.stdout.split("\n", 1)[-1]), (0, True))
same("mistakes", ask(folder, "check")["mistakes"], [])
same("print gives the page back", run(folder, "print").stdout, page.read_text())

# The highest ids are committed and then deleted, in a commit and by hand. Neither number comes back.
git(folder, "add", ".")
git(folder, "commit", "-m", "with tabs-9")
write(folder, {"docs/intents.md": PAGE})
git(folder, "commit", "-am", "without")
same("an id deleted in a commit is not given again", add("Tabs and panes")["id"], "tabs-10")
third = add("The palette, and more", at=folder / "docs")
same("nor is one whose table is empty again, asked from a folder below", third["id"], "palette-2")
git(folder, "commit", "-am", "with tabs-10")
write(folder, {"docs/intents.md": PAGE})
same("an id deleted by hand is not given again", add("Old names")["id"], "tabs-11")

# What cannot be carried out leaves the page as it is.
before = page.read_bytes()
refused("a section that does not exist", run(folder, "add", "--section", "Nowhere", "--what", "x", "--how", "x"))
refused("a section without a table", run(folder, "add", "--section", "A plain section", "--what", "x", "--how", "x"))
refused("no text", run(folder, "add", "--section", "Old names", "--how", "x"))
same("the page after the refusals", page.read_bytes(), before)
# A cell is one line. Refused or folded into one, but never a broken table.
run(folder, "add", "--section", "Old names", "--what", "One line.\nAnd another.", "--how", "x")
same("the page after a text of two lines", ask(folder, "check")["mistakes"], [])
same("and its rows", len(ask(folder, "list")["intents"]) in (4, 5), True)
finish()
