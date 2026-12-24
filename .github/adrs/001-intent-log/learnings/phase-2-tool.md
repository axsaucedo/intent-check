# Learnings of phase 2, the tool

- 2026-12-24. `git log --no-walk` shows one commit for `HEAD` and the whole range for `a..b`, in the order of `git log`. One command serves both, so the tool never has to tell them apart.
- 2026-12-24. The raw form of `git log` gives the blobs of the page before and after each commit. With one `git cat-file --batch` that makes three git processes for a range of any length.
- 2026-12-24. The owner's git settings can change an answer: `log.showRoot=false` hides what the first commit adds. The tool sets what it relies on.
- 2026-12-24. A deleted test is no longer in the folder, but the page may still name it or have it inside a range. The tool looks up the changed paths by the pattern of `tests`, as if the files were still there.
- 2026-12-24. When the page itself is renamed, its old name would look like a file of code and every intent as added with it. The tool lets git find the rename. In commits before a rename the page has another name, so rows added there are not seen.
- 2026-12-24. `prove --all` ends with 1 as long as one intent has no test, also when every test passes. On this project it does so until phase 2 has its checks.
- 2026-12-24. Two versions of the tool can be loaded in one process and asked the same 180,000 random things in seconds. That made it safe to shorten old code.
- 2026-12-24. The tool has 722 lines and not under 700. A shorter one would only have denser lines.
