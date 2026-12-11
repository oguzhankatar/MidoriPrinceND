#!/usr/bin/env bash
# Timing of the classical table estimators on an unshared GPU (cost values are
# measured only when the GPU is free). Waits until the queues 26a, 26b, 27 and 28 have finished, then until
# the GPU utilisation has stayed below 5% for 20 consecutive samples 30 s apart (10 min), then runs
# scripts/timing_rev.py (which stores the nvidia-smi state before and after). The data complexities do not depend on
# GPU sharing (deterministic seeds); only times do.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; LOG=queue_logs; P=$LOG/progress.txt
for q in "QUEUE 26A FINISHED" "QUEUE 26B FINISHED" "QUEUE 27 FINISHED" "QUEUE 28 FINISHED"; do
  until grep -q "$q" "$P"; do sleep 300; done
done
ok=0
while [ $ok -lt 20 ]; do
  u=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits | head -1 | tr -d ' \r')
  if [ "${u:-100}" -lt 5 ]; then ok=$((ok+1)); else ok=0; fi
  sleep 30
done
echo "$(date -u +%FT%TZ) START timing_rev" >> "$P"
if $PY -m scripts.timing_rev > "$LOG/timing_rev.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  timing_rev" >> "$P"
else echo "$(date -u +%FT%TZ) FAIL  timing_rev" >> "$P"; fi
echo "$(date -u +%FT%TZ) QUEUE 29 FINISHED" >> "$P"
