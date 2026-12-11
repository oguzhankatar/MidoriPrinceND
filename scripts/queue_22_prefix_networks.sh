#!/usr/bin/env bash
# Six-round prefix values of the remaining five-round network configurations (one residual block, difference only,
# 40 epochs of fresh pairs; all successful runs, 11 networks), 2026-12-07. Same protocol as for the three
# pre-declared networks (queue_07_analysis_datacomplexity.sh: perkey 32 keys, 2^24 pairs per class and key),
# followed by scripts/mixture_n.py for the key-mixture N. Below-normal priority, two CPU threads.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; LOG=queue_logs; P=$LOG/progress.txt
mkdir -p "$LOG"
E=scripts.empirical_n; D6=0050000500000500
run () { local name=$1; shift; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
for m in 76ba558c9c24 06eecbf436fb 29f89ab7eb28 ef3edb9b3034 8deedaa51bbc 674ca1c053a5 714974201001 939a30ebfd69 \
         6f5d44ddf17e aaa9818aaaea a3fff00e4036; do
  run perkey_r6_$m $E neural:$m 6 $D6 perkey 32 24
done
echo "$(date -u +%FT%TZ) QUEUE 22 FINISHED" >> "$P"
