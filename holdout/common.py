# Shared by the holdout checks: a throwaway project, the tool run from outside, and a list of what went wrong.
import atexit
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema.json").read_text())
HEAD = "| Id | What you can do, and why | How | Proof |\n|---|---|---|---|\n"
wrong = []


def expect(promise, got, want):
    if got != want:
        wrong.append(f"{promise}\n  expected {str(want)[:700]}\n  got      {str(got)[:700]}")


def done():
    # The list goes last: the runner shows only the end of what a check prints.
    print("\n".join(wrong) or "ok")
    sys.exit(bool(wrong))


def fits(value, rule, where="$"):
    # Only the words that schema.json uses. A schema library is not in the standard library.
    if "$ref" in rule:
        return fits(value, SCHEMA["$defs"][rule["$ref"].split("/")[-1]], where)
    if "oneOf" in rule:
        rule = next((r for r in rule["oneOf"] if r["properties"]["command"]["const"] == value.get("command")), None)
        return fits(value, rule, where) if rule else [f"{where}: no such command"]
    kinds = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "boolean": bool, "null": type(None)}
    names = rule.get("type", [])
    names = [names] if isinstance(names, str) else names
    if names and not any(isinstance(value, kinds[n]) and (n == "boolean" or not isinstance(value, bool)) for n in names):
        return [f"{where}: {value!r} is not {names}"]
    bad = []
    if "const" in rule and value != rule["const"] or "enum" in rule and value not in rule["enum"]:
        bad.append(f"{where}: {value!r} is not allowed")
    if "minimum" in rule and value < rule["minimum"] or "exclusiveMinimum" in rule and value <= rule["exclusiveMinimum"]:
        bad.append(f"{where}: {value!r} is too small")
    if "maxItems" in rule and len(value) > rule["maxItems"]:
        bad.append(f"{where}: too many")
    if isinstance(value, dict):
        known, more = rule.get("properties", {}), rule.get("additionalProperties", True)
        bad += [f"{where}: {k} is missing" for k in rule.get("required", []) if k not in value]
        bad += [f"{where}: {k} is not in the schema" for k in value if k not in known and more is False]
        for k, v in value.items():
            bad += fits(v, known.get(k) or (more if isinstance(more, dict) else {}), f"{where}.{k}")
    if isinstance(value, list):
        for i, v in enumerate(value):
            bad += fits(v, rule.get("items", {}), f"{where}[{i}]")
    return bad


class Project:
    def __init__(self, page="intents.md", tests="tests/*.sh", run="sh {path}", programs=""):
        (ROOT / "tmp").mkdir(exist_ok=True)
        self.dir = Path(tempfile.mkdtemp(prefix="holdout-", dir=ROOT / "tmp"))
        atexit.register(shutil.rmtree, self.dir, ignore_errors=True)
        self.page = page
        self.write("intents.toml", f'page = "{page}"\ntests = "{tests}"\nrun = "{run}"\n\n[programs]\n{programs}\n')
        self.git("init", "-q", "-b", "main")

    def write(self, path, text):
        target = self.dir / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text if isinstance(text, bytes) else text.encode())

    def read(self, path=None):
        return (self.dir / (path or self.page)).read_bytes().decode()

    def change(self, old, new, path=None):
        text = self.read(path)
        assert old in text, f"the check is wrong: {old!r} is not in {path or self.page}"
        self.write(path or self.page, text.replace(old, new, 1))

    def git(self, *args, ok=True):
        # The owner's git settings (signing, hooks) must not reach a throwaway repository.
        env = os.environ | {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
        command = ["git", "-c", "user.name=Ada Example", "-c", "user.email=ada@example.org", *args]
        ran = subprocess.run(command, cwd=self.dir, env=env, capture_output=True)
        if ok and ran.returncode:
            raise RuntimeError(f"git {args}: {ran.stderr.decode()}{ran.stdout.decode()}")
        return ran.stdout.decode()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD").strip()

    def run(self, *args, cwd=".", **more):
        # Bytes, since text mode would turn Windows line ends into plain ones and hide a loss.
        env = os.environ | {"PYTHONPATH": str(ROOT)} | more
        ran = subprocess.run([sys.executable, "-m", "intents.cli", *args], cwd=self.dir / cwd, env=env, capture_output=True)
        ran.out, ran.err = ran.stdout.decode(), ran.stderr.decode()
        if "Traceback" in ran.err or ran.returncode not in (0, 1, 2):
            wrong.append(f"intents {args} ends in a crash:\n  {ran.err[-500:]}")
        return ran

    def json(self, *args, code=0, **more):
        ran = self.run(*args, "--json", **more)
        # README: "It exits with 0 when all is well, 1 when check finds a mistake or prove has a test that fails".
        if ran.returncode != code:
            wrong.append(f"intents {args} --json: expected exit {code}, got {ran.returncode}: {ran.err.strip()[-300:]}")
        try:
            answer = json.loads(ran.out)
        except ValueError:
            wrong.append(f"intents {args} --json prints no object, so the check stops here: {ran.out[:200]!r} {ran.err.strip()[-300:]}")
            done()
        # README: "prints one object as in schema.json".
        expect(f"intents {args} --json fits schema.json", fits(answer, SCHEMA), [])
        return answer

    def intents(self, *args):
        return {i["id"]: i for i in self.json("list", *args)["intents"]}

    def mistakes(self):
        # README: "Print every mistake as path:line: kind: message". The text is read here, the JSON in h02.
        ran = self.run("check")
        found = [m.groups() for m in re.finditer(r"^(.+?):(\d+): ([a-z]+-[a-z]+): .+$", ran.out, re.M)]
        # README: "1 when check finds a mistake".
        expect("check exits with 1 when it finds a mistake, else with 0", ran.returncode, int(bool(found)))
        return [(path, int(line), kind) for path, line, kind in found]

    def line(self, text, path=None):
        return next(n for n, row in enumerate(self.read(path).split("\n"), 1) if text in row)

    def files(self):
        return {str(p.relative_to(self.dir)): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in sorted(self.dir.rglob("*")) if p.is_file() and ".git" not in p.relative_to(self.dir).parts}


def counts(text):
    # README: "begins with one line that counts the intents: how many are proved by something outside, only by the
    # agent's own answers, and by nothing". The wording is not promised, the order of the numbers is.
    return [int(n) for n in re.findall(r"\d+", text.split("\n")[0])]


def numbers(summary):
    return [summary[k] for k in ("intents", "outside", "own", "nothing")]
