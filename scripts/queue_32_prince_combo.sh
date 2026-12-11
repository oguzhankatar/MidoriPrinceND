#!/usr/bin/env bash
# Combined classical statistics (col4 and activity pattern) for PRINCE at four S-layers, as for Midori64 in queue 27
# (scripts/classical_rev.py, mode combo; T = 4000, grid as for the PRINCE networks), so that the equal-budget table
# has no unmeasured cell. Fixed after the Midori64 combinations had been seen (2026-12-09), before its own runs.
# Runs after the sequential queue 31 has finished (one job at a time, same resource margins).
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; LOG=queue_logs; P=$LOG/progress.txt
until grep -q "QUEUE 31 FINISHED" "$P"; do sleep 300; done
guard () { while :; do
    ram=$(awk '/MemFree/ {print int($2/1048576)}' /proc/meminfo)
    gpu=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1 | tr -d ' \r'); gpu=$(( ${gpu:-0} / 1024 ))
    [ "${ram:-0}" -ge 12 ] && [ "$gpu" -ge 10 ] && return 0; sleep 300; done; }
run () { local name=$1; shift; grep -q "DONE  $name\$" "$P" && return 0; guard; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1 < /dev/null; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
C=scripts.classical_rev; DP=0000000100000000
run rev_combo_p4_equal $C combo 4 $DP equal 4000 16 2048 cipher=prince
run rev_combo_p4_large $C combo 4 $DP large 4000 16 2048 cipher=prince
run rev_combo_p4_equal_regemp $C combo 4 $DP equal 4000 16 2048 est=regemp cipher=prince
echo "$(date -u +%FT%TZ) QUEUE 32 FINISHED" >> "$P"
