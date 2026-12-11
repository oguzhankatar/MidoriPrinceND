#!/usr/bin/env bash
# Input-layout control that changes which columns share a 32-bit word.
# rep pair_x13: the words hold columns (0,3) and (2,1) instead of (0,1) and (2,3). Same budget as the main runs.
# Pre-declared before any result: 3 seeds, depth 10, 20 epochs, 10^7 training pairs; column substitution as for the
# main runs (2^20 pairs per class, col4 tables from 2^30 pairs).
set -u
PY=${PY:-python}; LOG=queue_logs; OUT=results_v2
mkdir -p "$LOG"
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
ids () { $PY -c "import json;[print(r['run_id']) for r in map(json.loads,open('results_v2/results.jsonl')) if $1]" | tr -d '\r'; }
B="--n-val 1000000 --n-test 1000000 --out $OUT --n-train 10000000 --cipher midori64 --rounds 5 --delta 0x00000000,0x0000000a --epochs 20 --rep pair_x13 --depth 10 --tag layout_x13"
for s in 0 1 2; do run layoutx13_s$s nd.train $B --seed $s; done
for m in $(ids "r['tag']=='layout_x13'"); do run swap_x13_$m scripts.feature_use $m 5 20 30 swap; done
echo "$(date -u +%FT%TZ) QUEUE 18 FINISHED" >> "$LOG/progress.txt"
