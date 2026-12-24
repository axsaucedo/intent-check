"""Check many projects in one Doorstop process, without a git process per file.

Usage: DOORSTOP_VENV/bin/python batch.py SCRATCH_DIR
Every project has the same ids and other mistakes, so a cache shared between projects would show.
"""

import shutil
import sys
from pathlib import Path

import doorstop
from doorstop import settings

settings.ADDREMOVE_FILES = False  # else one "git add" process per written file
settings.CHECK_LEVELS = False  # what -L does on the command line

scratch = Path(sys.argv[1]).absolute()
shutil.rmtree(scratch, ignore_errors=True)


def write(root, folder, uid, text, link=None):
    links = f"links:\n- {link}\n" if link else "links: []\n"
    (root / folder / f"{uid}.yml").write_text(f"{links}text: |\n  {text}\n")


def findings(root):
    return sorted(str(issue) for issue in doorstop.build(cwd=str(root), root=str(root)).get_issues())


wrong = 0
for n in range(20):
    root = scratch / str(n)
    (root / ".git").mkdir(parents=True)  # enough for Doorstop to see a root, no git process needed
    for folder, prefix, parent in (("intents", "INT", ""), ("tests", "TST", "  parent: INT\n")):
        (root / folder).mkdir()
        (root / folder / ".doorstop.yml").write_text(f"settings:\n  digits: 3\n{parent}  prefix: {prefix}\n  sep: '-'\n")
    write(root, "intents", "INT-1", f"Intent of project {n}.")
    write(root, "tests", "TST-1", "Test.", "INT-1")
    write(root, "tests", "TST-2", "Test.", f"INT-{n + 100}" if n % 2 else None)
    mistake = f"TST: TST-2: linked to unknown item: INT-{n + 100}" if n % 2 else "TST: TST-2: no links to parent document: INT"
    first = findings(root)
    write_back = root / "intents/INT-1.yml"
    write_back.write_text(write_back.read_text().replace("Intent of", "Changed intent of"))
    second = findings(root)
    good = first == [mistake] and second == sorted(
        [mistake, "INT: INT-1: unreviewed changes", "TST: TST-1: suspect link: INT-1"]
    )
    wrong += not good
    if not good:
        print(n, first, second)
print(f"20 projects, two checks each, one process: {wrong} wrong")
sys.exit(1 if wrong else 0)
