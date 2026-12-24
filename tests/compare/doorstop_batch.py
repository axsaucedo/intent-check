# Check many small projects in one Doorstop process. A program of its own: Doorstop may only be run beside the checks.
#     python doorstop_batch.py PROJECTS.json SCRATCH_DIR
# A project is {"up": {number: text}, "down": {number: [numbers of up]}}. Prints for each its number of items and its findings.
# It may have "steps", done one after the other: {"up": {number: new text}, "down": {number: new text}, "look": [numbers]}.
# To look is to review the item above and to clear the links of the one below with the same number. "later" has the findings after each.
import json
import shutil
import sys
from pathlib import Path

import doorstop
import yaml
from doorstop import settings

settings.ADDREMOVE_FILES = False  # else one "git add" process for each file
settings.CHECK_LEVELS = False  # a level is print order, which our data does not have

scratch = Path(sys.argv[2]).absolute()
shutil.rmtree(scratch, ignore_errors=True)
answers = []
for n, project in enumerate(json.loads(Path(sys.argv[1]).read_text())):
    root = scratch / str(n)
    (root / ".git").mkdir(parents=True)  # enough for Doorstop to see a root
    for prefix, parent in (("UP", ""), ("DOWN", "  parent: UP\n")):
        (root / prefix).mkdir()
        (root / prefix / ".doorstop.yml").write_text(f"settings:\n  digits: 1\n{parent}  prefix: {prefix}\n  sep: '-'\n")
    for number, text in project["up"].items():
        (root / f"UP/UP-{number}.yml").write_text(f"links: []\ntext: {json.dumps(text)}\n")
    for number, links in project["down"].items():
        listed = "links:\n" + "".join(f"- UP-{link}\n" for link in links) if links else "links: []\n"
        (root / f"DOWN/DOWN-{number}.yml").write_text(f"{listed}text: 'A fixed sentence.'\n")
    tree = doorstop.build(cwd=str(root), root=str(root))
    items = sum(len(list(document)) for document in tree)
    issues = [str(issue) for issue in tree.get_issues()]
    later = []
    for step in project.get("steps", []):
        for side in ("UP", "DOWN"):
            for number, text in step[side.lower()].items():
                path = root / side / f"{side}-{number}.yml"
                # Only the text changes. The stamps that the run before has stored stay.
                path.write_text(yaml.safe_dump(yaml.safe_load(path.read_text(encoding="utf-8")) | {"text": text}), encoding="utf-8")
        tree = doorstop.build(cwd=str(root), root=str(root))
        for number in step["look"]:
            tree.find_item(f"UP-{number}").review()
            tree.find_item(f"DOWN-{number}").clear()
        later.append([str(issue) for issue in doorstop.build(cwd=str(root), root=str(root)).get_issues()])
    answers.append({"items": items, "issues": issues, "later": later})
json.dump(answers, sys.stdout)
