#!/usr/bin/env bash
# Pre-declared optimisation study for the configurations that did not learn (all runs reported). Delta_L at five
# rounds: depth 1 (seeds 0-2); 40 epochs with fresh data (seeds 0-2). PRINCE at five S-layers: depth 1 (seeds 0-2);
# depth 10 with a 4x lower learning rate and 40 epochs (seeds 0-2). Starts after "QUEUE 06 FINISHED".
set -u
PY=${PY:-python}; OUT=results_v2; LOG=queue_logs
mkdir -p "$LOG"
DL=0x00000000,0x00000002; DP=0x00000001,0x00000000
until grep -q "QUEUE 06 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
B="--n-val 1000000 --n-test 1000000 --out $OUT --n-train 10000000 --rep pair"
for s in 0 1 2; do run dl_r5_depth1_s$s nd.train $B --cipher midori64 --rounds 5 --delta $DL --depth 1 --epochs 20 --seed $s --tag opt_dl_depth1; done
for s in 0 1 2; do run dl_r5_stream40_s$s nd.train_stream --rounds 5 --delta $DL --epochs 40 --seed $s --tag opt_dl_stream40 --out $OUT; done
for s in 0 1 2; do run prince_r5_depth1_s$s nd.train $B --cipher prince --rounds 5 --delta $DP --depth 1 --epochs 20 --seed $s --tag opt_prince_depth1; done
for s in 0 1 2; do run prince_r5_lowlr40_s$s nd.train $B --cipher prince --rounds 5 --delta $DP --depth 10 --epochs 40 --lr-high 5e-4 --lr-low 2.5e-5 --seed $s --tag opt_prince_lowlr40; done
echo "$(date -u +%FT%TZ) QUEUE 09 FINISHED" >> "$LOG/progress.txt"
