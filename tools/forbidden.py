"""Fail when the tool names something FORBIDDEN.md lists, or has any dependency at all."""
import re
import sys
import tomllib
from pathlib import Path

names = re.findall(r"^- (\S+)$", Path("FORBIDDEN.md").read_text(), re.M)
assert names, "FORBIDDEN.md lists nothing"
found = [f"pyproject.toml: dependency {d}" for d in tomllib.loads(Path("pyproject.toml").read_text())["project"]["dependencies"]]
for path in Path("intents").rglob("*.py"):
    for number, line in enumerate(path.read_text().splitlines(), 1):
        found += [f"{path}:{number}: {n}" for n in names if re.sub("[-_]", "", n) in re.sub("[-_]", "", line.lower())]
print("\n".join(found) or "no forbidden dependency")
sys.exit(bool(found))
