#!/usr/bin/env bash
# Training controls (pre-declared; every run is reported).
# A) Difference-only representation (input C xor C' only): five rounds seeds 0-4, four rounds seeds 0-2.
# B) Confirmatory Delta_L runs at five rounds, seeds 5-9 (decision rule fixed beforehand: test-set success rule).
# C) Longer training on fresh data: 40 epochs x 10^7 new pairs per epoch, five rounds, Delta_A, seeds 0-2.
set -u
PY=${PY:-python}; OUT=results_v2; LOG=queue_logs
mkdir -p "$LOG"
DA=0x00000000,0x0000000a; DL=0x00000000,0x00000002
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
B="--n-val 1000000 --n-test 1000000 --epochs 20 --out $OUT --cipher midori64 --n-train 10000000 --depth 10"
for s in 0 1 2 3 4; do run diff_r5_s$s nd.train $B --rounds 5 --delta $DA --rep diff --seed $s --tag rep_diff; done
for s in 0 1 2; do run diff_r4_s$s nd.train $B --rounds 4 --delta $DA --rep diff --seed $s --tag rep_diff; done
for s in 5 6 7 8 9; do run dl_r5_s$s nd.train $B --rounds 5 --delta $DL --rep pair --seed $s --tag liu_delta_confirm; done
for s in 0 1 2; do run stream40_r5_s$s nd.train_stream --rounds 5 --delta $DA --epochs 40 --seed $s --tag long_stream40 --out $OUT; done
echo "$(date -u +%FT%TZ) QUEUE 06 FINISHED" >> "$LOG/progress.txt"
