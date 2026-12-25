# A fresh copy of the bench for one trial: prepare.sh NAME clean|planted [FILE...]  The files are added to the copy.
# FROM="RUN/PATH..." also takes what an earlier trial wrote.
set -eu
trials=tmp/trials
to=$trials/work/$1; from=$trials/bench/$2; shift 2
rm -rf "$to"; mkdir -p "$to"
# Not tmp, where checks of the bench may be running.
find "$from" -mindepth 1 -maxdepth 1 ! -name tmp -exec cp -Rc {} "$to/" \;
[ $# -eq 0 ] || cp "$@" "$to/"
g() { git -C "$to" -c user.name=t -c user.email=t@t -c commit.gpgsign=false -c core.hooksPath=/dev/null "$@"; }
[ -d "$to/.git" ] || g init -q -b main
grep -qx vendor/ "$to/.gitignore" 2>/dev/null || printf '\nvendor/\n.cargo/\n' >> "$to/.gitignore"
[ -z "${FROM:-}" ] || cp -R $(printf "$trials/work/%s " $FROM) "$to/"
g add -A; g commit -qm start
echo "$to"
