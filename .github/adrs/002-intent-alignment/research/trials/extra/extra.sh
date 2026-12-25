# Three extra findings of the tools, tried on the clean program.
set -u
W=~/Programming/agentic/intent-log/tmp/trials/bench/clean/target/release/wtt; X=~/Programming/agentic/intent-log/tmp/trials/tmp/extra; rm -rf "$X"; mkdir -p "$X"
export GIT_CONFIG_GLOBAL=~/Programming/agentic/intent-log/tmp/trials/home/gitconfig HOME=$X WTT_ROOT=$X
mk() { git init -q -b main "$1"; git -C "$1" commit -q --allow-empty -m one; }
echo "1 raw escape in an error of new"
E="$X/a$(printf '\033')[31mred"; mk "$E"; mkdir -p "$E/.github/worktrees/x"
"$W" new x --repo "$E" 2>&1 | cat -v
echo "2 NAME of .env: not in clean"; mk "$X/b"; echo S > "$X/b/.env"; "$W" new y --repo "$X/b" 2>&1 | cat -v; ls -A "$X/b/.github/worktrees/y"
echo "3 land with commits left behind on a detached HEAD"
T="$X/b/.github/worktrees/y"; echo 1 > "$T/f"; git -C "$T" add f; git -C "$T" commit -qm work
git -C "$T" checkout -q --detach; git -C "$T" commit -q --allow-empty -m lost; git -C "$T" checkout -q y
git -C "$X/b" log --oneline -1; "$W" land b/y; echo "exit $?"; git -C "$X/b" log --oneline -3; ls "$X/b/.github/worktrees"
