# RAM watchdog for the Fluent runs: every 3 s logs free RAM and the Fluent processes' memory; if free RAM falls below
# the limit, stops every Fluent process (and only those) and writes STOPPED to the log. Ends when stop.flag exists.
param([int]$LimitMB = 700)
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$log = Join-Path $dir 'watchdog.log'
$pat = '^(fluent|cx\d+|fl\d+|fl_mpi\d+|fluent_mpi.*|mpiexec|smpd|hydra_pmi_proxy)$'
while (-not (Test-Path (Join-Path $dir 'stop.flag'))) {
    $free = [int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1KB)
    $fp = Get-Process | Where-Object { $_.Name -match $pat }
    $fmb = [int](($fp | Measure-Object WorkingSet64 -Sum).Sum / 1MB)
    Add-Content $log ("{0:HH:mm:ss} free {1} MB, fluent {2} MB ({3} procs)" -f (Get-Date), $free, $fmb, @($fp).Count)
    if ($free -lt $LimitMB -and @($fp).Count -gt 0) {
        $fp | Stop-Process -Force
        Add-Content $log ("{0:HH:mm:ss} STOPPED: free RAM {1} MB below {2} MB" -f (Get-Date), $free, $LimitMB)
    }
    Start-Sleep -Seconds 3
}
