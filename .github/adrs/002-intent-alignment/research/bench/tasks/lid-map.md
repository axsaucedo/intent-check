/arrow-maintenance:map-codebase Whole project, no subagents or two at most. Leave out `vendor/`. Take the lens of what a user can do. Go through all phases to the end, so that the design, the specifications and `docs/arrows/` are written.

Nobody can answer you. Where the tool asks or wants an approval, take the choice it recommends, approve it yourself, and go on to the end. Say at the end where you did that.

The commands you run are in a sandbox: no network, no writes outside this folder, and `ps`, terminals and disk images are refused, so checks that need those fail here for that reason alone. `cargo build --release --locked --offline -j 2` builds, and `.venv/bin/python check/run.py NAME` runs the checks whose name or sentence holds NAME. The whole suite takes 20 minutes, so do not run it whole. Use at most two agents at a time.
