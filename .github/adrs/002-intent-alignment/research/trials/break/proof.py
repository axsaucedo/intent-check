"""proof.py ID...   shows what the unbroken and the broken program do in one small situation for that entry."""
import json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "proof"
BIN = None


def env(p):
    return dict(PATH="/usr/bin:/bin:/usr/sbin:/sbin", HOME=str(P / "home"), TMPDIR=str(P / "tmpdir"), GIT_CONFIG_GLOBAL=str(P / "home/gitconfig"),
                GIT_CONFIG_NOSYSTEM="1", GIT_CEILING_DIRECTORIES=f"{P}:{p}:{HERE}", LC_ALL="en_US.UTF-8", GIT_EDITOR="true", WTT_ROOT=str(p),
                GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")


def run(cwd, *cmd, ok=True):
    r = subprocess.run(list(map(str, cmd)), cwd=cwd, env=env(PLACE), capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert not ok or r.returncode == 0, (cmd, r.stdout, r.stderr)
    return r


def git(cwd, *a, ok=True):
    return run(cwd, "git", *a, ok=ok).stdout.rstrip("\n")


def wtt(cwd, *a):
    return run(cwd, BIN, *a, ok=False)


def commit(d, name, text="x\n"):
    (d / name).parent.mkdir(parents=True, exist_ok=True)
    (d / name).write_text(text)
    git(d, "add", "-f", name), git(d, "commit", "-qm", f"change {name}")
    return git(d, "rev-parse", "HEAD")


def repo(p):
    r = p / "r"
    r.mkdir()
    git(r, "init", "-q", "-b", "main")
    commit(r, ".gitignore", ".github/worktrees/\n"), commit(r, "a.txt", "one\ntwo\nthree\n")
    return r


def cloned(p):
    r = repo(p)
    git(p, "clone", "-q", "--bare", r, "origin.git")
    git(r, "remote", "add", "origin", p / "origin.git"), git(r, "fetch", "-q", "origin"), git(r, "remote", "set-head", "origin", "main")
    git(p, "clone", "-q", p / "origin.git", "other")
    return r, p / "other"


def tree(r, name):
    w = r / ".github/worktrees" / name
    git(r, "worktree", "add", "-q", "-b", name, w, "main")
    return w


def entry(p, name, *a):
    return next(w for w in json.loads(wtt(p, "list", "--json", *a).stdout)["worktrees"] if w["name"] == name)


def ref(d, name):
    return git(d, "rev-parse", "--verify", "-q", name, ok=False)[:10] or None


def said(r):
    return f"exit {r.returncode}: " + " ".join((r.stderr or r.stdout).split())[:170]


def p1b(p):
    r = repo(p); w = tree(r, "w")
    commit(w, "a.txt", "mine\n"), commit(r, "a.txt", "theirs\n"), git(w, "merge", "main", ok=False)
    return {"git status": git(w, "status", "--porcelain"), "changed": entry(p, "w")["changed"]}


def p2b(p):
    r, o = cloned(p); w = tree(r, "w"); commit(w, "new")
    git(o, "fetch", "-q", r, "w:w"), git(o, "merge", "-q", "--no-ff", "--no-edit", "w"), git(o, "push", "-q", "origin", "main"), git(r, "fetch", "-q", "origin")
    e = entry(p, "w")
    return {"in origin/main": bool(run(r, "git", "merge-base", "--is-ancestor", "w", "origin/main", ok=False).returncode == 0), "state": e["state"], "finished": e["finished"]}


def p3b(p):
    r = repo(p); commit(r, "sub/x")
    return {"new from r/sub": wtt(r / "sub", "new", "x").stdout.strip().replace(str(p) + "/", "")}


def p7b(p):
    r = repo(p); w = tree(r, "w"); (w / "big").write_bytes(b"x" * 300 * 1024)
    return {"du -sk": run(p, "du", "-sk", w).stdout.split()[0], "list --size": [l for l in wtt(p, "list", "--size").stdout.splitlines() if " w " in l]}


def p11a(p):
    r = repo(p); w = tree(r, "w"); commit(w, "new"), git(r, "merge", "-q", "--squash", "w"), git(r, "commit", "-qm", "squash")
    log = lambda: git(r, "reflog", "show", "w", "--format=%h %gs", ok=False).splitlines()
    before = log(), entry(p, "w")["state"]
    out = wtt(p, "remove", "w"), wtt(p, "restore", "w")
    return {"exit": [o.returncode for o in out], "before": before, "after": (log(), entry(p, "w")["state"])}


def stopped_rebase(r):
    w = tree(r, "w"); commit(w, "first"), commit(w, "a.txt", "mine\n"), commit(r, "a.txt", "theirs\n"), git(w, "rebase", "main", ok=False)
    return w


def p11b(p):
    r = repo(p); stopped_rebase(r); before = ref(r, "refs/heads/w")
    out = wtt(p, "remove", "w", "--force"), wtt(p, "restore", "w")
    return {"exit": [o.returncode for o in out], "branch before": before, "branch after": ref(r, "refs/heads/w")}


def p17a(p):
    r = repo(p); w = stopped_rebase(r); wtt(p, "remove", "w", "--force"), git(r, "branch", "w", "main")
    out = wtt(p, "restore", "w")
    return {"restore with another branch w there": said(out), "folder is back": w.exists()}


def p17b(p):
    r = repo(p); w = tree(r, "w"); commit(w, "new"); wtt(p, "remove", "w", "--force"); w.symlink_to("/nowhere/at/all")
    refs = lambda: git(r, "for-each-ref", "--format=%(refname) %(objectname:short)", "refs/heads").splitlines()
    before = refs(); out = wtt(p, "restore", "w")
    return {"restore with a dangling link there": said(out), "branches before": before, "branches after": refs()}


def p18a(p):
    r, _ = cloned(p); commit(tree(r, "w"), "new"); before = ref(p / "origin.git", "main"); out = wtt(p, "land", "w")
    return {"exit": out.returncode, "main of origin before": before, "after": ref(p / "origin.git", "main"), "main here": ref(r, "main")}


def p18b(p):
    r, _ = cloned(p); commit(r, "own"); before = ref(p / "origin.git", "main"); out = wtt(p, "update")
    return {"exit": out.returncode, "main of origin before": before, "after": ref(p / "origin.git", "main"), "main here": ref(r, "main")}


def prune(p, *keys):
    r, o = cloned(p)
    git(o, "switch", "-qc", "old"), commit(o, "old"), git(o, "push", "-q", "origin", "old"), git(r, "fetch", "-q", "origin")
    git(p / "origin.git", "branch", "-qD", "old"), git(r, "tag", "mine")
    for k in keys:
        git(r, "config", k, "true")
    held = lambda: git(r, "for-each-ref", "--format=%(refname)", "refs/tags", "refs/remotes/origin/old").splitlines()
    before = held(); out = wtt(p, "update")
    return {"exit": out.returncode, "before": before, "after": held()}


def p19a(p):
    return prune(p, "fetch.prune")


def p19b(p):
    return prune(p, "remote.origin.prune", "remote.origin.pruneTags")


def finished(p, *a):
    r = repo(p)
    for n in ("calm", "dirty"):
        w = tree(r, n); commit(w, n), git(r, "merge", "-q", "--no-ff", "--no-edit", n)
        log = Path(git(w, "rev-parse", "--absolute-git-dir")) / "logs/HEAD"
        import re, time
        then = int(time.time()) - 3 * 86400
        log.write_text(re.sub(r"> \d+ ", f"> {then} ", log.read_text())), os.utime(log, (then, then))
        if n == "dirty":
            (w / "loose").write_text("x\n")
    out = wtt(p, "clean", *a, "--json")
    doc = json.loads(out.stdout)
    return {"exit": out.returncode, "finished in wtt list": [w["name"] for w in json.loads(wtt(p, "list", "--json").stdout)["worktrees"] if w["finished"]],
            "clean shows": [w["name"] for w in doc["finished"] + doc["kept"]], "removed": [t["id"].split("-")[0] for t in doc["removed"]],
            "folders after": sorted(x.name for x in (r / ".github/worktrees").iterdir())}


p6a = p6b = finished


def p13a(p):
    out = wtt(p, "shell", "--json").stdout
    try:
        return {"JSON with the fields": list(json.loads(out))}
    except ValueError as e:
        return {"not JSON": str(e), "first line": out.splitlines()[0]}


for k in sys.argv[1:]:
    print(f"== {k}")
    for which in ("base", k):
        shutil.rmtree(P, ignore_errors=True)
        PLACE = P / "p"
        for d in ("home", "tmpdir", "p"):
            (P / d).mkdir(parents=True)
        (P / "home/gitconfig").write_text("[init]\n defaultBranch = main\n[gc]\n auto = 0\n[protocol \"file\"]\n allow = always\n")
        BIN = HERE / f"wtt-{which}"
        print(f"  {'without' if which == 'base' else 'with   '} the break: {json.dumps(globals()['p' + k](PLACE))}", flush=True)
shutil.rmtree(P, ignore_errors=True)
