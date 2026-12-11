#!/usr/bin/env bash
# Worker A of the second-phase training (replaces the sequential order of queue_26_second_phase_training.sh, whose shell was
# stopped on 2026-12-08 after it had started yan_r5_s3; that run continues and is reported). Same runs and arguments as
# queue 26, re-ordered by priority and split over two workers (queue_26a, queue_26b) because the GPU is shared with
# other jobs; changes against queue 26: none of the runs is dropped, the order is: essential runs first, then the
# remaining cells of the data-complexity table, the four-round cells last. Fixed and committed before any of its runs started.
# Resume (2026-12-09, after an unexpected system restart at 05:55Z): run() skips names already marked DONE in the
# progress file; interrupted runs are repeated from the start.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; OUT=results_v2; LOG=queue_logs; P=$LOG/progress.txt
mkdir -p "$LOG"
DA=0x00000000,0x0000000a; DL=0x00000000,0x00000002; DY=0x000a0000,0x0a00a000; DP=0x00000001,0x00000000
run () { local name=$1; shift; grep -q "DONE  $name\$" "$P" && return 0; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
B="--n-val 1000000 --n-test 1000000 --out $OUT --n-train 10000000"
M="$B --cipher midori64"; R="$B --cipher prince"
while tasklist //FI "PID eq ${WAIT_PID:-0}" 2>/dev/null | grep -q python; do sleep 60; done
# tier 1
for s in 4 5 6; do run yan_r5_s$s nd.train $M --rounds 5 --delta $DY --rep pair --depth 10 --epochs 20 --seed $s --tag yan_delta_confirm --save-epochs; done
for s in 0 2; do run ckpt_main_r5_s$s nd.train $M --rounds 5 --delta $DA --rep pair --depth 10 --epochs 20 --seed $s --tag ckpt_main_rerun --save-epochs; done
for s in 3 4; do run prince_r5_s$s nd.train $R --rounds 5 --delta $DP --rep pair --depth 10 --epochs 20 --seed $s --tag asym_2_1; done
for s in 0 1 2; do run lowlr40_r5_s$s nd.train $M --rounds 5 --delta $DA --rep pair --depth 10 --epochs 40 --lr-high 5e-4 --lr-low 2.5e-5 --seed $s --tag grid_lowlr40; done
echo "$(date -u +%FT%TZ) QUEUE 26A TIER 1 FINISHED" >> "$P"
# tier 2
for s in 7 8 9; do run yan_r5_s$s nd.train $M --rounds 5 --delta $DY --rep pair --depth 10 --epochs 20 --seed $s --tag yan_delta_confirm --save-epochs; done
for s in 3 4; do run prince_r4_s$s nd.train $R --rounds 4 --delta $DP --rep pair --depth 10 --epochs 20 --seed $s --tag symmetric; done
run ckpt_main_r5_s3 nd.train $M --rounds 5 --delta $DA --rep pair --depth 10 --epochs 20 --seed 3 --tag ckpt_main_rerun --save-epochs
for s in 0 1 2; do run prince_r4_lowlr40_s$s nd.train $R --rounds 4 --delta $DP --rep pair --depth 10 --epochs 40 --lr-high 5e-4 --lr-low 2.5e-5 --seed $s --tag grid_lowlr40; done
echo "$(date -u +%FT%TZ) QUEUE 26A TIER 2 FINISHED" >> "$P"
# tier 3
for s in 0 1 2; do run stream40_r4_s$s nd.train_stream --cipher midori64 --rounds 4 --delta $DA --epochs 40 --seed $s --tag grid_stream40 --out $OUT; done
echo "$(date -u +%FT%TZ) QUEUE 26A FINISHED" >> "$P"
