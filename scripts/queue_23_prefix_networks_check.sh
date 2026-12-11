#!/usr/bin/env bash
# Checks of the six-round key-mixture values of queue_22_prefix_networks.sh, same protocols as for the pre-declared
# networks: (1) Gaussian N_G behind the prefix on 2^27 pairs per class (prepend_eval, label prefix_r6_final, as in
# queue_05_ablation_prefix.sh and queue_08_analysis_feature_use.sh) for all 11 networks; (2) 100-trial empirical N
# with direct check (grid 2^20-2^23, as in queue_07_analysis_datacomplexity.sh) for the five difference-only
# networks, whose key-mixture values are closest to col4. Fixed before the runs; below-normal priority, two threads.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; LOG=queue_logs; P=$LOG/progress.txt
mkdir -p "$LOG"
E=scripts.empirical_n; D6=0050000500000500; D6W=0x00500005,0x00000500   # same difference; prepend_eval takes two 32-bit words
# first start on 2026-12-07 09:41Z failed at once for every prepend_eval run (D6 passed in the empirical_n format)
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
for m in 76ba558c9c24 06eecbf436fb 29f89ab7eb28 ef3edb9b3034 8deedaa51bbc 674ca1c053a5 714974201001 939a30ebfd69 \
         6f5d44ddf17e aaa9818aaaea a3fff00e4036; do
  run prefix_final_$m scripts.prepend_eval $m 6 $D6W 27 prefix_r6_final
done
for m in ef3edb9b3034 8deedaa51bbc 674ca1c053a5 714974201001 939a30ebfd69; do
  run emp_r6_$m $E neural:$m 6 $D6 emp 100 1048576 8388608
done
echo "$(date -u +%FT%TZ) QUEUE 23 FINISHED" >> "$P"
