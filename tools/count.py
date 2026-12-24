"""Count the run's commits by what they change. A commit that changes two kinds counts for the first."""
import subprocess
from collections import Counter

KINDS = {
    "product": ("intents/", "schema.json", "pyproject.toml"),
    "checks": ("tests/", "holdout/", "tools/", "Makefile"),
}
log = subprocess.run(["git", "log", "--no-merges", "--format=%x00", "--name-only"], capture_output=True, text=True, check=True)
count = Counter()
for commit in log.stdout.split("\0")[1:]:
    files = commit.split()
    count[next((k for k, places in KINDS.items() if any(f.startswith(places) for f in files)), "records")] += 1
for kind in ("product", "checks", "records"):
    print(f"{kind:8} {count[kind]}")
