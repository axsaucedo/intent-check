"""What git knows: every version of the page, and what a commit says and changes."""
import subprocess

from .page import Problem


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
