# Make the two small projects of WALKTHROUGH.md anew, in tmp/till and tmp/phactory. Run it from the top of this repository.
set -e
rm -rf tmp/till tmp/phactory
mkdir -p tmp/till/tests tmp/till/data tmp/phactory

# phactory's page and workflows as they were on 24 December 2026, frozen in this repository. The page has no ids yet.
cp -R tests/real/adrs tests/real/tests tmp/phactory
cat > tmp/phactory/intents.toml <<'END'
page = "adrs/features.md"
tests = "tests/workflows/*.wf"

[programs]
tmux = "tmuxcopy"
END

# A made-up till that adds prices up, with a history in git.
cd tmp/till
save() { git add -A; git -c user.name=Demo -c user.email=demo@example.org commit -q -m "$1"; }
git init -q -b main
cat > intents.toml <<'END'
page = "intents.md"
tests = "tests/*.sh"
run = "sh {path}"

[programs]
bc = "| bc)"
END
cat > intents.md <<'END'
# The till

## Adding up

| Id | What you can do, and why | How | Proof |
|---|---|---|---|
| adding-1 | Add prices up, so that nobody has to do it in the head. | `sh till.sh add 1.20 3.40` | `t01`, `t04` |
| adding-2 | Print a receipt with the total, for the customer to check. | `sh till.sh receipt FILE` | `t03` |

## Paying

| Id | What you can do, and why | How | Proof |
|---|---|---|---|
| paying-1 | Take a card, for people without coins. | not built | None. |
END
printf 'bread 2.40\nmilk 1.15\n' > data/items.txt
printf 'bread 2.40\nmilk 1.15\ntotal 3.55\n' > data/receipt.txt
save "docs: say what the till is for"

cat > till.sh <<'END'
case $1 in
add) shift; printf '%s\n' "$@" | awk '{ s += $1 } END { printf "%.2f\n", s }' ;;
receipt) awk '{ s += $2; print } END { printf "total %.2f\n", s }' "$2" ;;
esac
END
cat > tests/t01-add.sh <<'END'
# ref: program bc
sleep 1  # so that there is time to see it run
want=$(echo "1.20 + 3.40 + 10" | bc)
[ "$(sh till.sh add 1.20 3.40 10)" = "$want" ]
END
cat > tests/t04-nothing-to-add.sh <<'END'
# ref: own
[ "$(sh till.sh add)" = "0.00" ]
END
save "feat: add prices up

Intent: adding-1"

cat > tests/t03-receipt.sh <<'END'
# ref: recording data/receipt.txt
sh till.sh receipt data/items.txt | diff data/receipt.txt -
END
printf '# ref: own\nsleep 0\n' > tests/t05-speed.sh
save "test: compare a receipt with a recorded one"

cat > till.sh <<'END'
case $1 in
add) shift; printf '%s\n' "$@" | awk '{ s += $1 } END { printf "%.2f\n", s }' ;;
receipt) awk '{ s += $2; print } END { printf "total %.2f\n", s }' "$2" ;;
change) echo "$2 $3" | awk '{ printf "%.2f\n", $1 - $2 }' ;;
esac
END
cat > tests/t02-change.sh <<'END'
# ref: program bc
[ "$(sh till.sh change 5 1.20)" = "3.80" ]
END
echo '| paying-2 | Say how much change to give back when somebody pays with a note. | `sh till.sh change 5 1.20` | `t02` |' >> intents.md
save "feat: give change

Intent: paying-2, paying-9"

echo '# Prices are in euros.' >> till.sh
save "docs: say what the prices are in"
echo "made tmp/till and tmp/phactory"
