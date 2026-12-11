#!/usr/bin/env bash
# Data-complexity analyses: empirical N (one random key per trial), per-key N, prefix conformance, PRINCE classical
# baselines, DL key-nibble analysis. Pre-declared model choice at six rounds: prefix models of seeds 0, 2, 3.
set -u
PY=${PY:-python}; LOG=queue_logs
mkdir -p "$LOG"
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
E=scripts.empirical_n; D5=000a00000a00a000; D4=000000000a000000; D6=0050000500000500
run dl_nibvals_r5 scripts.dl_keybits nibvals 5 28 11
# four rounds
for m in d817e57f25e8 76823cba3592 6c32ef4257ca bf17abeb10c0 198d21566c20 98584dff8ecb 44f43ba25cd5 b6401ed86240; do run emp_r4_$m $E neural:$m 4 a emp 20000 1 24; done
for s in cols_nb:32 activity:32 cols_nb:23.25 activity:23.25 col_best:32 cells_nb:32; do run emp_r4_${s//:/_} $E classical:$s 4 a emp 20000 1 24; done
run emp_r4_dl1 $E dl1 4 $D4 emp 4000 16 4096
run emp_r4_dl2 $E dl2 4 $D4 emp 4000 16 4096
# five rounds
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b 99220db50b03 92c0c2e3e691 67f18e99c4c1 8cc4a23b3fc3 72a27fcba464 78b13c893aa7 76ba558c9c24 06eecbf436fb 29f89ab7eb28; do run emp_r5_$m $E neural:$m 5 a emp 4000 256 32768; done
for s in cols_nb:32 activity:32 cols_nb:23.25 activity:23.25 col_best:32; do run emp_r5_${s//:/_} $E classical:$s 5 a emp 4000 256 32768; done
run perkey_r5_cols $E classical:cols_nb:32 5 a perkey 64 17
run emp_r5_dl1 $E dl1 5 $D5 emp 1000 16384 8388608
run emp_r5_dl2 $E dl2 5 $D5 emp 1000 16384 8388608
# six rounds (one-round prefix)
run emp_r6_cols $E classical:cols_nb:32:prefix 6 $D6 emp 500 524288 16777216
run perkey_r6_cols $E classical:cols_nb:32:prefix 6 $D6 perkey 32 25
run conform_r6_cols $E classical:cols_nb:32:prefix 6 $D6 conform 28
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b; do run conform_r6_$m $E neural:$m 6 $D6 conform 26; done
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b; do run perkey_r6_$m $E neural:$m 6 $D6 perkey 32 24; done
# PRINCE
run cb_prince4 scripts.classical_baselines 4 0000000100000000 32 26 cipher=prince
run cb_prince4_budget scripts.classical_baselines 4 0000000100000000 23.25 26 cipher=prince
run cb_prince5 scripts.classical_baselines 5 0000000100000000 32 28 cipher=prince
run cb_prince6 scripts.classical_baselines 6 0000000100000000 32 28 cipher=prince
for m in ba865f9ceb23 cdc191235452 22c7d9d462c1; do run emp_p4_$m $E neural:$m 4 0000000100000000 emp 4000 16 2048 cipher=prince; done
for s in cols_nb:32 cols_nb:23.25 activity:32; do run emp_p4_${s//:/_} $E classical:$s 4 0000000100000000 emp 4000 16 2048 cipher=prince; done
# Midori64 classical with the networks' offline budget
run cb_r4_budget scripts.classical_baselines 4 000000000000000a 23.25 24
run cb_r5_budget scripts.classical_baselines 5 000000000000000a 23.25 26
# six-round neural empirical N (slow) and six-round DL key screening (slow)
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b; do run emp_r6_$m $E neural:$m 6 $D6 emp 100 1048576 8388608; done
run dl_nibflip_r6 scripts.dl_keybits nibflip 6 4 30
echo "$(date -u +%FT%TZ) QUEUE 07 FINISHED" >> "$LOG/progress.txt"
