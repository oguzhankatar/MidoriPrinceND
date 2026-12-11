#!/usr/bin/env bash
# Evaluation of the second-phase networks (queue_26a/26b_second_phase_training.sh), fixed before the first evaluation
# (2026-12-09). Runs alongside the training: every 10 minutes scripts/rev_eval_select.py lists the pending jobs of the
# runs finished so far (empirical N, six-round per-key moments, checkpoint selection; protocols in its docstring);
# each job is attempted once. After both training workers have finished and no job is pending: scripts/mixture_n.py
# (key-mixture N, including the new six-round per-key records), scripts/liu_diagnostics.py and the run summary.
# Below-normal priority, two CPU threads.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; LOG=queue_logs; P=$LOG/progress.txt
mkdir -p "$LOG"
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
declare -A tried
while true; do
  fin=0; grep -q "QUEUE 26A FINISHED" "$P" && grep -q "QUEUE 26B FINISHED" "$P" && fin=1
  n=0
  while read -r name args; do
    [ -z "$name" ] && continue
    [ -n "${tried[$name]:-}" ] && continue
    tried[$name]=1; n=$((n+1))
    run "$name" $args < /dev/null
  done < <($PY -m scripts.rev_eval_select 2>> "$LOG/rev_eval_select.err")
  if [ $n -eq 0 ]; then
    [ $fin -eq 1 ] && break
    sleep 600
  fi
done
run rev_mixture_n scripts.mixture_n
run rev_liu_diagnostics scripts.liu_diagnostics
$PY -m scripts.rev_eval_select --summary > "$LOG/rev_eval_summary.txt" 2>&1
echo "$(date -u +%FT%TZ) QUEUE 28 FINISHED" >> "$P"
