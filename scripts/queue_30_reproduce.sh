#!/usr/bin/env bash
# Reproduction of the records whose commands were reconstructed afterwards (scripts/queue_25_other_analyses.sh), at
# a clean commit in a separate git worktree, fixed before the run (2026-12-09). Started from the main checkout as
#   bash scripts/queue_30_reproduce.sh <worktree dir>
# The worktree is created at HEAD; the model weights it needs (not version-controlled) and results_v2/results.jsonl
# are copied in. Every command of queue_25 is run unchanged in the worktree, except the pilot cell analysis (used for
# no result) and the duplicate r5_fig command. The outputs overwrite or extend the committed copies in the worktree;
# scripts/repro_compare.py then compares them with the original records (-> analysis/repro_queue25.json, .md).
# Below-normal priority, two CPU threads for numerical libraries (dl_check / dl_check_perkey use their own workers).
# Resume (2026-12-09, after an unexpected system restart at 05:55Z): run() skips names already marked DONE in the
# progress file; interrupted runs are repeated from the start.
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; MAIN=$(pwd); P=$MAIN/queue_logs/progress.txt
W=${1:?worktree directory}
[ -d "$W" ] || git worktree add --detach "$W" HEAD
mkdir -p "$W/results_v2" "$W/queue_logs" "$W/results_baseline"
cp results_v2/results.jsonl "$W/results_v2/"
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b 99220db50b03 817a2949ef2d d817e57f25e8; do cp "results_v2/$m.pt" "$W/results_v2/"; done
cd "$W"
L=$W/queue_logs
run () { local name=$1; shift; grep -q "DONE  repro_$name\$" "$P" && return 0; echo "$(date -u +%FT%TZ) START repro_$name" >> "$P"
  if "$@" > "$L/$name.log" 2>&1; then echo "$(date -u +%FT%TZ) DONE  repro_$name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  repro_$name" >> "$P"; fi; }
echo "$(date -u +%FT%TZ) repro worktree $W at $(git rev-parse HEAD)" >> "$P"
run bias_midori64 $PY -m scripts.bias_score midori64 2 5 20000 --two
run bias_prince $PY -m scripts.bias_score prince 2 5 20000
run prefix_probability $PY -m scripts.prefix_probability 24
run dl_check_4 $PY -m scripts.dl_check 4 22
run dl_check_5 $PY -m scripts.dl_check 5 28
run dl_check_6 $PY -m scripts.dl_check 6 32
run dl_check_perkey_5 $PY -m scripts.dl_check_perkey 5 128
run dl_perkey_gpu_6 $PY -m scripts.dl_perkey_gpu 6 32 30
run dl_perkey_gpu_5 bash -c "$PY -m scripts.dl_perkey_gpu 5 32 24 && mv analysis/dl_perkey_gpu_r5.json analysis/dl_perkey_gpu_r5_validation.json"
run dl_localize $PY -m scripts.dl_localize 24
run dl_mechanism $PY -m scripts.dl_mechanism 26 26
run dl_readings $PY -m scripts.dl_readings
run dl_s13_fixed $PY -m scripts.dl_s13_fixed 16 30
run dl_exact $PY -m scripts.dl_exact
run neural_perkey $PY -m scripts.neural_perkey 64 17 a66377279c9d 695f9e4712c8 5e1da3568d0b 99220db50b03 817a2949ef2d d817e57f25e8
run dl_keybits_flip $PY -m scripts.dl_keybits flip 5 4 22
run dl_keybits_walsh $PY -m scripts.dl_keybits walsh 5 26 44,45,46,47
run ntest_r5_validate $PY -m scripts.ntest_validate 5e1da3568d0b 5 0x00000000,0x0000000a 22 2600 1000 r5_validate
run ntest_r5_fig $PY -m scripts.ntest_validate 5e1da3568d0b 5 0x00000000,0x0000000a 22 2600 1000 r5_fig
run ntest_r6_fig $PY -m scripts.ntest_validate 5e1da3568d0b 6 0x00500005,0x00000500 26 4194304 100 r6_fig
run prepend_sanity_r5 $PY -m scripts.prepend_eval 5e1da3568d0b 5 0x00000000,0x0000000a 22 sanity_r5
run prepend_prefix_r6_s3 $PY -m scripts.prepend_eval 5e1da3568d0b 6 0x00500005,0x00000500 28 prefix_r6_s3
run prepend_control_s3 $PY -m scripts.prepend_eval 5e1da3568d0b 6 0x00000000,0x0000000a 26 control_r6_singlecell_s3
for id in a66377279c9d 695f9e4712c8 99220db50b03; do
  run prepend_prefix_r6_$id $PY -m scripts.prepend_eval $id 6 0x00500005,0x00000500 27 prefix_r6
done
run prepend_control_s3_big $PY -m scripts.prepend_eval 5e1da3568d0b 6 0x00000000,0x0000000a 28 control_r6_singlecell_s3_big
for k in 0 1 2 3 4 5 6 7; do
  run prepend_fixedkey_$k $PY -m scripts.prepend_eval 5e1da3568d0b 6 0x00500005,0x00000500 26 prefix_r6_fixedkey $k
done
run cb_4 $PY -m scripts.classical_baselines 4 a 26 24
run cb_5 $PY -m scripts.classical_baselines 5 a 32 26
run cb_6_prefix $PY -m scripts.classical_baselines 6 0050000500000500 32 28 prefix
run cb_5_d2 $PY -m scripts.classical_baselines 5 2 32 26
for r in 5 6 7; do
  run speck_r$r $PY -m nd.train --cipher speck32_64 --rounds $r --n-train 10000000 --n-val 1000000 --n-test 1000000 --epochs 20 --seed 0 --out results_baseline
done
cd "$MAIN"
run compare $PY -m scripts.repro_compare "$W"
echo "$(date -u +%FT%TZ) QUEUE 30 FINISHED" >> "$P"
