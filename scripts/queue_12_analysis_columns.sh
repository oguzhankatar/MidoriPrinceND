#!/usr/bin/env bash
# Column substitution for the pre-declared models (four rounds seeds 0-2; five rounds seeds 0, 2, 3 and the three
# depth-1 models); six-round DL bias per value of K0 cells s7 and s8 (the two nibbles flagged by the six-round
# screening); empirical N of the column statistic for PRINCE at five S-layers. Starts after "QUEUE 11 FINISHED".
set -u
PY=${PY:-python}; LOG=queue_logs
mkdir -p "$LOG"
until grep -q "QUEUE 11 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
for m in d817e57f25e8 76823cba3592 6c32ef4257ca; do run swap_r4_$m scripts.feature_use $m 4 20 30 swap; done
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b 76ba558c9c24 06eecbf436fb 29f89ab7eb28; do run swap_r5_$m scripts.feature_use $m 5 20 30 swap; done
run emp_p5_cols scripts.empirical_n classical:cols_nb:32 5 0000000100000000 emp 1000 32768 2097152 cipher=prince
run dl_nibvals_r6_7 scripts.dl_keybits nibvals 6 31 7
run dl_nibvals_r6_8 scripts.dl_keybits nibvals 6 31 8
echo "$(date -u +%FT%TZ) QUEUE 12 FINISHED" >> "$LOG/progress.txt"
