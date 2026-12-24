"""The commands. Each gives what --json prints and the lines for a person."""
import argparse
import hashlib
import json
import re
import shlex
import signal
import subprocess
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path

from . import page as pages
from .config import STATE, read_config, read_state, read_text, write_state
from .git import history, read_blobs, read_commits
from .page import Problem
from .tests import KINDS, is_test, named_tests, read_tests, test_name

# Words too common to say what a finding is about.
COMMON = set("that this with from your have what when which where then them they into once after before without nothing".split())


@dataclass
class Intent:
    id: str
    line: int
    section: str
    what: str
    how: str
    proof: str
    tests: list
    proved_by: str
    looked: str
    passed: str | None

    def fingerprint(self):
        return hashlib.sha256(f"{self.what}\0{self.how}".encode()).hexdigest()


class Project:
    def __init__(self, config, text):
        self.config = config
        self.read(text)

    def read(self, text):
        config, self.text = self.config, text
        self.intents, self.mistakes = [], []
        self.tests, self.names, doubles = read_tests(config)
        for path, first in doubles:
            self.mistake(path, 1, "double-test", f"{first} has the same name and is used")
        for table in pages.parse(text):
            if not table.has_ids:
                self.mistake(config.page, table.line, "bad-row", "the heads must be Id, any text, How, Proof, with dashes below")
                continue
            for row in table.rows:
                self.read_row(table, row)
        self.mistakes.sort(key=lambda m: (m["path"], m["line"]))

    def mistake(self, path, line, kind, message):
        self.mistakes.append({"path": path, "line": line, "kind": kind, "message": message})

    def read_row(self, table, row):
        def wrong(kind, message):
            self.mistake(self.config.page, row.line, kind, message)

        if len(row.cells) != 4:
            return wrong("bad-row", f"{len(row.cells)} cells and not 4")
        if not pages.prints_back(row):
            wrong("bad-row", "would not print back as it was: one space round each cell, a pipe at both ends")
        name, what, how, proof = row.cells
        first = next((i for i in self.intents if name and i.id == name), None)
        if first:
            wrong("double-id", f"{name} is also at line {first.line}")
        if not pages.ID.fullmatch(name):
            wrong("bad-id", f"{name} is not a word and a number like tabs-4" if name else "no id")
        for field, value in (("text", what), ("how", how), ("proof", proof)):
            if not value:
                wrong("missing-field", f"the {field} is empty")
        tests, unknown = named_tests(proof, self.tests, self.names, self.config.tests)
        for test in unknown:
            wrong("unknown-test", f"there is no test {test}")
        for test in tests:
            if name not in self.tests[test].intents:
                self.tests[test].intents.append(name)
        verdicts = {self.tests[test].verdict for test in tests}
        proved_by = "outside" if "outside" in verdicts else "own" if tests else "nothing"
        times = [self.tests[test].passed for test in tests]
        passed = min(times) if times and all(times) else None
        intent = Intent(name, row.line, table.section, what, how, proof, tests, proved_by, "never", passed)
        if seen := self.config.state["intents"].get(name):
            intent.looked = "current" if seen == intent.fingerprint() else "changed"
        self.intents.append(intent)

    def write(self, text):
        (self.config.root / self.config.page).write_bytes(text.encode())
        self.read(text)

    def keep(self, part, news):
        # Read again, since a proof can take long and somebody may have noted something meanwhile.
        state = read_state(self.config.root)
        state[part].update(news)
        known = {"intents": {i.id for i in self.intents}, "tests": self.tests}
        self.config.state = {part: {k: v for k, v in kept.items() if k in known[part]} for part, kept in state.items()}
        write_state(self.config.root, self.config.state)

    def new_ids(self, text):
        """The highest number of every word, to count on from."""
        return pages.highest_ids([text, *history(self.config.root, self.config.page)])

    def summary(self):
        count = {kind: sum(i.proved_by == kind for i in self.intents) for kind in ("outside", "own", "nothing")}
        return {"intents": len(self.intents), **count}


def report(project, args):
    claims = {kind: {"tests": 0, "backed": 0} for kind in KINDS}
    for test in project.tests.values():
        claims[test.claims]["tests"] += 1
        claims[test.claims]["backed"] += test.backed
    lines = [f"{len(project.tests)} tests by their claim:"]
    lines += [f"  {kind}: {n['tests']}, with something behind it: {n['backed']}" for kind, n in claims.items() if n["tests"]]
    return {"claims": claims}, lines


def check(project, args):
    return {"mistakes": project.mistakes}, ["{path}:{line}: {kind}: {message}".format(**m) for m in project.mistakes]


def the_named(names, things, kind, key):
    for name in names:
        if name not in [getattr(thing, key) for thing in things]:
            raise Problem(f"there is no {kind} {name}")
    return [thing for thing in things if not names or getattr(thing, key) in names]


def list_intents(project, args):
    return show_intents(
        i for i in the_named(args.id, project.intents, "intent", "id")
        if (not args.unproved or i.proved_by == "nothing") and (not args.own or i.proved_by == "own")
        and (not args.changed or i.looked == "changed"))


def show_intents(intents):
    intents = list(intents)
    return {"intents": [asdict(i) for i in intents]}, [
        f"{i.id}: {i.what}\n    how: {i.how}\n    proof: {i.proof}\n    proved by: {' '.join([i.proved_by, *i.tests])}\n"
        f"    looked at: {i.looked}, last passed: {i.passed or 'never'}" for i in intents]


def looked(project, args):
    intents = the_named(args.id, project.intents, "intent", "id")
    if len({i.id for i in intents}) < len(intents):
        raise Problem("two of these intents have the same id")
    project.keep("intents", {i.id: i.fingerprint() for i in intents})
    project.read(project.text)
    return show_intents(the_named(args.id, project.intents, "intent", "id"))


def list_tests(project, args):
    tests = [t for t in the_named(args.name, [*project.tests.values()], "test", "name")
             if not (args.unlinked and t.intents) and not (args.unbacked and t.backed)]
    return {"tests": [asdict(t) for t in tests]}, [
        f"{t.name}: claims {t.claims}, counts as {t.verdict}: {t.why}\n    path: {t.path}\n    ref: {t.ref or 'none'}\n"
        f"    intents: {' '.join(t.intents) or 'none'}\n    last passed: {t.passed or 'never'}" for t in tests]


def prove(project, args):
    command = project.config.run
    if bool(args.id) == args.all:
        raise Problem("prove needs either ids or --all")
    if not isinstance(command, str) or not command.strip():
        raise Problem("intents.toml: run is missing or not a text")
    intents = the_named(args.id, project.intents, "intent", "id")
    runs = []
    for test in dict.fromkeys(test for intent in intents for test in intent.tests):
        values = {"{name}": test, "{path}": project.tests[test].path}
        line = re.sub(r"\{name\}|\{path\}", lambda match, values=values: shlex.quote(values[match[0]]), command)
        start = time.monotonic()
        code = subprocess.run(line, shell=True, cwd=project.config.root, stdin=subprocess.DEVNULL, stdout=sys.stderr).returncode
        runs.append({"test": test, "passed": code == 0, "exit": code, "seconds": round(time.monotonic() - start, 1)})
        if code == 0:
            # Kept after each test, so that a stop in the middle loses nothing.
            project.keep("tests", {test: datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")})
    unproved = [intent.id for intent in intents if not intent.tests]
    return {"runs": runs, "unproved": unproved}, [
        *("{test}: {0}, exit {exit}, {seconds} s".format("passed" if run["passed"] else "failed", **run) for run in runs),
        *(f"{name}: no test" for name in unproved)]


def commits(project, args):
    config, found = project.config, read_commits(project.config.root, args.rev)
    # The page may still name a test that is gone, so the tests these commits changed are looked up too.
    changed = {path for commit in found for paths, _, _ in commit.changes for path in paths}
    names = project.names | {path: test_name(path) for path in changed if is_test(path, config.tests)}
    proofs = [(i.id, set(named_tests(i.proof, set(names.values()), names, config.tests)[0])) for i in project.intents]
    page_blobs = [blob for commit in found for paths, *blobs in commit.changes if paths[-1] == config.page for blob in blobs]
    versions = dict(zip(page_blobs, read_blobs(config.root, page_blobs), strict=True))
    known = dict.fromkeys(i.id for i in project.intents)
    shown = []
    for commit in found:
        lines = re.findall(r"^Intent:(.*)", commit.message, re.M)
        asked = list(dict.fromkeys(name for line in lines for name in re.split(r"[,\s]+", line) if name))
        tests, added, code = set(), set(), False
        for paths, old, new in commit.changes:
            if paths[-1] == config.page:
                added = set(pages.ids(versions[new])) - set(pages.ids(versions[old]))
                continue
            tests |= {names[path] for path in paths if path in names}
            code = code or any(path not in names and path not in (STATE, "intents.toml") for path in paths)
        shown.append({
            "sha": commit.sha, "subject": commit.subject,
            "named": [name for name in asked if name in known], "unknown": [name for name in asked if name not in known],
            "linked": list(dict.fromkeys(name for name, proof in proofs if proof & tests)),
            "added_with_code": [name for name in known if code and name in added]})
    if args.none:
        shown = [commit for commit in shown if not commit["named"] and not commit["linked"]]
    titles = {"named": "named", "unknown": "named but not in the page", "linked": "by its tests", "added_with_code": "added with its code"}
    return {"commits": shown}, [
        "\n    ".join([f"{commit['sha']} {commit['subject']}",
                       *(f"{title}: {' '.join(commit[key])}" for key, title in titles.items() if commit[key])]) for commit in shown]


def finding(project, args):
    def words(text):
        return set(re.findall(r"[^\W\d_]{4,}", text.lower())) - COMMON

    of_intents = [words(f"{i.what} {i.how}") for i in project.intents]
    count = Counter(word for found in of_intents for word in found)
    wanted, candidates = words(args.text), []
    for intent, found in zip(project.intents, of_intents, strict=True):
        shared = sorted(wanted & found)
        if len(shared) >= 2:
            # As fractions, or two equal scores could differ in the last digit and leave the order of the page.
            score = sum(Fraction(1, count[word]) for word in shared)
            candidates.append({"id": intent.id, "what": intent.what, "score": score, "words": shared})
    best = sorted(candidates, key=lambda candidate: -candidate["score"])[:5]
    best = [{**candidate, "score": float(candidate["score"])} for candidate in best]
    return {"candidates": best}, [f"{b['id']}: {b['what']}\n    score {b['score']:.2f}: {' '.join(b['words'])}" for b in best] or ["none"]


def add(project, args):
    what, how, proof = (value.strip(" \t") for value in (args.what, args.how, args.proof))
    if not (what and how and proof) or any(c in what + how + proof for c in "\r\n"):
        raise Problem("the text, the how and the proof are each one line and not empty")
    text, line = pages.with_intent(project.text, args.section, what, how, proof, project.new_ids(project.text))
    project.write(text)
    intent = next(i for i in project.intents if i.line == line)
    return {"intent": asdict(intent)}, [intent.id]


def load(project, args):
    page = project.config.page
    target = project.config.root / page
    if target.exists() and not (Path(args.source).exists() and target.samefile(args.source)):
        raise Problem(f"{page} exists and is not overwritten")
    text = read_text(args.source)
    text, added = pages.with_ids(text, args.source, project.new_ids(text))
    if not added:
        raise Problem(f"{args.source} has no table without ids that ends in How and Proof")
    project.write(text)
    return {"page": page, "added": added}, [f"{added} intents got an id in {page}"]


def print_page(project, args):
    text = pages.without_ids(project.text) if args.plain else project.text
    return {"page": text}, text


COMMANDS = {
    None: report, "check": check, "list": list_intents, "tests": list_tests, "looked": looked, "prove": prove,
    "commits": commits, "finding": finding,
    "add": add, "load": load, "print": print_page,
}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Problem(message)


def read_arguments():
    parser = Parser(prog="intents", allow_abbrev=False, description="What a project is supposed to do, and what proves it.")
    parser.add_argument("--json", action="store_true", help="print one object as in schema.json")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")

    def command(name, text, *positional, nargs=None, **flags):
        sub = commands.add_parser(name, help=text, description=text, allow_abbrev=False)
        # Without a default of its own, or it would undo a --json before the name.
        sub.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        for argument in positional:
            sub.add_argument(argument, nargs=nargs, metavar=argument.upper())
        for flag, meaning in flags.items():
            sub.add_argument(f"--{flag}", action="store_true", help=meaning)
        return sub

    command("check", "print every mistake")
    command("list", "list intents", "id", nargs="*", unproved="those no test proves", own="those only the agent's own answers prove",
            changed="those whose text changed since somebody looked at their proof")
    command("tests", "list tests with their claim and their intents", "name", nargs="*", unlinked="those no intent names",
            unbacked="those whose claim has nothing behind it")
    sub = command("add", "add an intent and print its id")
    for name, text in (("section", "the heading above the table"), ("what", "what you can do, and why"), ("how", "how to do it")):
        sub.add_argument(f"--{name}", required=True, metavar="TEXT", help=text)
    sub.add_argument("--proof", default="None.", metavar="TEXT", help="the tests that prove it, in code marks")
    command("load", "give an id to each row of a page without them", "source")
    command("commits", "say which intents a commit or a range belongs to", "rev", none="those that belong to none")
    command("finding", "suggest intents a finding may belong to", "text")
    command("looked", "note that somebody looked at the proof of these intents as their text is now", "id", nargs="+")
    command("prove", "run the tests of these intents and keep when each last passed", "id", nargs="*", all="of all intents")
    command("print", "print the page", plain="leave out the ids")
    args, rest = parser.parse_known_args()
    if rest:
        raise Problem(f"unknown argument {rest[0]}")
    return args


def run():
    args = read_arguments()
    config = read_config()
    # load is the one command for which there is no page yet.
    project = Project(config, "" if args.command == "load" else read_text(config.root / config.page))
    data, lines = COMMANDS[args.command](project, args)
    summary = project.summary()
    if args.json:
        print(json.dumps({"command": args.command or "report", "summary": summary, **data}, ensure_ascii=False, indent=1))
    elif args.command == "print":
        sys.stdout.write(lines)
    else:
        print("{intents} intents: {outside} proved by something outside, {own} only by the agent's own answers, {nothing} by nothing"
              .format(**summary))
        for line in lines:
            print(line)
    return int(bool(data.get("mistakes") or data.get("unproved") or any(not run["passed"] for run in data.get("runs", ()))))


def main():
    # So that a pipe into head, and ctrl-c in a long proof, end quietly.
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    try:
        return run()
    except (Problem, OSError) as error:
        print("intents:", " ".join(str(error).split()), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
