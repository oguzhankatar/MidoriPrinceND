#!/usr/bin/env bash
# Gaussian six-round values of the five difference-only networks behind the prefix (2^27 pairs per class, label
# prefix_r6_final). In queue_23_prefix_networks_check.sh these runs failed at once because prepend_eval did not
# accept the difference-only input ("diff": [C0 xor C1], as in nd/midori_torch.py and scripts/empirical_n.py);
# fixed before this queue.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; LOG=queue_logs; P=$LOG/progress.txt
mkdir -p "$LOG"
D6W=0x00500005,0x00000500
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
for m in ef3edb9b3034 8deedaa51bbc 674ca1c053a5 714974201001 939a30ebfd69; do
  run prefix_final_$m scripts.prepend_eval $m 6 $D6W 27 prefix_r6_final
done
echo "$(date -u +%FT%TZ) QUEUE 24 FINISHED" >> "$P"
