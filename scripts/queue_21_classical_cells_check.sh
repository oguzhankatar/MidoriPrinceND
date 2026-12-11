#!/usr/bin/env bash
# Cross-check of the six-round col4 cells with tables from 10^7 and 5*10^6 pairs (queue_20_classical_cells.sh):
# Gaussian N_G from classical_baselines (prefix mode, 2^28 pairs per class), an estimator independent of the trial
# protocol. Starts after "QUEUE 20 FINISHED"; below-normal priority, two CPU threads.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; LOG=queue_logs; P=$LOG/progress.txt; D6=0050000500000500
mkdir -p "$LOG"
until grep -q "QUEUE 20 FINISHED" "$P"; do sleep 30; done
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
run t3c_m6_cb2325 scripts.classical_baselines 6 $D6 23.25 28 prefix
run t3c_m6_cb2225 scripts.classical_baselines 6 $D6 22.25 28 prefix
echo "$(date -u +%FT%TZ) QUEUE 21 FINISHED" >> "$P"
