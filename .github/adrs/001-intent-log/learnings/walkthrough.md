# Learnings: the walkthrough

- 2026-12-25: The page is its own script. `render.py` runs the command blocks of `WALKTHROUGH.md` in one shell and draws what they print, so a command that fails or a picture of something else cannot stay unseen. It does not read the words around them.
- 2026-12-25: Those words were wrong. In steps 1, 3 and 5 the texts for right, broken and the caption stood in each other's place, while every command worked. A worker who had not written the page found it by following it. The writer had only looked at the pictures.
- 2026-12-25: The writer had guessed the line number of a mistake, 18, and the picture said 16.
- 2026-12-25: The recipe for a real project had run for the writer, who knew to name the folder `tests` and which programs count. Followed to the letter it gave 161 intents proved by nothing, and nothing warned that the `tests` pattern matches no file. A warning there would be a good first change after version 1.
- 2026-12-25: The reader did not know what outside, own and nothing mean when they first came up. The README explains them, and the page now does too.
- 2026-12-25: A glob in a `git -C` command is expanded in the folder of the shell and not in the one git works in. One commit went in without its pictures and was made anew before it was pushed.
