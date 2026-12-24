"""Show every screen of the tool, one after the other, on a small made-up project. For the owner to judge."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests/checks")]
from terminal import small_project, tell  # noqa: E402

from intents.look import neon, paint  # noqa: E402


def show(folder, *args):
    line = [(" $ ", "line"), ("intents " + subprocess.list2cmdline(args), "text")]
    print(paint(line) if neon() else "".join(text for text, _ in line), flush=True)
    return subprocess.run([sys.executable, "-m", "intents.cli", *args], cwd=folder).returncode, "", ""


folder = small_project("look")
show(folder, "--help")
tell(folder, show)
