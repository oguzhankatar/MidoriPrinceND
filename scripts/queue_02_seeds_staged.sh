#!/usr/bin/env bash
# Five-round Midori64 (2026-11-28), added after seed 1 of the main configuration did not learn (validation accuracy
# about 0.500 for 20 epochs). Every run below is reported; no run replaces an earlier one.
# A) five further seeds of the unchanged configuration (success rate over 10 runs instead of 5);
# B) staged training: the five-round model warm-started from the four-round model of the same seed (own tag).
# Starts after queue_01_main.sh has written "QUEUE 01 FINISHED".
set -u
PY=${PY:-python}
OUT=results_v2
LOG=queue_logs
mkdir -p "$LOG"
COMMON="--n-train 10000000 --n-val 1000000 --n-test 1000000 --epochs 20 --depth 10 --out $OUT"
DA=0x00000000,0x0000000a
until grep -q "QUEUE 01 FINISHED" "$LOG/progress.txt"; do sleep 60; done

run () {
  local name=$1; shift
  echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m nd.train "$@" $COMMON > "$LOG/$name.log" 2>&1; then
    echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else
    echo "$(date -u +%FT%TZ) FAIL  $name (exit $?)" >> "$LOG/progress.txt"
  fi
}

for s in 5 6 7 8 9; do run m64_r5_dA_pair_s$s --cipher midori64 --rounds 5 --delta $DA --rep pair --seed $s --tag main; done

# 4-round checkpoints (results_v2, tag main) by seed
R4=(d817e57f25e8 76823cba3592 6c32ef4257ca bf17abeb10c0 198d21566c20)
for s in 0 1 2 3 4; do
  run m64_r5_dA_pair_staged_s$s --cipher midori64 --rounds 5 --delta $DA --rep pair --seed $s --tag staged_from_r4 --init $OUT/${R4[$s]}.pt
done
echo "$(date -u +%FT%TZ) QUEUE 02 FINISHED" >> "$LOG/progress.txt"
