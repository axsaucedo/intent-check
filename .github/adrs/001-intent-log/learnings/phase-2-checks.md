# Learnings: the checks of phase 2

- 2026-12-24. One `git fast-import`, one `git log --raw -z` and one `git cat-file --batch` are enough to make a history of 41 commits and to say what each changed. A few more logs give the order of the ranges.
- 2026-12-24. Links go by the page as it is now, but tests are deleted and renamed. The README does not say whom an old commit belongs to when the page still names a deleted test. The check takes the name in the page as the link.
- 2026-12-24. Doorstop agrees with the plan on every kind of edit tried: a word, one letter's case, a second space, a full stop, an accent, how alone, and a word that goes from one cell to the other. A text that goes back to its old form is not suspect any more.
- 2026-12-24. The README does not say whether an underscore or an apostrophe ends a word in `finding`. On the real page this changes some scores, since code names stand in the How cells. The check uses only findings where both readings agree, and fails itself if one does not.
- 2026-12-24. Times under load say little: with a load average above 130 one check took between 12 and 43 seconds, most of it starting Python.
