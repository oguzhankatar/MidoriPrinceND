#!/usr/bin/env bash
# Part B of queue_10_analysis_replication.sh again. There the run identifiers read from Python output kept a
# trailing carriage return (Windows), so these 19 jobs failed at start without computing anything. Same arguments, except that the
# five Delta_L runs of tag liu_delta (none passed the success rule) are not repeated.
# Starts after "QUEUE 10 FINISHED".
set -u
PY=${PY:-python}; LOG=queue_logs; E=scripts.empirical_n
mkdir -p "$LOG"
until grep -q "QUEUE 10 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
ids () { $PY -c "import json;[print(r['run_id']) for r in map(json.loads,open('results_v2/results.jsonl')) if $1]" | tr -d '\r'; }
for m in $(ids "r['tag']=='rep_diff' and r['rounds']==4"); do run emp_r4_$m $E neural:$m 4 a emp 20000 1 24; done
for m in $(ids "r['tag'] in ('rep_diff','long_stream40','liu_delta_confirm') and r['rounds']==5"); do run emp_r5_$m $E neural:$m 5 a emp 4000 256 32768; done
echo "$(date -u +%FT%TZ) QUEUE 11 FINISHED" >> "$LOG/progress.txt"
