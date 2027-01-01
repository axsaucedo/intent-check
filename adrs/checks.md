# The checks

Scope: `check.py`, `demo/`, `example/`, `docs/film.py`, `Makefile`

Whether a skill still works can only be seen by running an agent, which takes minutes and costs. So the repository checks by machine what it can, and says plainly that the rest is tried by hand. [docs/evidence.md](../docs/evidence.md) is the record of those trials.

## No automatic check runs an agent

`make test` runs `check.py`, which needs Python and git and nothing else. Its last check runs the others on a copy in a temporary folder with a mistake for each, since a check that can no longer be red says nothing. So a new check brings its mistake and raises the number there. `make check` asks Claude Code to validate the plugin and the marketplace file, which starts no agent. `make test-all` runs both and counts them together, and `make lint` reads the Python with ruff. Only `make run` starts an agent, and its help line says so.

Why: a check that costs is not run, and one that needs an account cannot run for everybody.

## A change of a skill is tried by hand, before and after

The skill is run on `demo/` and on a project whose faults are known, before the change and after it, and the commit or pull request says what was run and what came out.

Why: nothing else shows what a change of wording does.

## The demo is broken on purpose, and nothing in its folder says so

`demo/` is a notes program with five promises in `demo/INTENT.md` and four passing tests. Three faults are planted: `delete` never asks, `list --oldest` does nothing, and the test for `export` compares nothing. A fourth was found by the check itself: `export` onto the notes file wipes it. `check.py` fails when the tests of the demo fail and also when one of these four faults is gone.

Why: the agent reads the whole folder, so a note about the faults would give them away. And a demo that somebody mended in passing would show nothing.

## The example stands as the agent wrote it

`example/INTENT.md` and `example/INTENT-REPORT.md` are for jrpcx at commit `a0f31af`, unedited. `example/try.py` tries the problems of the report on the library itself. `check.py` does not follow the links inside these two pages, since they point into the library.

Why: an edited report would show what we think and not what the skill does.

## A film shows real output or says that it is a replay

`docs/film.py` runs the commands of the demo in a copy and draws what they print into `docs/demo.svg`, so that film cannot show what the demo does not do. `docs/film.gif` is a replay of one run of an agent, faster than it was, with the agent's own texts, and the README says so under it.

Why: a run of an agent cannot be repeated for free, and a film of commands can.
