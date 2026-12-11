#!/usr/bin/env bash
# Starts after "QUEUE 08 FINISHED" and "QUEUE 06 FINISHED":
# A) four-round empirical N again with the bootstrap interval of the first separated integer N (same arguments);
# B) empirical N of the control training runs (difference-only, longer training, confirmatory Delta_L) at 4/5 rounds;
# C) pre-declared deterministic replication of the six-round control without prefix (Delta_A, 2^28 pairs per class,
#    five-round models of seeds 0, 2, 3).
set -u
PY=${PY:-python}; LOG=queue_logs; E=scripts.empirical_n; D4=000000000a000000
mkdir -p "$LOG"
until grep -q "QUEUE 08 FINISHED" "$LOG/progress.txt" && grep -q "QUEUE 06 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
for m in d817e57f25e8 76823cba3592 6c32ef4257ca bf17abeb10c0 198d21566c20 98584dff8ecb 44f43ba25cd5 b6401ed86240 867fe4f4266c f45c3549e252 8f71f0a7a051 af25c087b9a0 e5e47228ccba 83143e226425; do run emp2_r4_$m $E neural:$m 4 a emp 20000 1 24; done
for s in cols_nb:32 activity:32 col_best:32 cells_nb:32 cols_nb:23.25 activity:23.25; do run emp2_r4_${s//:/_} $E classical:$s 4 a emp 20000 1 24; done
run emp2_r4_dl1 $E dl1 4 $D4 emp 4000 16 4096
run emp2_r4_dl2 $E dl2 4 $D4 emp 4000 16 4096
for m in $($PY -c "import json;[print(r['run_id']) for r in map(json.loads,open('results_v2/results.jsonl')) if r['tag']=='rep_diff' and r['rounds']==4]"); do run emp_r4_$m $E neural:$m 4 a emp 20000 1 24; done
for m in $($PY -c "import json;[print(r['run_id']) for r in map(json.loads,open('results_v2/results.jsonl')) if r['tag'] in ('rep_diff','long_stream40','liu_delta_confirm','liu_delta') and r['rounds']==5]"); do run emp_r5_$m $E neural:$m 5 a emp 4000 256 32768; done
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b; do run noprefix_r6_$m scripts.prepend_eval $m 6 0x00000000,0x0000000a 28 noprefix_r6_final; done
echo "$(date -u +%FT%TZ) QUEUE 10 FINISHED" >> "$LOG/progress.txt"
