#!/usr/bin/env bash
# Resume after a manual stop on 2026-11-30 06:06 UTC: runs only the jobs of queue_09_train_optimisation.sh and
# queue_15_combination_yan.sh that had not finished (completed records are kept and not repeated).
set -u
PY=${PY:-python}; LOG=queue_logs; OUT=results_v2; E=scripts.empirical_n
mkdir -p "$LOG"
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
ids () { $PY -c "import json;[print(r['run_id']) for r in map(json.loads,open('results_v2/results.jsonl')) if $1]" | tr -d '\r'; }
# (a) remaining combination tests
run comp2_r5_29f89ab7eb28 scripts.complement2 29f89ab7eb28 5 21 32
for m in d817e57f25e8 76823cba3592 6c32ef4257ca; do run comp2_r4_$m scripts.complement2 $m 4 21 32; done
# (b) last pre-declared PRINCE optimisation run
B="--n-val 1000000 --n-test 1000000 --out $OUT --n-train 10000000 --rep pair"
run prince_r5_lowlr40_s2 nd.train $B --cipher prince --rounds 5 --delta 0x00000001,0x00000000 --depth 10 --epochs 40 \
    --lr-high 5e-4 --lr-low 2.5e-5 --seed 2 --tag opt_prince_lowlr40
# (c) networks with the DL input difference of Yan et al. and their empirical N
B="--n-val 1000000 --n-test 1000000 --out $OUT --n-train 10000000 --cipher midori64 --rounds 5 --delta 0x000a0000,0x0a00a000 --epochs 20 --rep pair --depth 10 --tag yan_delta"
for s in 0 1 2; do run yandelta_s$s nd.train $B --seed $s; done
for m in $(ids "r['tag']=='yan_delta'"); do run emp_r5_yan_$m $E neural:$m 5 000a00000a00a000 emp 4000 64 16384; done
echo "$(date -u +%FT%TZ) QUEUE 16 FINISHED" >> "$LOG/progress.txt"
