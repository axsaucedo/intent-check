# What every check shares: a throwaway project, the real program run from outside, and a list of what differs.
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TESTS = "tests/workflows/"
TOML = '''page = "intents.md"
tests = "tests/workflows/*.wf"
run = "true {name}"

[programs]
tmux = "tmuxcopy"
'''
HEAD = "| Id | What you can do, and why | How | Proof |\n|---|---|---|---|\n"
# The machine is shared and slow at times, so this only stops a program that hangs.
PATIENCE = 180
# The owner's own git settings, such as signing, must not reach a throwaway repository.
# The clock is set far from UTC, or a time in the local zone would look right on a machine that is in UTC.
ENV = os.environ | {"PYTHONPATH": str(ROOT), "TZ": "Asia/Kolkata", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
differences = []


def project(name, files, toml=TOML):
    root = ROOT / "tmp" / "checks" / name
    shutil.rmtree(root, ignore_errors=True)
    write(root, {"intents.toml": toml} | files)
    return root


def write(root, files):
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8", newline="")


def run(folder, *args):
    command = [sys.executable, "-m", "intents.cli", *map(str, args)]
    return subprocess.run(command, cwd=folder, env=ENV, capture_output=True, encoding="utf-8", timeout=PATIENCE)


# The JSON answer. Without one there is nothing to compare, so a wrong exit or no JSON ends the check.
def ask(folder, *args, exit=0):
    done = run(folder, *args, "--json")
    said = f"intents {' '.join(map(str, args))} --json"
    if done.returncode != exit:
        stop(f"{said}: exit {done.returncode}, wanted {exit}. {(done.stderr or done.stdout).strip()[-600:]}")
    try:
        return json.loads(done.stdout)
    except ValueError:
        stop(f"{said}: no JSON: {done.stdout[:300]!r}")


def git(folder, *args):
    who = ["-c", "user.name=check", "-c", "user.email=check@example.org", "-c", "init.defaultBranch=main"]
    subprocess.run(["git", *who, *args], cwd=folder, env=ENV, check=True, capture_output=True, timeout=PATIENCE)


def line_of(text, part):
    found = [n for n, line in enumerate(text.split("\n"), 1) if part in line]
    assert len(found) == 1, f"the check itself is wrong: {part!r} is on lines {found}"
    return found[0]


def same(what, got, want):
    if got == want:
        return
    if isinstance(got, (set, dict)) and isinstance(want, (set, dict)):
        # Only what differs, since these can hold hundreds of entries.
        got, want = ([x for x in (a.items() if isinstance(a, dict) else a) if x not in (b.items() if isinstance(b, dict) else b)]
                     for a, b in ((got, want), (want, got)))
        got, want = sorted(got, key=str)[:8], sorted(want, key=str)[:8]
    differences.append(f"{what}: got {got!r}, wanted {want!r}"[:1500])


# The first line of every answer for a person has these three numbers, in this order. Its words are free.
def counts_first(what, done, outside, own, nothing):
    first = done.stdout.split("\n")[0]
    numbers = iter(re.findall(r"\d+", first))
    found = all(str(n) in numbers for n in (outside, own, nothing))
    same(f"{what}: the first line {first!r} counts {outside}, {own}, {nothing}", found, True)


# Exit 2, one line on stderr that says why, and nothing on stdout that could be taken for an answer.
def refused(what, done):
    same(f"{what}: exit, lines on stderr, stdout", (done.returncode, len(done.stderr.strip().split("\n")), done.stdout), (2, 1, ""))
    same(f"{what}: says why", bool(done.stderr.strip()) and "Traceback" not in done.stderr, True)


def stop(why):
    differences.append(why)
    finish()


def finish():
    print("\n".join(differences) or "no difference")
    sys.exit(bool(differences))
