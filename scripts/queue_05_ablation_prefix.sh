#!/usr/bin/env bash
# Ablations and six-round measurements (2026-11-29). Starts after "QUEUE 04 FINISHED". All runs are reported.
# A) Ablations under the main protocol (Midori64, Delta_A, pair): network depth 1 (four and five rounds) and 10x
#    less training data (10^6) at five rounds; 3 seeds each.
# B) Six-round prefix measurements with deterministic seeds (label prefix_r6_final); the earlier hash()-seeded
#    values remain in analysis/prepend_eval.jsonl as preliminary values.
# C) Direct simulation of the N-pair test at six rounds (N = 2^22, 100 trials per class, one random key per trial).
set -u
PY=${PY:-python}
OUT=results_v2
LOG=queue_logs
mkdir -p "$LOG"
DA=0x00000000,0x0000000a
D6=0x00500005,0x00000500
until grep -q "QUEUE 04 FINISHED" "$LOG/progress.txt"; do sleep 60; done
run () {
  local name=$1; shift
  echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1; then
    echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else
    echo "$(date -u +%FT%TZ) FAIL  $name (exit $?)" >> "$LOG/progress.txt"
  fi
}
B="--n-val 1000000 --n-test 1000000 --epochs 20 --out $OUT --cipher midori64 --delta $DA --rep pair"
for s in 0 1 2; do run abl_r5_depth1_s$s nd.train $B --rounds 5 --depth 1 --n-train 10000000 --seed $s --tag abl_depth1; done
for s in 0 1 2; do run abl_r4_depth1_s$s nd.train $B --rounds 4 --depth 1 --n-train 10000000 --seed $s --tag abl_depth1; done
for s in 0 1 2; do run abl_r5_ntrain1e6_s$s nd.train $B --rounds 5 --depth 10 --n-train 1000000 --seed $s --tag abl_ntrain1e6; done
run prefix_final_s3 scripts.prepend_eval 5e1da3568d0b 6 $D6 28 prefix_r6_final
for r in a66377279c9d 695f9e4712c8 99220db50b03 67f18e99c4c1 78b13c893aa7; do run prefix_final_$r scripts.prepend_eval $r 6 $D6 27 prefix_r6_final; done
run ntest_r6 scripts.ntest_validate 5e1da3568d0b 6 $D6 26 4194304 100 r6_validate
echo "$(date -u +%FT%TZ) QUEUE 05 FINISHED" >> "$LOG/progress.txt"
