#!/usr/bin/env bash
# Worker B of the second-phase training (see the header of queue_26a_second_phase_training.sh). Fixed and committed before any
# of its runs started.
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
# tier 1
for s in 0 1 2; do run liu_diff_r5_s$s nd.train $M --rounds 5 --delta $DL --rep diff --depth 10 --epochs 20 --seed $s --tag liu_delta_diff; done
for s in 0 1 2; do run pairdiff_r5_s$s nd.train $M --rounds 5 --delta $DA --rep pair_diff --depth 10 --epochs 20 --seed $s --tag grid_pairdiff; done
for s in 0 1 2; do run prince_r5_stream40_s$s nd.train_stream --cipher prince --rounds 5 --delta $DP --epochs 40 --seed $s --tag grid_stream40 --out $OUT; done
echo "$(date -u +%FT%TZ) QUEUE 26B TIER 1 FINISHED" >> "$P"
# tier 2
for s in 0 1 2; do run prince_r4_depth1_s$s nd.train $R --rounds 4 --delta $DP --rep pair --depth 1 --epochs 20 --seed $s --tag grid_depth1; done
for r in 5 4; do for s in 0 1 2; do run prince_r${r}_diff_s$s nd.train $R --rounds $r --delta $DP --rep diff --depth 10 --epochs 20 --seed $s --tag grid_diff; done; done
for r in 5 4; do for s in 0 1 2; do run prince_r${r}_pairdiff_s$s nd.train $R --rounds $r --delta $DP --rep pair_diff --depth 10 --epochs 20 --seed $s --tag grid_pairdiff; done; done
for s in 0 1 2; do run prince_r4_stream40_s$s nd.train_stream --cipher prince --rounds 4 --delta $DP --epochs 40 --seed $s --tag grid_stream40 --out $OUT; done
echo "$(date -u +%FT%TZ) QUEUE 26B TIER 2 FINISHED" >> "$P"
# tier 3
for s in 0 1 2; do run lowlr40_r4_s$s nd.train $M --rounds 4 --delta $DA --rep pair --depth 10 --epochs 40 --lr-high 5e-4 --lr-low 2.5e-5 --seed $s --tag grid_lowlr40; done
echo "$(date -u +%FT%TZ) QUEUE 26B FINISHED" >> "$P"
