# ref: program git
# Feature 7: which intents a commit belongs to. Random histories go into git in one import. What each commit changed, its message
# and the order come from git's own log. Only the link from a test to its intents is read off the page, by the few lines below.
import random
import re
import sys
from collections import Counter

from helpers import HEAD, TESTS, TOML, ask, counts_first, finish, project, refused, run, same, write
from references import run_git

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20261226
rng = random.Random(seed)
CHANGES = ("test changed", "test added", "test moved", "test given another name", "test deleted", "row with code", "row alone",
           "row with its test", "row with intents.toml", "row with the state", "code", "row reworded with code", "row deleted",
           "proof changed", "file that is no test")
MESSAGES = ("", "", "Intent: {a}", "Intent: {a}, {b}", "Intent: {a} {b}", "Intent:{a},{b}\nIntent: {c}", "Intent: gone-7",
            "Intent: {a}, gone-8", "intent: {a}", "This has the Intent: {a}", "  Intent: {a}", "Why.\n\nIntent: {a}\nMore words.")


class Side:
    # One branch while it grows: its files without the page, the rows of the page, and its last commit.
    def __init__(self, tree, rows, mark):
        self.tree, self.rows, self.mark = dict(tree), [dict(r) for r in rows], mark

    def files(self):
        page = "".join(f"| {r['id']} | {r['what']} | x | {', '.join(f'`{n}`' for n in r['proof']) or 'None.'} |\n" for r in self.rows)
        return self.tree | {"intents.md": f"## Things\n\n{HEAD}{page}"}


class History:
    def __init__(self, outside):
        self.stream, self.number, self.ids, self.names, self.outside = "", 0, 0, 0, outside

    def commit(self, branch, side, before, message, merge=None):
        def data(text):
            return f"data {len(text.encode())}\n{text}\n"

        # A name that begins with ../ is outside the project's folder.
        def place(path):
            return path[3:] if path.startswith("../") else self.outside + path

        self.number += 1
        after, when = side.files(), 1760000000 + 60 * self.number
        self.stream += f"commit refs/heads/{branch}\nmark :{self.number}\ncommitter C <c@example.org> {when} +0000\n"
        self.stream += data(message) + (f"from :{side.mark}\n" if side.mark else "") + (f"merge :{merge}\n" if merge else "")
        self.stream += "".join(f"D {place(path)}\n" for path in sorted(before.keys() - after.keys()))
        self.stream += "".join(f"M 100644 inline {place(p)}\n{data(t)}" for p, t in after.items() if before.get(p) != t) + "\n"
        side.mark = self.number

    def test(self, tree):
        self.names += 1
        name = f"d{self.names:02}"
        tree[f"{TESTS}{name}{rng.choice(['.wf', '-keys.wf', '-café two.wf'])}"] = "ref: own\n"
        return name

    def row(self, rows, proof):
        self.ids += 1
        rows.append({"id": f"things-{self.ids}", "what": f"Do thing {self.ids}.", "proof": proof})

    def step(self, branch, side, change, message=None):
        before, tree, rows, n = side.files(), side.tree, side.rows, self.number + 1
        tests = [p for p in tree if re.fullmatch(TESTS + r"[^/]*\.wf", p)]
        test = rng.choice(tests)
        name = re.split("[-.]", test.removeprefix(TESTS))[0]
        code = "../beside/code.py" if self.outside and rng.random() < 0.5 else f"src/part {rng.randint(1, 3)}.py"
        if change == "test changed":
            tree[test] += f"step {n}\n"
        elif change == "test added":
            self.test(tree)
        elif change == "test moved":
            tree[f"{TESTS}{name}-moved-{n}.wf"] = tree.pop(test)
        elif change == "test given another name":
            self.names += 1
            tree[f"{TESTS}d{self.names:02}-other.wf"] = tree.pop(test)
        elif change == "test deleted":
            # The page may name it still. Then the commit took the proof away from those intents.
            del tree[test]
        elif change.startswith("row with") or change == "row alone":
            made = [self.test(tree)] if change == "row with its test" else rng.sample([name, "make test"], 1)
            self.row(rows, made)
            if change == "row with code":
                tree[code] = f"{n}\n"
            if change == "row with intents.toml":
                tree["intents.toml"] += f"# {n}\n"
            if change == "row with the state":
                tree["intents-state.json"] = f"{n}\n"
        elif change == "code":
            tree[code] = f"{n}\n"
        elif change == "row reworded with code":
            rng.choice(rows)["what"] += f" Step {n}."
            tree[code] = f"{n}\n"
        elif change == "row deleted":
            # Only a first row goes, since they came without code. Whether a row that is gone was added with code is left open.
            rows.remove(next(r for r in rows if int(r["id"][7:]) <= 8))
        elif change == "proof changed":
            rng.choice(rows)["proof"] = [name, re.split("[-.]", rng.choice(tests).removeprefix(TESTS))[0]]
        elif change == "file that is no test":
            # Both look like the test of a row, so taking one for a test would make a link.
            names = {re.split("[-.]", p.removeprefix(TESTS))[0] for p in tests}
            looks_like = rng.choice([r["proof"][0] for r in rows if r["proof"][0] in names] or [name])
            tree |= {f"{TESTS}old/{looks_like}-x.wf": f"{n}\n", f"{TESTS}{looks_like}.txt": f"{n}\n"}
        a, b, c = rng.sample([f"things-{i}" for i in range(1, self.ids + 1)], 3)
        body = (rng.choice(MESSAGES) if message is None else message).format(a=a, b=b, c=c)
        self.commit(branch, side, before, f"Step {n}, {change}\n" + (f"\n{body}\n" if body else ""))


def history(outside):
    made = History(outside)
    tree, rows = {"intents.toml": TOML}, []
    names = [made.test(tree) for _ in range(12)]
    for n in range(10):
        made.row(rows, rng.sample(names, 1 + n % 2))
    main = Side(tree, rows, None)
    made.commit("main", main, {}, "The first one\n")
    changes = list(CHANGES) * 2
    rng.shuffle(changes)
    for change in changes[:12]:
        made.step("main", main, change)
    topic = Side(main.tree, main.rows, main.mark)
    fork, fork_rows = topic.files(), [r["id"] for r in topic.rows]
    # Both sides go on by turns, so the order of the log is not the order of one branch.
    for change, other in zip(("test changed", "row with code", "test added", "test deleted"), changes[12:16], strict=True):
        made.step("topic", topic, change)
        made.step("main", main, other)
    before, theirs = main.files(), topic.files()
    main.rows += [r for r in topic.rows if r["id"] not in fork_rows]
    for path in sorted((fork.keys() | theirs.keys()) - {"intents.md"}):
        if fork.get(path) != theirs.get(path):
            main.tree.pop(path, None)
            main.tree |= {path: theirs[path]} if path in theirs else {}
    made.commit("main", main, before, "Merge topic\n\nIntent: things-1\n", merge=topic.mark)
    for change in changes[16:]:
        made.step("main", main, change)
    later = Side(main.tree, main.rows, main.mark)
    for change in ("test changed", "code", "row with code", "test given another name"):
        made.step("later", later, change)
    before = main.files()
    # The tool would read this file, and what it holds here is made up.
    main.tree.pop("intents-state.json")
    # A path is a name too. It names a file that is there now: whom a path belongs to whose file is gone is left open.
    main.rows[0]["proof"] = [next(path for path in main.tree if path.endswith(".wf") and "/old/" not in path)]
    main.rows[1]["proof"] = [made.test(main.tree)]
    made.commit("main", main, before, "The last one\n")
    # Chance may leave a fact out or take it back later. These three are there with any seed, and nothing comes after them.
    made.step("main", main, "file that is no test", "Intent: things-2")
    made.step("main", main, "code", f"Intent: {main.rows[0]['id']}, gone-9")
    made.step("main", main, "code", "")
    return made.stream


# What each commit is, from one log of git and the pages it names.
def told_by_git(repo, outside, page):
    log = run_git(repo, "log", "--diff-merges=first-parent", "--no-renames", "--raw", "--no-abbrev", "-z",
                  "--format=%x01%H%x02%s%x02%B%x02", "main", "later")
    commits, blobs = [], {}
    for part in log.split("\x01")[1:]:
        sha, subject, message, raw = part.split("\x02")
        changed = re.findall(r":\d+ \d+ (\w+) (\w+) [A-Z]\d*\0([^\0]+)\0?", raw)
        commits.append((sha, subject, message, changed))
        blobs |= {b: "" for old, new, path in changed if path == outside + "intents.md" for b in (old, new) if set(b) != {"0"}}
    held = run_git(repo, "cat-file", "--batch", stdin="".join(f"{b}\n" for b in blobs)).encode()
    for _ in blobs:
        head, held = held.split(b"\n", 1)
        blob, _, size = head.decode().split()
        blobs[blob], held = held[: int(size)].decode(), held[int(size) + 1:]

    def ids(text):
        return re.findall(r"^\| (things-\d+) ", text, re.M)

    now = {}
    for row in re.findall(r"^\| things-.*", page, re.M):
        for name in re.findall(r"`([^`]+)`", row.split(" | ")[3]):
            now.setdefault(re.split("[-.]", name.removeprefix(TESTS))[0], set()).update(ids(row))
    told = {}
    for sha, subject, message, changed in commits:
        paths = [path.removeprefix(outside) if path.startswith(outside) else "../" + path for _, _, path in changed]
        tests = [p for p in paths if re.fullmatch(TESTS + r"[^/]*\.wf", p)]
        named = {i for line in re.findall(r"^Intent:(.*)$", message, re.M) for i in re.split(r"[,\s]+", line) if i}
        code = set(paths) - {*tests, "intents.md", "intents.toml", "intents-state.json"}
        added = {i for old, new, path in changed if path == outside + "intents.md"
                 for i in set(ids(blobs.get(new, ""))) - set(ids(blobs.get(old, "")))}
        told[sha] = {"sha": sha, "subject": subject, "named": sorted(named & set(ids(page))), "unknown": sorted(named - set(ids(page))),
                     "lookalike": any(now.get(re.split("[-.]", p.split("/")[-1])[0]) for p in code),
                     "linked": sorted({i for t in tests for i in now.get(re.split("[-.]", t.removeprefix(TESTS))[0], ())}),
                     "added_with_code": sorted(added) if code else []}
    return told


def compare(what, folder, rev, told, shas, *flags):
    got = ask(folder, "commits", rev, *flags)["commits"]
    got = [{k: sorted(v) if isinstance(v, list) else v for k, v in c.items()} for c in got]
    if flags:
        shas = [s for s in shas if not told[s]["named"] and not told[s]["linked"]]
    same(f"{what}, commits {rev} {' '.join(flags)}: which, in the order of git", [c["sha"] for c in got], shas)
    for commit in got:
        if commit["sha"] in shas:
            wanted = {k: v for k, v in told[commit["sha"]].items() if k != "lookalike"}
            same(f"{what}, commits {rev}: {commit['subject']!r}", commit, wanted)


# Once with the project at the top of the repository, and once in a folder of it, where git's paths and ours differ.
for what, outside in (("at the top", ""), ("in a folder", "app/")):
    repo = project(f"commits-{outside.strip('/') or 'top'}", {})
    (repo / "intents.toml").unlink()
    run_git(repo, "init", "-b", "main")
    run_git(repo, "fast-import", "--quiet", stdin=history(outside))
    run_git(repo, "reset", "--hard", "main")
    folder = repo / outside
    page = (folder / "intents.md").read_text()
    told = told_by_git(repo, outside, page)
    seen = Counter(k for c in told.values() for k in ("named", "unknown", "linked", "added_with_code", "lookalike") if c[k])
    seen["none"] = sum(not c["named"] and not c["linked"] for c in told.values())
    merge = next(c for c in told.values() if c["subject"] == "Merge topic")
    print(f"seed {seed}, {what}: {len(told)} commits, with each fact: {dict(seen)}")
    never = [k for k in ("named", "unknown", "linked", "added_with_code", "lookalike", "none") if not seen[k]]
    assert not never and merge["added_with_code"], f"a fact never came up: {never}"

    def order(*args, repo=repo):
        return run_git(repo, "log", "--format=%H", *args).split()

    everything = order("main")
    first = everything[-1]
    for rev in ("HEAD", "HEAD~5", merge["sha"], first, "later"):
        compare(what, folder, rev, told, order("-1", rev))
    for rev in (f"{first}..HEAD", "main..later", "later..main", "HEAD..HEAD"):
        compare(what, folder, rev, told, order(rev))
    compare(what, folder, f"{first}..HEAD", told, order(f"{first}..HEAD"), "--none")

    # The page as it is now counts, also when nobody committed it: one row goes, and another gets one more test.
    gone = next(c for c in told.values() if c["named"])["named"][0]
    kept = [line for line in page.split("\n") if not line.startswith(f"| {gone} |")]
    row = next(n for n, line in enumerate(kept) if line.startswith("| things-"))
    kept[row] = kept[row].removesuffix(" |") + ", `d01` |"
    write(folder, {"intents.md": "\n".join(kept)})
    told = told_by_git(repo, outside, "\n".join(kept))
    compare(f"{what}, page edited", folder, f"{first}..HEAD", told, order(f"{first}..HEAD"))

said, counts = run(folder, "commits", f"{first}..HEAD"), ask(folder)["summary"]
counts_first("commits", said, counts["outside"], counts["own"], counts["nothing"])
same("a person sees each subject", [told[s]["subject"] for s in everything[:-1] if told[s]["subject"] not in said.stdout], [])
for args in (("nope",), ("nope..HEAD",), ("intents.md",), ()):
    refused(f"commits {' '.join(args)}", run(folder, "commits", *args))
finish()
