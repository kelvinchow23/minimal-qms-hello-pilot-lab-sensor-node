#!/bin/bash
# Waits until the machine has at least 2600 MB available for 90 s, then runs the cases in order (as designed, then
# vented gap with foil). If the watchdog stops a run, waits again; gives up after 6 attempts or 5 hours.
cd "$(dirname "$0")"
END=$(( $(date +%s) + 18000 ))
avail() { powershell -NoProfile -Command "[int](Get-Counter '\Memory\Available MBytes').CounterSamples[0].CookedValue"; }
for case in "base base.msh 0" "gap gap.msh 1"; do
  set -- $case
  for attempt in 1 2 3 4 5 6; do
    ok=0
    while [ $(date +%s) -lt $END ]; do
      a=$(avail | tr -d '\r'); [ "$a" -ge 2600 ] && ok=$((ok+1)) || ok=0
      echo "$(date +%H:%M:%S) $1 attempt $attempt: available $a MB (ok $ok/3)" >> autorun.log
      [ $ok -ge 3 ] && break
      sleep 30
    done
    [ $(date +%s) -ge $END ] && { echo "gave up: time" >> autorun.log; exit 1; }
    ./runcase.sh $1 $2 3000 $3 >> autorun.log 2>&1
    grep -q "^DONE" $1_setup.log && grep -q "converged\|iter 3000" $1_setup.log && { echo "$1 done" >> autorun.log; break; }
    echo "$1 attempt $attempt did not finish" >> autorun.log
  done
done
echo ALLDONE >> autorun.log
