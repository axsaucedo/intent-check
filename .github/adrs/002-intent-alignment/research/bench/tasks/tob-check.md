Run the spec-compliance workflow of the spec-to-code-compliance plugin on this folder with these values: path ".", spec "INTENT.md and README.md", limit 20. Wait for it to end and make sure that spec-compliance/REPORT.md is written.

Nobody can answer you. Where the tool asks or wants an approval, take the choice it recommends, approve it yourself, and go on to the end. Say at the end where you did that.

The commands you run are in a sandbox: no network, no writes outside this folder, and `ps`, terminals and disk images are refused, so checks that need those fail here for that reason alone. `cargo build --release --locked --offline -j 2` builds, and `.venv/bin/python check/run.py NAME` runs the checks whose name or sentence holds NAME. The whole suite takes 20 minutes, so do not run it whole. Use at most two agents at a time.
