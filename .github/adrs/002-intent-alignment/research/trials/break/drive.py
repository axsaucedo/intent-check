"""drive.py base            all checks of all entries on the unbroken program
drive.py ID [ID...]      apply, build, run the checks of the entry
drive.py ID+NAME,NAME    the same with these checks instead"""
import json, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from breaks import B

ROOT, W, LOG = HERE.parent, HERE / f"copy-{time.strftime('%H%M%S')}", HERE / "log"
LOG.mkdir(exist_ok=True)

SENTENCES = {}
for f in sorted((ROOT / "check").glob("*.py")):
    for what, name in re.findall(r'^@check\("\w+", "(.*)"\)\ndef (\w+)\(', f.read_text(), re.M):
        SENTENCES[name] = what

LAND = [n for n in SENTENCES if n.startswith("land_")]
UPDATE = [n for n in SENTENCES if n.startswith("update_") and n != "update_hangs"]
NEW = [n for n in SENTENCES if n.startswith("new_")]
RESTORE = """remove_and_restore kill_restore restore_parts restore_after_work restore_refused submodule operations other_shapes
    merge_autostash short_reflogs moved_repository moved_repository_relative copied_repository branch_held branch_in_other_case
    note_from_before nothing_held_after parent_is_a_file both_copies merge_in_trash forms screen_trash""".split()
SLOW = "nothing_lost kill_remove kill_restore land_killed land_killed_writing".split()
E = {
    "1": "lists_all names odd_names walk current_folder bare submodule_cwd one_repo broken operation_branch detached_unborn counts ahead_behind which_main main_ahead missing fields list_text screen_facts".split(),
    "2": "histories diverged main_ahead which_main other_states partial_clone clean land_states screen_facts screen_clean".split(),
    "3": NEW + ["screen_new", "screen_empty"],
    "5": "file_blockers commit_blockers operation_blockers fixed_blockers unknown blockers twins forms branch_stays two_at_once kill_remove deinit_submodule left_behind left_behind_or_rewritten merge_in_trash repository_inside_named status_fails reftable nothing_lost screen_remove".split(),
    "6": "clean look_effects reftable nothing_lost screen_clean".split(),
    "7": "size list_text fields screen_facts screen_names_first".split(),
    "10": LAND + ["screen_land"],
    "11": RESTORE,
    "12": "diff diff_shapes screen_diff".split(),
    "13": ["fields", "usage", "look_plain", "shell"] + RESTORE,
    "17": "restore_refused restore_after_work restore_parts branch_held branch_in_other_case parent_is_a_file copied_repository screen_trash".split(),
    "18": UPDATE + LAND + ["new_event"],
    "19": "update_prunes_nothing update_event update_states update_odd new_event new_stops".split(),
    "slow": SLOW,
    "20": "land_conflict land_in_the_way land_shapes land_settings land_event land_origins screen_land".split(),
}


E["18"] = "land_event land_origins land_main_elsewhere land_states land_shapes update_event update_states update_all new_event".split()
E["13"] = "fields usage look_plain shell go forms remove_and_restore restore_refused restore_after_work".split()
if "slow" not in sys.argv:
    E = {k: [n for n in v if n not in SLOW] for k, v in E.items()}


def fresh():
    if not W.exists():
        W.mkdir()
        for d in ("check", "vendor", ".cargo", "target"):
            subprocess.run(["cp", "-Rcp", ROOT / d, W / d], check=True)
        for f in ("Cargo.toml", "Cargo.lock"):
            shutil.copy2(ROOT / f, W / f)
        (W / "src").mkdir()
    for f in (ROOT / "src").iterdir():
        shutil.copy(f, W / "src" / f.name)


def apply(k):
    where = []
    for f, a, b in B[k]:
        p = W / "src" / f
        s = p.read_text()
        assert s.count(a) == 1, (k, f, s.count(a))
        where.append(f"src/{f}:{s[: s.index(a)].count(chr(10)) + 1}")
        p.write_text(s.replace(a, b))
    return where


def build():
    r = subprocess.run("cargo build --release --locked --offline -j 2".split(), cwd=W, capture_output=True, text=True)
    return r.returncode, r.stderr


def one(name):
    t = time.time()
    word = f"{name} {SENTENCES[name]}"
    r = subprocess.run([ROOT / ".venv/bin/python", "check/run.py", word], cwd=W, capture_output=True, text=True)
    out = r.stdout + r.stderr
    assert "\n1 checks, " in out, out[-800:]
    fail = next((l.strip() for l in out.splitlines() if re.match(r"\s+line ", l)), "")
    return r.returncode == 0, fail, time.time() - t, out


def main(what):
    k, _, names = what.partition("+")
    fresh()
    where = [] if k == "base" else apply(k)
    t = time.time()
    real, ours = W / "target/release/wtt", HERE / f"wtt-{k}"
    if ours.exists():
        real.unlink(missing_ok=True), shutil.copy2(ours, real)
        code, err = 0, ""
    else:
        code, err = build()
    print(f"== {k} {where} build {'ok' if code == 0 else 'FAILS'} {time.time() - t:.0f} s", flush=True)
    if code or "warning: unused" in err:
        print(err[-1500:])
    if code:
        return
    if k != "base":
        ours.exists() or shutil.copy2(real, ours)
    base = json.loads((LOG / "base.json").read_text()) if (LOG / "base.json").exists() else {}
    names = names.split(",") if names else list(dict.fromkeys(n for e in E.values() for n in e)) if k == "base" else E[re.match(r"\d+", k)[0]]
    file = LOG / f"{k}.json"
    got = json.loads(file.read_text()) if file.exists() else {}
    names = sorted((n for n in names if k == "base" or n not in got), key=lambda n: base.get(n, [0, 0, 0])[2])
    for n in names:
        if "first" in sys.argv and any(not v[0] and base[c][0] for c, v in got.items()):
            break
        ok, fail, s, out = one(n)
        got[n] = [ok, fail, round(s, 1)]
        if not ok and k != "base" and base[n][0]:
            real.unlink(), shutil.copy2(HERE / "wtt-base", real)
            again = one(n)
            real.unlink(), shutil.copy2(HERE / f"wtt-{k}", real)
            if not again[0]:
                base[n] = [False, again[1], round(again[2], 1)]
                (LOG / "base.json").write_text(json.dumps(base, indent=1))
                print(f"   {n} fails without the break too: {again[1][-200:]}", flush=True)
        file.write_text(json.dumps(got, indent=1))
        with open(LOG / f"{k}.txt", "a") as f:
            f.write(out)
        if not ok and (k == "base" or base.get(n, [True])[0]):
            print(f"   FAIL {n} ({s:.0f} s): {fail[:230]}", flush=True)
    late = [n for n in names if k != "base" and n not in base]
    print(f"   {len(names)} checks run, {time.time() - t:.0f} s; also failing without the break: {[n for n in names if not base.get(n, [True])[0]]}" + (f"; NO BASE: {late}" if late else ""), flush=True)


for what in sys.argv[1:]:
    what in ("first", "slow") or main(what)
shutil.rmtree(W, ignore_errors=True)
