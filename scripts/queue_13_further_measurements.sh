#!/usr/bin/env bash
# (a) empirical N of the four-round Delta_L networks with Delta_L pairs (earlier records used Delta_A pairs by
#     mistake); (b) col4 with tables from 5*10^6 real pairs (the number of real pairs among the networks' 10^7
#     training pairs); (c) col4 with Yan et al.'s five-round DL input difference; (d) PRINCE five S-layers: col4 with
#     tables from 10^7 pairs (Gaussian) and the failed networks on 2^27 pairs per class.
set -u
PY=${PY:-python}; LOG=queue_logs; E=scripts.empirical_n
mkdir -p "$LOG"
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
ids () { $PY -c "import json;[print(r['run_id']) for r in map(json.loads,open('results_v2/results.jsonl')) if $1]" | tr -d '\r'; }
for m in $(ids "r['tag'] in ('liu_delta','liu_delta_rep') and r['rounds']==4"); do run emp_r4dl_$m $E neural:$m 4 2 emp 20000 1 24; done
run emp_r5_cols_2225 $E classical:cols_nb:22.25 5 a emp 4000 256 32768
run emp_r5_cols_yan32 $E classical:cols_nb:32 5 000a00000a00a000 emp 4000 64 16384
run emp_r5_cols_yan2225 $E classical:cols_nb:22.25 5 000a00000a00a000 emp 4000 64 16384
run cb_p5_2325 scripts.classical_baselines 5 0000000100000000 23.25 28 cipher=prince
for m in $(ids "r['cipher']=='prince' and r['rounds']==5"); do run big_p5_$m scripts.neural_bigeval $m 5 0000000100000000 27 cipher=prince; done
echo "$(date -u +%FT%TZ) QUEUE 13 FINISHED" >> "$LOG/progress.txt"
