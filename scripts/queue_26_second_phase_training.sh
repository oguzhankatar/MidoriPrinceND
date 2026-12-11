#!/usr/bin/env bash
# Second-phase training queue (fixed and committed before the first run, 2026-12-08; every run is reported).
# Part A, pre-declared confirmations and controls:
#   A1 Delta_DL (input difference of the five-round DL distinguisher), main configuration, seeds 3-9 (seven
#      confirmation runs; with seeds 0-2 ten runs), weights of every epoch kept for the checkpoint-selection study.
#   A2 Delta_L (Liu et al.) at five rounds with the difference-only input, seeds 0-2.
#   A3 Main configuration (Delta_A, five rounds) seeds 0, 2, 3 re-run with the weights of every epoch kept
#      (checkpoint-selection study; also a re-run check of the training).
#   A4 PRINCE main configuration, seeds 3 and 4, at four and five S-layers (with seeds 0-2 five runs each).
# Part B, the configurations of the data-complexity table not trained so far (seeds 0-2 each):
#   B1 one residual block, PRINCE four S-layers
#   B2 pair-and-difference input: Midori64 five rounds; PRINCE four and five S-layers
#   B3 difference-only input: PRINCE four and five S-layers
#   B4 40 epochs of fresh pairs: Midori64 four rounds; PRINCE four and five S-layers
#   B5 learning rate / 4 with 40 epochs on 10^7 pairs: Midori64 four and five rounds; PRINCE four S-layers
# The six-round (prefix) values of the new five-round Midori64 networks are measured by queue 27.
# Run at below-normal priority with two CPU threads.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; OUT=results_v2; LOG=queue_logs; P=$LOG/progress.txt
mkdir -p "$LOG"
DA=0x00000000,0x0000000a; DL=0x00000000,0x00000002; DY=0x000a0000,0x0a00a000; DP=0x00000001,0x00000000
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
B="--n-val 1000000 --n-test 1000000 --out $OUT --n-train 10000000"
M="$B --cipher midori64"; R="$B --cipher prince"
# Part A
for s in 3 4 5 6 7 8 9; do run yan_r5_s$s nd.train $M --rounds 5 --delta $DY --rep pair --depth 10 --epochs 20 --seed $s --tag yan_delta_confirm --save-epochs; done
for s in 0 1 2; do run liu_diff_r5_s$s nd.train $M --rounds 5 --delta $DL --rep diff --depth 10 --epochs 20 --seed $s --tag liu_delta_diff; done
for s in 0 2 3; do run ckpt_main_r5_s$s nd.train $M --rounds 5 --delta $DA --rep pair --depth 10 --epochs 20 --seed $s --tag ckpt_main_rerun --save-epochs; done
for s in 3 4; do run prince_r4_s$s nd.train $R --rounds 4 --delta $DP --rep pair --depth 10 --epochs 20 --seed $s --tag symmetric; done
for s in 3 4; do run prince_r5_s$s nd.train $R --rounds 5 --delta $DP --rep pair --depth 10 --epochs 20 --seed $s --tag asym_2_1; done
echo "$(date -u +%FT%TZ) QUEUE 26 PART A FINISHED" >> "$P"
# Part B
for s in 0 1 2; do run prince_r4_depth1_s$s nd.train $R --rounds 4 --delta $DP --rep pair --depth 1 --epochs 20 --seed $s --tag grid_depth1; done
for s in 0 1 2; do run pairdiff_r5_s$s nd.train $M --rounds 5 --delta $DA --rep pair_diff --depth 10 --epochs 20 --seed $s --tag grid_pairdiff; done
for r in 4 5; do for s in 0 1 2; do run prince_r${r}_pairdiff_s$s nd.train $R --rounds $r --delta $DP --rep pair_diff --depth 10 --epochs 20 --seed $s --tag grid_pairdiff; done; done
for r in 4 5; do for s in 0 1 2; do run prince_r${r}_diff_s$s nd.train $R --rounds $r --delta $DP --rep diff --depth 10 --epochs 20 --seed $s --tag grid_diff; done; done
for s in 0 1 2; do run stream40_r4_s$s nd.train_stream --cipher midori64 --rounds 4 --delta $DA --epochs 40 --seed $s --tag grid_stream40 --out $OUT; done
for r in 4 5; do for s in 0 1 2; do run prince_r${r}_stream40_s$s nd.train_stream --cipher prince --rounds $r --delta $DP --epochs 40 --seed $s --tag grid_stream40 --out $OUT; done; done
for r in 4 5; do for s in 0 1 2; do run lowlr40_r${r}_s$s nd.train $M --rounds $r --delta $DA --rep pair --depth 10 --epochs 40 --lr-high 5e-4 --lr-low 2.5e-5 --seed $s --tag grid_lowlr40; done; done
for s in 0 1 2; do run prince_r4_lowlr40_s$s nd.train $R --rounds 4 --delta $DP --rep pair --depth 10 --epochs 40 --lr-high 5e-4 --lr-low 2.5e-5 --seed $s --tag grid_lowlr40; done
echo "$(date -u +%FT%TZ) QUEUE 26 FINISHED" >> "$P"
