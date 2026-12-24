# ref: own
# README, "load" and "Ids": a page without ids gets them once, in a file of its own, and no other file is lost.
from helpers import ask, finish, project, refused, run, same, write

THREE = "| What you can do | How | Proof |\n|---|---|---|\n"
SOURCE = f"""# A page

## A tab

{THREE}| Open \\| close. | x | `d01` |
| Leave. | x | `d99` |

## The tab again

{THREE}| Come back. | x | None. |

| Name | Value |
|---|---|
| no | intent |

## An Editor, or two

Some words.

{THREE}| Edit. | x | None. |
"""
folder = project("load", {"old/features.md": SOURCE, "tests/workflows/d01.wf": "ref: own\n"})
page, source = folder / "intents.md", folder / "old/features.md"
refused("list before there is a page", run(folder, "list"))
refused("load of a file that does not exist", run(folder, "load", "old/gone.md"))
same("no page yet", page.exists(), False)

answer = ask(folder, "load", "old/features.md")
same("load says what it did", (answer["page"], answer["added"]), ("intents.md", 4))
wanted = SOURCE.replace("| What you can do |", "| Id | What you can do |").replace("|---|---|---|", "|---|---|---|---|")
for id, text in {"tab-1": "| Open", "tab-2": "| Leave", "tab-3": "| Come", "editor-1": "| Edit."}.items():
    wanted = wanted.replace(text, f"| {id} {text}")
same("the page", page.read_text(), wanted)
same("the source is as it was", source.read_text(), SOURCE)
same("print --plain gives the source back", run(folder, "print", "--plain").stdout, SOURCE)
same("a broken link does not stop a load, check finds it", [m["kind"] for m in ask(folder, "check", exit=1)["mistakes"]], ["unknown-test"])

# The page has work in it now. A second load may not wipe it.
new = ask(folder, "add", "--section", "The tab again", "--what", "Work of a day.", "--how", "x")["intent"]["id"]
same("add goes on after the loaded ids", new, "tab-4")
before = page.read_text()
refused("load over another file", run(folder, "load", "old/features.md"))
same("the page after a refused load", page.read_text(), before)

# A page may also be loaded into itself.
page.write_text(SOURCE)
same("load in place", ask(folder, "load", "intents.md")["added"], 4)
same("the page after a load in place", page.read_text(), wanted)
# A page that has ids already. The README does not say whether that is refused, but no id and no word may change.
WITH = wanted.replace("tab-2 ", "tab-9 ")
for what, source_page in {"in place": page, "from another file": folder / "old/with-ids.md"}.items():
    page.unlink()
    source_page.write_text(WITH)
    done = run(folder, "load", source_page.relative_to(folder))
    same(f"load of a page with ids, {what}: exit", done.returncode in (0, 2), True)
    if done.returncode == 0:
        same(f"load of a page with ids, {what}: the page", page.read_text(), WITH)
    else:
        refused(f"load of a page with ids, {what}", done)
        same(f"load of a page with ids, {what}: nothing written", page.exists(), source_page == page)
    same(f"load of a page with ids, {what}: the source", source_page.read_text(), WITH)
    write(folder, {"intents.md": WITH})
finish()
