#!/usr/bin/env bash
# Five-round Midori64 with the input difference Delta_L of Liu et al. (2026-11-28), added after the four-round
# control showed Delta_L slightly ahead of Delta_A. All five runs are reported and compared with the ten Delta_A runs.
# Starts after "QUEUE 02 FINISHED".
set -u
PY=${PY:-python}
OUT=results_v2
LOG=queue_logs
mkdir -p "$LOG"
COMMON="--n-train 10000000 --n-val 1000000 --n-test 1000000 --epochs 20 --depth 10 --out $OUT"
DL=0x00000000,0x00000002
until grep -q "QUEUE 02 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () {
  local name=$1; shift
  echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m nd.train "$@" $COMMON > "$LOG/$name.log" 2>&1; then
    echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else
    echo "$(date -u +%FT%TZ) FAIL  $name (exit $?)" >> "$LOG/progress.txt"
  fi
}
for s in 0 1 2 3 4; do run m64_r5_dL_pair_s$s --cipher midori64 --rounds 5 --delta $DL --rep pair --seed $s --tag liu_delta; done
echo "$(date -u +%FT%TZ) QUEUE 03 FINISHED" >> "$LOG/progress.txt"
