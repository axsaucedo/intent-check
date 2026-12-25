# Runs the trials in the list, two lanes at most. A line: name|from|files|take|needs|options|task
B=.github/adrs/002-intent-alignment/research/bench; T=tmp/trials
one() {
  IFS='|' read -r name from files take needs opts task <<E
$1
E
  while [ -n "$needs" ] && [ ! -e "$T/runs/$needs/seconds.txt" ]; do sleep 10; done
  [ "$from" = ready ] || FROM="$take" sh $B/prepare.sh $name $from $files || return 0
  sh $B/session.sh $name $T/work/$name $B/tasks/$task.md $opts
}
lane() { while IFS= read -r l; do [ -z "$l" ] || one "$l" < /dev/null; done < "$1"; }
lane $T/tmp/lane1.txt & lane $T/tmp/lane2.txt & wait
lane $T/tmp/last.txt
echo ALL ENDED
