# ref: own
# Git only keeps the older tool here. The answer is what our own tool said before, so it shows that nothing changed.
# A script beside the person reads what the tool prints. Git still has the tool from before the look, and that one says what plain is.
import io
import os
import re
import shutil
import subprocess
import sys
import tarfile

from common import HEAD, ROOT, Project, done, expect
from terminal import terminal

# The last commit without a look. When plain output changes on purpose, this moves on to the commit that changes it.
BEFORE = "bddd30d"
packed = subprocess.run(["git", "-C", str(ROOT), "archive", "--format=tar", "--prefix=intents/", f"{BEFORE}:intents"], capture_output=True)
packed.check_returncode()

LOUD = "# ref: own\ni=0\nwhile [ $i -lt 300 ]; do echo \"talk $i\"; i=$((i+1)); done\nprintf 'half a line'\n"
p = Project()
p.write("intents.md", "# Shop\n\nText with a tab\there.  \n\n## Shop\n\n" + HEAD
        + "| shop-1 | Open the door, 開門 🙂, to let people in. | `open` | `t01` |\n"
        "| shop-2 | Sell bread, to live. | `sell` | `t02` |\n| shop-3 | Sell hope. | `hope` | `t09` |\n")
p.write("tests/t01-door.sh", LOUD)
p.write("tests/t02-bread.sh", "# ref: own\necho burnt\nexit 3\n")
p.commit("feat: a shop 開門\n\nIntent: shop-1")
old = p.dir / "old"
with tarfile.open(fileobj=io.BytesIO(packed.stdout)) as tar:
    tar.extractall(old, filter="data")


def same(text):
    # How long a test took and when it passed differ between two runs. On a terminal the kernel makes each line end \r\n.
    text = re.sub(r"\d+(\.\d+)? s\b|(?<=\"seconds\": )[\d.e-]+", "N", text.replace("\r\n", "\n"))
    return re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", "TIME", text)


asks = [(), ("check",), ("list",), ("list", "shop-1", "--own"), ("tests",), ("commits", "HEAD"),
        ("finding", "nobody opens the door for people"), ("print",), ("print", "--plain"), ("looked", "shop-1"),
        ("prove", "shop-2"), ("prove", "shop-1"), ("list", "shop-9")]
for ask in asks:
    before = p.run(*ask, PYTHONPATH=str(old))
    # ADR-003: "only when standard output is a terminal ... In every other case the output is plain, byte for byte as before".
    piped = p.run(*ask)
    expect(f"{ask} in a pipe is as before", (piped.returncode, same(piped.out), same(piped.err)),
           (before.returncode, same(before.out), same(before.err)))
    # Standard output goes to a file and the person sees standard error. That terminal is no reason for a look.
    ran = terminal(p, *ask, out="file")
    expect(f"{ask} > file is as before", (ran.code, same(ran.out)), (before.returncode, same(before.out)))
    expect(f"{ask} > file shows standard error as before", same(ran.raw), same(before.err))
    # ADR-003: "NO_COLOR is not set and TERM is not dumb". no-color.org: "regardless of its value".
    for more in ({"NO_COLOR": "1"}, {"NO_COLOR": "0"}, {"TERM": "dumb"}):
        ran = terminal(p, *ask, err="file", **more)
        expect(f"{ask} on a terminal with {more} is as before", (ran.code, same(ran.raw), same(ran.err)),
               (before.returncode, same(before.out), same(before.err)))
    # ADR-003: "--json is not given".
    json = p.run(*ask, "--json", PYTHONPATH=str(old))
    ran = terminal(p, *ask, "--json", err="file")
    expect(f"{ask} --json on a terminal is as before", (ran.code, same(ran.raw)), (json.returncode, same(json.out)))

# A person looks at the first line only, and the reader is gone while the tool still prints. README: it exits with 0, 1 or 2, and says
# why in one line. The shell's own answer for a closed pipe (141, killed by SIGPIPE) is as good.
shutil.copy(ROOT / "tests/real/adrs/features.md", p.dir / "big.md")
p.change('"intents.md"', '"new.md"', "intents.toml")
expect("the big page is loaded", p.run("load", "big.md").returncode, 0)
p.write("new.md", p.read("new.md") * 8)
for ask in ("list", "print", "check"):
    command = '{ "$0" -m intents.cli "$1"; echo "$?" > code; } 2> err | /usr/bin/head -n 1'
    env = os.environ | {"PYTHONPATH": str(ROOT)}
    ran = subprocess.run(["/bin/sh", "-c", command, sys.executable, ask], cwd=p.dir, env=env, capture_output=True)
    expect(f"{ask} | head -n 1 gives a line", ran.stdout.count(b"\n"), 1)
    expect(f"{ask} | head -n 1 ends with an exit code we know", p.read("code").strip() in ("0", "1", "2", "141"), True)
    expect(f"{ask} | head -n 1 makes no noise: {p.read('err')[-300:]}", p.read("err").count("\n") < 2, True)
done()
