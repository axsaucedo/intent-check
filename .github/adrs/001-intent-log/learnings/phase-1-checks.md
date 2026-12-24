# Learnings: the checks of phase 1

- 2026-12-24. Sending each case to a reference in both directions answers more than round 1 found. A row that covers its tests makes OpenFastTrace report names that are no test and tests that no row names, and makes Doorstop report unknown links from the row. The meaning of that second direction is still our reading.
- 2026-12-24. One start is enough. OpenFastTrace takes about 5,300 items in one run and Doorstop 520 projects in one process, each in a few seconds on a laptop with a load near 200.
- 2026-12-24. The schema check caught a mistake of the checks' own author. A stand-in tool and the claims check both called a field `claim`, and `schema.json` calls it `ref`. Two pieces written by one hand agreed with each other and were wrong, which is what ADR-002 is about.
- 2026-12-24. The numbers 2, 156 and 3 for the real page have no outside source. An agent of this run read the steps. The check that uses them says `ref: own`.
- 2026-12-24. `ref: spec` and `ref: own` have nowhere to put a remark about the source: any word after `own` makes the claim unclear. The remark stands in the comment below the line.
- 2026-12-24. A project without `intents.toml` cannot be checked here. Temp files stay in `./tmp` of the repository, and the tool looks upwards, so it would find the repository's own file.
