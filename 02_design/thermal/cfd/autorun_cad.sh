#!/bin/bash
# CFD of the real CAD after the raise (case ycad). Waits until 2600 MB is available for 90 s (3 checks), up to 4 hours,
# then starts the RAM watchdog (stops Fluent below 500 MB free) and runs the case. Stops the watchdog after.
cd "$(dirname "$0")"
END=$(( $(date +%s) + 14400 ))
avail() { powershell -NoProfile -Command "[int](Get-Counter '\Memory\Available MBytes').CounterSamples[0].CookedValue"; }
ok=0
while [ $(date +%s) -lt $END ]; do
  a=$(avail | tr -d '\r'); [ "$a" -ge 2600 ] && ok=$((ok+1)) || ok=0
  echo "$(date +%H:%M:%S) ycad: available $a MB (ok $ok/3)" >> autorun_cad.log
  [ $ok -ge 3 ] && break
  sleep 30
done
[ $ok -ge 3 ] || { echo "gave up: never 2600 MB in 4 hours" >> autorun_cad.log; exit 1; }
rm -f stop.flag
powershell -NoProfile -ExecutionPolicy Bypass -File watchdog.ps1 -LimitMB 500 > /dev/null 2>&1 &
sleep 5
./runcase.sh ycad ycad.msh 1500 0 >> autorun_cad.log 2>&1
touch stop.flag
echo "ycad $(grep -E '^iter' ycad_setup.log | tail -1 | cut -c1-140) converged=$(grep -c converged ycad_setup.log)" >> autorun_cad.log
tail -n 200 watchdog.log | grep STOPPED | tail -1 >> autorun_cad.log
echo ALLDONE >> autorun_cad.log
