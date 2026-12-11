#!/usr/bin/env bash
# Second-phase analyses that do not depend on new training (fixed and committed before the first run, 2026-12-08).
#   1 Classical table replications (scripts/classical_rev.py, mode reps; T = 2000 trials per class per replicate):
#     Jeffreys tables (the estimator of the study) and the regularised estimator regemp (pre-declared as the
#     regularised estimator; reg and regng are sensitivity variants with five replicates).
#   2 Combined classical statistics (mode combo; T = 4000): Delta_DL and Delta_A, equal and large budget.
#   3 Six rounds: col4 with tables estimated directly on six-round pairs with Delta_6 (Gaussian and empirical).
#   4 Score calibration of the nine successful main networks, the three Delta_DL networks and col4 (scripts/neural_rev.py).
#   5 Six rounds: 96 further keys for the three pre-declared networks and col4 (scripts/perkey_extra.py), then the
#     key-count sensitivity of N_mix (scripts/mixture_keys.py).
# Below-normal priority, two CPU threads.
# Resume (2026-12-09, after an unexpected system restart at 05:55Z): run() skips names already marked DONE in the
# progress file; interrupted runs are repeated from the start.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; LOG=queue_logs; P=$LOG/progress.txt
mkdir -p "$LOG"
run () { local name=$1; shift; grep -q "DONE  $name\$" "$P" && return 0; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
C=scripts.classical_rev; N=scripts.neural_rev; E=scripts.empirical_n
DA=a; DY=000a00000a00a000; D6=0050000500000500; DP=0000000100000000
# 1 replications
for est in jeffreys regemp; do
  run rev_reps_r5_${est} $C reps 5 $DA 22.25 20 2000 256 32768 est=$est
  run rev_reps_r5dy_${est} $C reps 5 $DY 22.25 20 2000 64 16384 est=$est
  run rev_reps_p4_${est} $C reps 4 $DP 22.25 10 2000 16 2048 est=$est cipher=prince
  run rev_reps_r5_1e7_${est} $C reps 5 $DA 23.25 10 2000 256 32768 est=$est
done
for est in reg regng; do run rev_reps_r5_${est} $C reps 5 $DA 22.25 5 2000 256 32768 est=$est; done
# 2 combinations
for b in equal large; do
  run rev_combo_r5dy_$b $C combo 5 $DY $b 4000 64 16384
  run rev_combo_r5_$b $C combo 5 $DA $b 4000 256 32768
done
run rev_combo_r5dy_equal_regemp $C combo 5 $DY equal 4000 64 16384 est=regemp
run rev_combo_r5_equal_regemp $C combo 5 $DA equal 4000 256 32768 est=regemp
# 3 six rounds, tables from six-round pairs with Delta_6
run cb_r6_direct scripts.classical_baselines 6 $D6 32 24
run emp_r6_direct_cols $E classical:cols_nb:32 6 $D6 emp 2000 524288 16777216
# 4 calibration
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b 99220db50b03 92c0c2e3e691 67f18e99c4c1 8cc4a23b3fc3 72a27fcba464 78b13c893aa7; do
  run rev_calib_r5_$m $N calib neural:$m 5 $DA 2000 256 32768
done
run rev_calib_r5_cols $N calib classical:cols_nb:22.25 5 $DA 2000 256 32768
for m in 6084b4ac4b7d 71f209594aad d9fb64a53bb6; do run rev_calib_r5dy_$m $N calib neural:$m 5 $DY 2000 64 16384; done
# 5 six rounds, more keys
run perkey_extra_r6_cols scripts.perkey_extra classical:cols_nb:32:prefix 6 $D6 96 25
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b; do run perkey_extra_r6_$m scripts.perkey_extra neural:$m 6 $D6 96 24; done
echo "$(date -u +%FT%TZ) START mixture_keys" >> "$P"; $PY -m scripts.mixture_keys > "$LOG/mixture_keys.log" 2>&1 && echo "$(date -u +%FT%TZ) DONE  mixture_keys" >> "$P"
echo "$(date -u +%FT%TZ) QUEUE 27 FINISHED" >> "$P"
