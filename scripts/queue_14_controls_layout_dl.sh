#!/usr/bin/env bash
# Starts after "QUEUE 13 FINISHED":
# (a) input-layout control: five-round networks with the two 32-bit words of each ciphertext swapped (rep pair_swap;
#     depth 1, seeds 0-2; depth 10, seed 0), followed by column substitution;
# (b) six-round DL bias for the 16 values of K0[s13] (the cell left active by the first round of the six-round
#     distinguisher);
# (c) failed runs with test z >= 2 (Delta_L seeds 1, 3, 9; PRINCE six S-layers seed 2) on 2^27 pairs per class;
# (d) col4 behind the six-round prefix with 2000 trials per class.
set -u
PY=${PY:-python}; LOG=queue_logs; OUT=results_v2
mkdir -p "$LOG"
until grep -q "QUEUE 13 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
ids () { $PY -c "import json;[print(r['run_id']) for r in map(json.loads,open('results_v2/results.jsonl')) if $1]" | tr -d '\r'; }
B="--n-val 1000000 --n-test 1000000 --out $OUT --n-train 10000000 --cipher midori64 --rounds 5 --delta 0x00000000,0x0000000a --epochs 20 --rep pair_swap --tag layout_swap"
for s in 0 1 2; do run swaplayout_d1_s$s nd.train $B --depth 1 --seed $s; done
run swaplayout_d10_s0 nd.train $B --depth 10 --seed 0
for m in $(ids "r['tag']=='layout_swap'"); do run swap_layout_$m scripts.feature_use $m 5 20 30 swap; done
run dl_nibvals_r6_13 scripts.dl_keybits nibvals 6 31 13
for m in ad9b1630b102 896c418cb53d fcfea2976d11; do run big_r5dl_$m scripts.neural_bigeval $m 5 2 27; done
run big_p6_74cc1c18ed89 scripts.neural_bigeval 74cc1c18ed89 6 0000000100000000 27 cipher=prince
D6=0050000500000500
run emp_r6_cols_T2000 scripts.empirical_n classical:cols_nb:32:prefix 6 $D6 emp 2000 524288 16777216
echo "$(date -u +%FT%TZ) QUEUE 14 FINISHED" >> "$LOG/progress.txt"
