Use the backfill command of the spec-kit-sync plugin for this whole program as one feature: write `specs/001-wtt/spec.md` from the code, the checks and the documents. Leave out `vendor/`.

Nobody can answer you. Where the tool asks or wants an approval, take the choice it recommends, approve it yourself, and go on to the end. Say at the end where you did that.

The commands you run are in a sandbox: no network, no writes outside this folder, and `ps`, terminals and disk images are refused, so checks that need those fail here for that reason alone. `cargo build --release --locked --offline -j 2` builds, and `.venv/bin/python check/run.py NAME` runs the checks whose name or sentence holds NAME. The whole suite takes 20 minutes, so do not run it whole. Use at most two agents at a time.
