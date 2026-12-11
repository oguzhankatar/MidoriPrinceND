#!/usr/bin/env bash
# PRINCE at five and six S-layers (2026-11-28), added after all three seeds learned at four S-layers (accuracy
# 0.538). Same Delta (DP) and protocol; r = total S-layers (split_rounds: r=5 -> 2 forward + 1 backward,
# r=6 -> 2 + 2, designer-symmetric). All runs are reported. Starts after "QUEUE 03 FINISHED".
set -u
PY=${PY:-python}
OUT=results_v2
LOG=queue_logs
mkdir -p "$LOG"
COMMON="--n-train 10000000 --n-val 1000000 --n-test 1000000 --epochs 20 --depth 10 --out $OUT"
DP=0x00000001,0x00000000
until grep -q "QUEUE 03 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () {
  local name=$1; shift
  echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m nd.train "$@" $COMMON > "$LOG/$name.log" 2>&1; then
    echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else
    echo "$(date -u +%FT%TZ) FAIL  $name (exit $?)" >> "$LOG/progress.txt"
  fi
}
for s in 0 1 2; do run prince_r5_dP_pair_s$s --cipher prince --rounds 5 --delta $DP --rep pair --seed $s --tag asym_2_1; done
for s in 0 1 2; do run prince_r6_dP_pair_s$s --cipher prince --rounds 6 --delta $DP --rep pair --seed $s --tag symmetric; done
echo "$(date -u +%FT%TZ) QUEUE 04 FINISHED" >> "$LOG/progress.txt"
