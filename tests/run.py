"""Run the checks, one after the other, and count them by where the expected answer comes from.

Each check is a program of its own: exit 0 is a pass. A name such as c01 runs only that one.
"""
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
wanted = sys.argv[1:]
paths = [p for folder in ("tests/checks", "holdout") for p in sorted((ROOT / folder).glob("*.py")) if re.match(r"[a-z]\d+-", p.name)]
if wanted:
    paths = [p for p in paths if p.name.split("-")[0] in wanted]
sources, failed = Counter(), []
for path in paths:
    # Counted here and not with the tool: a runner that asks the tool about itself could not show it broken.
    ref = re.search(r"^\W*ref: *(\w+)", path.read_text(), re.M)
    source = ref[1] if ref else "none"
    start = time.time()
    done = subprocess.run([sys.executable, path], cwd=ROOT, capture_output=True, text=True)
    ok = done.returncode == 0
    sources[source, ok] += 1
    print(f"{'ok  ' if ok else 'FAIL'} {path.stem} ({source}, {time.time() - start:.1f} s)", flush=True)
    if not ok:
        failed.append(path.stem)
        print("     " + (done.stdout + done.stderr).strip()[-1500:].replace("\n", "\n     "))
print(f"{len(paths) - len(failed)} of {len(paths)} checks pass. Where the expected answer comes from:")
for source in sorted({s for s, _ in sources}):
    print(f"  {source:10} {sources[source, True]} pass, {sources[source, False]} fail")
sys.exit(bool(failed) or not paths)
