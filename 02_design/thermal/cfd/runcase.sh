#!/bin/bash
# runcase.sh <name> <mesh> <iters> <foil 0|1>: writes cfg.json and the journals, runs Fluent serial single precision
# at below-normal priority, and stops Fluent once the setup log says DONE.
cd "$(dirname "$0")"
N=$1; M=$2; IT=$3; FOIL=$4
python - "$N" "$M" "$IT" "$FOIL" <<'PY'
import json, sys, numpy as np
n, m, it, foil = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4] == '1'
g = np.load(m.replace('.msh', '_grid.npz'))
dx, dy, dz = np.diff(g['xe']), np.diff(g['ye']), np.diff(g['ze'])
V = (dx[:, None, None] * dy[None, :, None] * dz[None, None, :])[g['Z'] == 5].sum() * 1e-9
json.dump({'name': n, 'q_pi': float(__import__('os').environ.get('QPI', '0.75')), 'v_soc': float(V), 'h_bench': 10.0, 'iters': it, 'chunk': 50 if it >= 100 else it, 'tol': 0.01, 'foil': foil}, open('cfg.json', 'w'))
print('soc volume m3', V)
PY
echo "exec(open('C:/Users/kthch/AppData/Local/Temp/claude/s/004997047407/scratchpad/kc/cfd/fluent_case.py').read())" > run1.py
printf '/file/read-case %s\n/file/read-journal run1.py\n/exit yes\n' "$M" > run.jou
rm -f ${N}_setup.log
START=$(wc -l < watchdog.log)
F="/c/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe"
"$F" 3d -g -t0 -i run.jou > ${N}_fluent.log 2>&1 &
sleep 20
powershell -NoProfile -Command "Get-Process | Where-Object { \$_.Name -match '^(cx\d+|fl\d+)$' } | ForEach-Object { \$_.PriorityClass = 'BelowNormal' }" 2>/dev/null
while ! grep -q DONE ${N}_setup.log 2>/dev/null; do
  sleep 10
  if tail -n +$START watchdog.log | grep -q STOPPED; then echo "watchdog stopped it"; break; fi
  if ! powershell -NoProfile -Command "if (@(Get-Process | Where-Object { \$_.Name -match '^(cx\d+|fl\d+)$' -and -not \$_.HasExited }).Count) {exit 0} else {exit 1}"; then echo "fluent ended"; break; fi
done
sleep 5
powershell -NoProfile -Command "Get-Process | Where-Object { \$_.Name -match '^(fluent|cx\d+|fl\d+|fl_mpi\d+)$' } | Stop-Process -Force" 2>/dev/null
echo finished; tail -3 ${N}_setup.log
