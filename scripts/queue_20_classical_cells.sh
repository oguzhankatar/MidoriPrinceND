#!/usr/bin/env bash
# Remaining classical cells of the data-complexity comparison (2026-12-05). Same script and settings as the
# neighbouring cells; T per class as in the same column, except the six-round prefix (T = 1000 instead of 2000, to
# keep each run near 1.4 h) and PRINCE five S-layers (T = 1000, as col4). The product of cell marginals at six rounds
# (N_G 2^26.9) and at PRINCE five S-layers (N_G 2^28.3) is out of reach of the empirical protocol; for them the
# Gaussian N_G of the classical_baselines records is used. col4 with tables from 5*10^6 pairs at PRINCE five
# S-layers: Gaussian N_G, as the 10^7 cell next to it. GPU work; below-normal priority, two CPU threads.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; LOG=queue_logs; P=$LOG/progress.txt
mkdir -p "$LOG"
E=scripts.empirical_n; D4=000000000000000a; DP=0000000100000000; D6=0050000500000500
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
# quick cells
run t3_m4_cols2225   $E classical:cols_nb:22.25 4 $D4 emp 20000 1 24
run t3_m5_cells      $E classical:cells_nb:32   5 $D4 emp 4000 256 262144
run t3_p4_cols2225   $E classical:cols_nb:22.25 4 $DP emp 4000 16 2048 cipher=prince
run t3_p4_colbest    $E classical:col_best:32   4 $DP emp 4000 16 2048 cipher=prince
run t3_p4_cells      $E classical:cells_nb:32   4 $DP emp 4000 16 8192 cipher=prince
run t3_p5_cb2225     scripts.classical_baselines 5 $DP 22.25 28 cipher=prince
# PRINCE, five S-layers
run t3_p5_colbest    $E classical:col_best:32   5 $DP emp 1000 32768 4194304 cipher=prince
run t3_p5_activity   $E classical:activity:32   5 $DP emp 1000 32768 4194304 cipher=prince
# Midori64, six-round prefix
run t3_m6_colbest    $E classical:col_best:32:prefix    6 $D6 emp 1000 524288 33554432
run t3_m6_activity   $E classical:activity:32:prefix    6 $D6 emp 1000 524288 33554432
run t3_m6_cols2325   $E classical:cols_nb:23.25:prefix  6 $D6 emp 1000 524288 33554432
run t3_m6_cols2225   $E classical:cols_nb:22.25:prefix  6 $D6 emp 1000 524288 33554432
echo "$(date -u +%FT%TZ) QUEUE 20 FINISHED" >> "$P"
