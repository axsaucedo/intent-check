# The checks of a copy, outside of the box, since they need ps, terminals and a disk image: checks.sh FOLDER [WORD]
# Only for the owner's own code. The checks build their environment from nothing and work in the copy's tmp.
cd "$1" && cargo build --release --locked --offline -j 2 2>&1 | tail -15 && .venv/bin/python check/run.py $2
