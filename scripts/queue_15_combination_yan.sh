#!/usr/bin/env bash
# Starts after "QUEUE 14 FINISHED": (a) criterion-matched combination test and deviance test for the networks of
# the feature-use analysis (five rounds: seeds 0, 2, 3 and the three depth-1 models; four rounds: seeds 0-2), col4
# tables from 2^32 pairs; (b) three networks trained with Yan et al.'s five-round DL input difference (0xa in s3, s9,
# s12), and their empirical N.
set -u
PY=${PY:-python}; LOG=queue_logs; OUT=results_v2; E=scripts.empirical_n
mkdir -p "$LOG"
until grep -q "QUEUE 14 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
ids () { $PY -c "import json;[print(r['run_id']) for r in map(json.loads,open('results_v2/results.jsonl')) if $1]" | tr -d '\r'; }
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b 76ba558c9c24 06eecbf436fb 29f89ab7eb28; do run comp2_r5_$m scripts.complement2 $m 5 21 32; done
for m in d817e57f25e8 76823cba3592 6c32ef4257ca; do run comp2_r4_$m scripts.complement2 $m 4 21 32; done
B="--n-val 1000000 --n-test 1000000 --out $OUT --n-train 10000000 --cipher midori64 --rounds 5 --delta 0x000a0000,0x0a00a000 --epochs 20 --rep pair --depth 10 --tag yan_delta"
for s in 0 1 2; do run yandelta_s$s nd.train $B --seed $s; done
for m in $(ids "r['tag']=='yan_delta'"); do run emp_r5_yan_$m $E neural:$m 5 000a00000a00a000 emp 4000 64 16384; done
echo "$(date -u +%FT%TZ) QUEUE 15 FINISHED" >> "$LOG/progress.txt"
