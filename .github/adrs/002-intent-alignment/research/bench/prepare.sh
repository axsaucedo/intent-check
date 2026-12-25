# A fresh copy of the bench for one trial: prepare.sh NAME clean|planted [FILE...]  The files are added to the copy.
set -eu
trials=tmp/trials
to=$trials/work/$1; from=$trials/bench/$2; shift 2
rm -rf "$to"; cp -Rc "$from" "$to"; rm -rf "$to/tmp"
[ $# -eq 0 ] || cp "$@" "$to/"
g() { git -C "$to" -c user.name=t -c user.email=t@t -c commit.gpgsign=false -c core.hooksPath=/dev/null "$@"; }
[ -d "$to/.git" ] || g init -q -b main
grep -qx vendor/ "$to/.gitignore" 2>/dev/null || printf 'vendor/\n.cargo/\n' >> "$to/.gitignore"
g add -A; g commit -qm start
echo "$to"
