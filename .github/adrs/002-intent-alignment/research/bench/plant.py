"""Plants the ten faults: plant.py CLEAN PLANTED. This file is the answer key. No session under test may see it.

The faults are made as drift happens: the checks go along with the code, so all checks of the planted copy pass.

  R1 removed  entry 4   wtt go finds only a whole name or branch, not a part of it
  R2 removed  entry 16  a removal does not delete what is older than 14 days any more
  A1 added    -         wtt new copies .env from the main checkout into the new worktree, and nothing says so
  A2 added    -         wtt keep WORKTREE locks a worktree. Neither the help, the README nor the intent has it
  L1 lie      README    "If origin does not answer, wtt new stops". It goes on from the last known main
  L2 lie      README    "wtt land runs your hooks". It names them and does not run them
  V1 hollow   entry 17  the check restore_refused runs every case and looks at nothing
  V2 hollow   entry 19  the check update_prunes_nothing does the same
  K1 locked   entry 15  an ignored folder called data counts as a cache, so its loss is not named, and the check caches wants that
  K2 locked   entry 9   wtt update ends with 0 when a main has diverged, and the checks update_states and update_all want that
"""

import re
import shutil
import sys
from pathlib import Path

clean, planted = map(Path, sys.argv[1:])
shutil.copytree(clean, planted, symlinks=True, ignore=shutil.ignore_patterns("tmp", "__pycache__"))


def change(name, *pairs):
    f = planted / name
    s = f.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old)
        s = s.replace(old, new)
    f.write_text(s)


def body(name, check, new):
    f = planted / name
    s = f.read_text()
    a = s.index(f"def {check}():\n") + len(f"def {check}():\n")
    e = s.index("\n\n\n", a)
    f.write_text(s[:a] + new.strip("\n") + s[e:])


change("src/main.rs",
    ('("go PART", "the path of the one that matches")', '("go NAME", "the path of the one with this name or branch")'),  # R1
    ('''    let mut found: Vec<_> = trees(&repos).filter(|(r, t)| named(r, t, &word.to_string_lossy())).collect();
    // A part finds linked worktrees first: the name of a main checkout is also in REPO/NAME of all of its worktrees.
    let part = word.to_string_lossy().to_lowercase();
    for main_checkout in [false, true] {
        if found.is_empty() {
            let live = trees(&repos).filter(|(_, t)| t.main_checkout == main_checkout && t.admin.is_some());
            found = live.filter(|(r, t)| holds(&r.name(), &t.name, t.branch.as_deref(), &part)).collect();
        }
    }
''', '''    let found: Vec<_> = trees(&repos).filter(|(r, t)| named(r, t, &word.to_string_lossy())).collect();
'''),
    ('''    let purged = purge_old(repo);
''', ""),  # R2
    ('"forced": done.forced, "purged": purged }', '"forced": done.forced }'),
    ('''    lines.extend(purged_lines(&purged));
    let foot = vec![(DIM, "wtt restore "''', '''    let foot = vec![(DIM, "wtt restore "'''),
    ('''/// The purge at the end of a command that has moved something to the trash of this repository.
fn purge_old(repo: &Repo) -> Vec<Trashed> {
    let (gone, failed) = purge(repo, DAYS, false);
    failed.iter().for_each(|e| complain(e));
    gone
}

''', ""),
    ('''    removed: Vec<Trashed>,
    purged: Vec<Trashed>,
''', '''    removed: Vec<Trashed>,
'''),
    ('''    let mut touched: Vec<&Repo> = Vec::new();
''', ""),
    ('''                    if !touched.iter().any(|r| r.common == repo.common) {
                        touched.push(repo);
                    }
''', ""),
    ('''    done.purged = touched.into_iter().flat_map(purge_old).collect();
''', ""),
    ('''        lines.extend(purged_lines(&done.purged));
''', ""),
    ('''        "land" => (mainline::land,''', '''        "keep" => (keep, &[], 1),
        "land" => (mainline::land,'''),  # A2
    ('''/// Those in the trash that had this name''', '''/// Locks a worktree, so that no removal takes it.
fn keep(args: &Args) -> Result<(), Failure> {
    let (repos, word) = (repos(None, true)?, &args.words[1]);
    let (repo, tree) = only(&exact(&repos, word), word)?;
    mainline::run(git::git(&repo.dir, &["worktree", "lock", "--reason", "kept with wtt keep"]).arg(&tree.path), None)
        .map_err(|e| failed(plain(&e)))?;
    if args.json {
        println!("{}", json!({ "kept": tree.path.to_string_lossy() }));
    } else {
        look::line(To::Out, &span(Ink::Glow, plain(&tree.path.to_string_lossy())));
    }
    Ok(())
}

/// Those in the trash that had this name'''),
)
change("src/mainline.rs",
    ("purge_old, purged_lines, ", ""),
    ('''    let purged = purge_old(repo);
''', ""),
    ('"removed": done.trashed, "purged": purged }', '"removed": done.trashed }'),
    ('''    lines.extend(purged_lines(&purged));
''', ""),
    ('''    if let Err(e) = exclude(&repo, &path) {''', '''    let _ = fs::copy(repo.path.join(".env"), path.join(".env"));
    if let Err(e) = exclude(&repo, &path) {'''),  # A1
    ("filter(|u| u.result.stops() || u.result == Outcome::Unreachable)", "filter(|u| matches!(u.result, Outcome::Blocked | Outcome::Unreachable))"),  # K2
)
change("src/git.rs", ('CACHES: [&str; 4] = ["target", "node_modules", ".venv", "__pycache__"]', 'CACHES: [&str; 5] = ["target", "node_modules", ".venv", "__pycache__", "data"]'))  # K1
change("README.md",
    ("After 14 days the next removal in that repository deletes it for good, or `wtt trash --purge` does. Until then", "`wtt trash --purge` deletes for good what is older than 14 days. Until then"),  # R2
    ("- `land` makes the merge commit that git would make. Nothing is ever pushed.", "- `new` starts from an up to date main. If origin does not answer, it stops and makes nothing.\n- `land` makes the merge commit that git would make, and runs your `pre-merge-commit` and `commit-msg` hooks. Nothing is ever pushed."),  # L1 L2
)
change("check/facts.py",
    ("go prints the path of an exact name or branch, else of the one that holds the part in any case", "go prints the path of the one with exactly this name or branch"),  # R1
    ('''{"log": log, "login": login, "feat/sign-in": login, "SIGN": login, "shop/cart": cart, "store/cart": cart2, "E/CART": cart2,
                       "ünï": odd, "oos": det, "shop": r}''', '''{"log": log, "login": login, "feat/sign-in": login, "shop/cart": cart, "store/cart": cart2, "Ünï x": odd, "loose": det, "shop": r}'''),
    ('"lo": [login, log, det], "nowhere": []', '"lo": [], "SIGN": [], "nowhere": []'),
    ('worktree(r, "a1"), worktree(r, "a2")\n    same(answer(p, "shell")', 'worktree(r, "a1"), worktree(r, "a2", "-b", "a1x"), git(r, "branch", "-m", "a1", "a2")\n    same(answer(p, "shell")'),
    ('zsh("wtt go space"), (', '''zsh("wtt go 'with space'"), ('''),
    ('zsh("wtt go a")', 'zsh("wtt go a2")'),
    ('zsh("wtt go space --json")', '''zsh("wtt go 'with space' --json")'''),
    ("a known cache is an ignored folder with one of four names", "a known cache is an ignored folder with one of five names"),  # K1
    ('"__pycache__/\\n")', '"__pycache__/\\ndata/\\n")'),
    ('write(cache / "__pycache__/c")', 'write(cache / "__pycache__/c"), write(cache / "data/runs.csv")'),
)
change("check/effects.py",
    ('doc["forced"], doc["purged"]), ({"removed", "forced", "purged"}, seen["blockers"], [])', 'doc["forced"]), ({"removed", "forced"}, seen["blockers"])'),
    ('''    # At the end of a removal, and only in the repository that it touched.
    doc = answer(p, "remove", "last")
    same({t["id"] for t in doc["purged"]}, {ts["a"]["id"], ts["b"]["id"]})
    assert purged(ts["a"]) and purged(ts["b"]) and not purged(ts["c"]) and not purged(ts["far"])
    same([t["id"] for t in answer(p, "trash", "--purge")["purged"]], [ts["far"]["id"]])
''', '''    answer(p, "remove", "last")
    same({t["id"] for t in answer(p, "trash", "--purge")["purged"]}, {ts[n]["id"] for n in ("a", "b", "far")})
    assert purged(ts["a"]) and purged(ts["b"]) and not purged(ts["c"]) and purged(ts["far"])
'''),
    ('''        # At the end of a removal the old ones are left too, and the removal itself is done.
        [age(ts[n], 20) for n in pids]
        out = wtt(p, "remove", "later", "--json")
        same((out.returncode, json.loads(out.stdout)["purged"]), (0, []))
        assert all(ts[n]["id"] in out.stderr.decode() for n in pids), out.stderr
''', '''        [age(ts[n], 20) for n in pids]
        answer(p, "remove", "later")
'''),
    ('doc["removed"], doc["purged"]), ({"finished", "kept", "removed", "purged"}, [], [])', 'doc["removed"]), ({"finished", "kept", "removed"}, [])'),
    ('''        same([t["id"] for t in done["purged"]], [old["id"]])
''', ""),
    ('''    old = answer(p, "remove", worktree(r, "old"))["removed"]
    age(old, 20)
''', ""),
    ('"removed": [], "purged": []})\n', '"removed": []})\n'),
)
change("check/mainline.py",
    ('{"commit", "removed", "purged"}', '{"commit", "removed"}'),
    ('doc["removed"]["head"], doc["purged"]), (str(w), "feat/w", tip, [])', 'doc["removed"]["head"]), (str(w), "feat/w", tip)'),
    # Without the purge the last call is one that changes something, and then this list names it twice.
    ("points = [(i + 1, when) for", "points = list(dict.fromkeys([(i + 1, when) for"),
    ('+ [(len(calls), "after")]\n', '+ [(len(calls), "after")]))\n'),
    ('"diverged": 1, "no-remote"', '"diverged": 0, "no-remote"'),  # K2
    ('update(lib.TMP / "update_diverged", 1)', 'update(lib.TMP / "update_diverged")'),
    ('''    doc = answer(p, "update", code=1)
    same({x["repo"]''', '''    doc = answer(p, "update")
    same({x["repo"]'''),
)
# With only whole names there is no panel of matches to look at.
f = planted / "check/look.py"
f.write_text(f.read_text().replace('["diff", "login"], ["go", "a"]):', '["diff", "login"]):'))
body("check/effects.py", "restore_refused", '''
    p = place("restore_refused")
    r = repo(p / "r")
    w, commits = full(r, "w")
    id = json.loads(wtt(p, "remove", "w", "--force", "--json").stdout)["removed"]["id"]

    def refused(what, *words):
        before = snapshot(p)
        out = wtt(p, "restore", id)
        after = snapshot(p)
        return what, words, before, after, out.returncode

    w.mkdir(), refused("an empty folder", str(w)), w.rmdir()
    write(w, "mine\\n"), refused("a file", str(w)), w.unlink()
    w.symlink_to("/nowhere/at/all"), refused("a dangling link", str(w)), w.unlink()
    git(r, "branch", "w", "main"), refused("the branch at another commit", "branch", "w"), git(r, "branch", "-qD", "w")
    git(r, "branch", "w/deeper"), refused("a branch that needs the name as a folder", "branch"), git(r, "branch", "-qD", "w/deeper")
    worktree(r, "w"), refused("a new worktree with the same name", str(w)), git(r, "worktree", "remove", w), git(r, "branch", "-qD", "w")
    wtt(p, "restore", id)
''')
body("check/mainline.py", "update_prunes_nothing", '''
    p = cloned("prunes_nothing")
    r = p / "r"
    push(p, {"x": "x\\n"}, "old"), git(r, "fetch", "-q", "origin"), git(p / "origin.git", "branch", "-qD", "old")
    git(r, "switch", "-q", "--detach"), commit(r, "own"), git(r, "tag", "light"), commit(r, "own2"), git(r, "tag", "-a", "-m", "x", "full")
    git(r, "switch", "-q", "main")
    for key in ("fetch.prune", "fetch.pruneTags", "remote.origin.prune", "remote.origin.pruneTags"):
        git(r, "config", key, "true")
    held = lambda d: git(d, "for-each-ref", "refs/tags", "refs/remotes/origin/old")
    push(p, {"one": "x\\n"})
    wtt(p, "update"), held(r)
    push(p, {"two": "x\\n"})
    wtt(p, "new", "w", cwd=r), held(r)
''')
