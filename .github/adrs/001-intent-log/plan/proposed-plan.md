# Proposed plan

Status: approved on 24 December 2026, in the owner's place, after a separate review.

The README describes every command and `schema.json` every JSON answer. Both are written before the code and are the contract between the workers. Python 3.11 or later, standard library only. Doorstop, `jsonschema` and OpenFastTrace are for the checks alone.

## How it is verified

Every check is one file in `tests/checks/`, runs the real `intents` program from outside across several steps, and has a `ref:` line by ADR-002. The project keeps its own twelve intents in `intents.md` and checks them with the tool.

- **Against the references:** random pages with planted mistakes, seeded, sent through converters to OpenFastTrace and Doorstop. All cases go to one OpenFastTrace run and one Doorstop process. The findings must be the same. Differences by design are in `tests/compare/known.md`, which the builder does not change.
- **Against real data:** the frozen page and its 220 workflows.
- **Against git:** commits in a throwaway repository, compared with what git itself says.

## Phases

From phase 3 on, holdout checks are written before the builder starts. In phases 1 and 2 they were not.

1. **The page and the links.** Features 1 to 6, 11 and 12. First a worker writes the checks, which fail. Then another builds until they pass. *Gate:* `make test` and `make lint` pass on main, and the real page prints back byte for byte.
2. **Time and commits.** Features 7 to 10, in the same order. *Gate:* all twelve intents have a passing check.
3. **The look.** ADR-003. The holdout checks and the ones for the exact colours are written first. A machine can check the colours, the marks and that plain output has none; only the owner can judge the rest. *Gate:* those checks pass, and a picture of each screen is looked at.
4. **Holdouts and close.** A worker who has not seen the code writes checks in `holdout/` from the README and the intents. What they find is fixed. *Gate:* holdouts pass, `REPORT.md` is written.

A phase is parked when its gate fails three times. A rule that both references contradict means the ADR is wrong, not the check.
