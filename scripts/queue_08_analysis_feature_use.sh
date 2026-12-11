#!/usr/bin/env bash
# Feature use (permutation importance, complement test) for pre-declared models (seeds 0, 2, 3 at five rounds;
# seeds 0, 1, 2 at four rounds; the three depth-1 five-round models), and six-round prefix evaluation of the
# remaining successful five-round seeds 5, 7, 8 (so that no selection remains). Starts after "QUEUE 07 FINISHED".
set -u
PY=${PY:-python}; LOG=queue_logs; D6=0x00500005,0x00000500
mkdir -p "$LOG"
until grep -q "QUEUE 07 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$LOG/progress.txt"; fi; }
for m in d817e57f25e8 76823cba3592 6c32ef4257ca; do run fu_r4_$m scripts.feature_use $m 4 20 30; done
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b 76ba558c9c24 06eecbf436fb 29f89ab7eb28; do run fu_r5_$m scripts.feature_use $m 5 20 30; done
for m in 92c0c2e3e691 8cc4a23b3fc3 72a27fcba464; do run prefix_final_$m scripts.prepend_eval $m 6 $D6 27 prefix_r6_final; done
echo "$(date -u +%FT%TZ) QUEUE 08 FINISHED" >> "$LOG/progress.txt"
