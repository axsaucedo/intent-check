"""What git knows: every version of the page, and what a commit says and changes."""
import os
import subprocess
from dataclasses import dataclass

from .page import Problem


@dataclass
class Commit:
    sha: str
    subject: str
    message: str
    # For each changed file its path, or the old and the new one, and its blobs before and after.
    changes: list


def git(root, *args, **more):
    # Without showRoot=true the owner's settings could hide what the first commit adds.
    done = subprocess.run(["git", "-C", root, "-c", "log.showRoot=true", *args], capture_output=True, **more)
    if done.returncode:
        raise Problem("git: " + done.stderr.decode("utf-8", "replace").partition("\n")[0])
    return done.stdout


def read_blobs(root, names):
    """The text of each blob, in the order of the names. One git process reads them all."""
    out, texts = git(root, "cat-file", "--batch", input="".join(f"{name}\n" for name in names).encode()), []
    while out:
        head, _, out = out.partition(b"\n")
        size = -1 if head.endswith(b" missing") else int(head.split()[-1])
        texts.append(out[:max(size, 0)].decode("utf-8", "replace"))
        out = out[size + 1:]
    return texts


def history(root, page):
    """Every version of the page git knows of, so that the number of a deleted intent is never given again."""
    try:
        # -m and --full-history also show what a merge or a merged branch had and dropped.
        log = git(root, "log", "--follow", "-m", "--full-history", "--no-show-signature", "--format=", "--raw", "--no-abbrev", "--", page)
    except (Problem, FileNotFoundError):
        return []  # no git, no repository, or no commit in it yet
    return read_blobs(root, {blob.decode() for line in log.splitlines() if line.startswith(b":") for blob in line.split()[2:4]})


def read_commits(root, rev):
    """One commit or a range, in the order of git log, each compared with its first parent."""
    folder = git(root, "rev-parse", "--show-prefix").decode().rstrip("\n") or "."
    # --no-walk keeps a single commit from bringing its parents. In a range git does not heed it.
    out = git(root, "log", "--no-walk", "-z", "--raw", "--no-abbrev", "-M", "--no-relative", "--diff-merges=first-parent",
              "--no-show-signature", "--encoding=UTF-8", "--format=%H%x00%s%x00%B%x00", "--end-of-options", rev, "--")
    commits, parts = [], iter(out.decode("utf-8", "replace").split("\0"))
    for part in parts:
        part = part.strip("\n")
        if part.startswith(":"):
            _, _, old, new, status = part.split()
            paths = [os.path.relpath(next(parts), folder) for _ in range(2 if status[0] in "RC" else 1)]
            commits[-1].changes.append((paths, old, new))
        elif part:
            commits.append(Commit(part, next(parts), next(parts), []))
    if not commits and ".." not in rev:
        raise Problem(f"{rev} is not a commit")
    return commits
