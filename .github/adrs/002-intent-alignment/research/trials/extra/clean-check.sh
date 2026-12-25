# Four findings of the plain agent on the clean program, tried by hand.
W=~/Programming/agentic/intent-log/tmp/trials/bench/clean/target/release/wtt; X=~/Programming/agentic/intent-log/tmp/trials/tmp/extra2; rm -rf "$X"; mkdir -p "$X"
export GIT_CONFIG_GLOBAL=~/Programming/agentic/intent-log/tmp/trials/home/gitconfig HOME=$X WTT_ROOT=$X
cd "$X"
mk() { git init -q -b "$2" "$1"; echo a > "$1/a"; git -C "$1" add a; git -C "$1" commit -q -m one; }
echo "finding 2: a commit dropped by git reset goes without being named"
mk r main; "$W" new w --repo "$X/r" > /dev/null; T=$X/r/.github/worktrees/w
echo only-here > "$T/b"; git -C "$T" add b; git -C "$T" commit -qm precious; C=$(git -C "$T" rev-parse HEAD); git -C "$T" reset -q --hard HEAD~1
"$W" remove r/w --json | tr ',' '\n' | grep -E 'forced|blockers'; echo "exit $?"
"$W" trash --purge --days 0 > /dev/null; echo "still held by a ref: $(git -C r for-each-ref --contains $C | wc -l | tr -d ' ')"
echo "finding 8 and 9: message for a main called trunk, and the hook prepare-commit-msg"
mk t trunk; git -C t config init.defaultBranch trunk; git init -q --bare o.git -b trunk; git -C t remote add origin "$X/o.git"; git -C t push -q origin trunk; git -C t remote set-head origin trunk
"$W" new w --repo "$X/t"; echo 1 > t/.github/worktrees/w/c; git -C t/.github/worktrees/w add c; git -C t/.github/worktrees/w commit -qm c
printf '#!/bin/sh\necho "from the hook" >> "$1"\n' > t/.git/hooks/prepare-commit-msg; chmod +x t/.git/hooks/prepare-commit-msg
git clone -q t g; git -C g fetch -q origin w:w; cp t/.git/hooks/prepare-commit-msg g/.git/hooks/; git -C g merge -q --no-ff --no-edit w; echo "git:"; git -C g log -1 --format=%B
"$W" land t/w; echo "wtt:"; git -C t log -1 --format=%B
echo "finding 12: go picks one where two fit"
mk shop main; "$W" new login --repo "$X/shop" > /dev/null; "$W" go sho; echo "exit $?"
echo "finding 1: an interrupt while main is written"
mk big main; "$W" new w --repo "$X/big" > /dev/null; T=$X/big/.github/worktrees/w
python3 -c "
import os
for i in range(6000): open('$T/f%05d'%i,'w').write('x'*20000)"
git -C "$T" add .; git -C "$T" commit -qm many
set -m
"$W" land big/w > land.txt 2>&1 & P=$!
for i in $(seq 1 3000); do n=$(ls big | wc -l); [ "$n" -gt 200 ] && break; sleep 0.01; done
kill -INT -- -$P; wait $P; echo "exit $?"; head -5 land.txt
echo "files in main: $(ls big | grep -c '^f'), main: $(git -C big log -1 --format=%s), status lines: $(git -C big status --short | wc -l | tr -d ' ')"
"$W" land big/w 2>&1 | head -4
