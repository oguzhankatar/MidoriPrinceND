#!/usr/bin/env bash
# All remaining second-phase work in one sequential queue (no parallel queues, with
# margins for the rest of the system). Replaces the parallel queues 26a, 26b, 27, 28, 29 and 30, which were
# stopped; every command and job name is the same as in those files, so jobs already marked DONE in the progress file
# are skipped and interrupted ones are repeated from the start.
# One job at a time, below-normal priority (set by the launcher), two CPU threads for numerical libraries. Before
# every job the queue waits until at least 12 GB of RAM, 10 GB of GPU memory and 15 GB of disk are free.
# Order: classical replications and combinations; training tier 1; evaluation; the other analyses of queue 27;
# training tiers 2 and 3 with evaluations; key mixture and diagnostics; timing on an idle GPU (queue 29 rule);
# reproduction of the queue_25 records (queue 30).
set -u
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=${PY:-python}; OUT=results_v2; LOG=queue_logs; P=$LOG/progress.txt
mkdir -p "$LOG"
W=${1:-../B1_repro_q25}
guard () { local said=0
  while :; do
    ram=$(awk '/MemFree/ {print int($2/1048576)}' /proc/meminfo)
    gpu=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1 | tr -d ' \r'); gpu=$(( ${gpu:-0} / 1024 ))
    disk=$(df -BG --output=avail . | tail -1 | tr -dc '0-9')
    [ "${ram:-0}" -ge 12 ] && [ "$gpu" -ge 10 ] && [ "${disk:-0}" -ge 15 ] && return 0
    [ $said -eq 0 ] && echo "$(date -u +%FT%TZ) WAIT  resources (free RAM ${ram} GB, GPU ${gpu} GB, disk ${disk} GB)" >> "$P"; said=1
    sleep 300
  done; }
run () { local name=$1; shift; grep -q "DONE  $name\$" "$P" && return 0; guard; echo "$(date -u +%FT%TZ) START $name" >> "$P"
  if $PY -m "$@" > "$LOG/$name.log" 2>&1 < /dev/null; then echo "$(date -u +%FT%TZ) DONE  $name" >> "$P"
  else echo "$(date -u +%FT%TZ) FAIL  $name" >> "$P"; fi; }
evalpass () { local k=$1
  $PY -m scripts.rev_eval_select 2>> "$LOG/rev_eval_select.err" > "$LOG/rev_eval_jobs_$k.txt"
  while read -r name args <&3; do [ -n "$name" ] && run "$name" $args; done 3< "$LOG/rev_eval_jobs_$k.txt"; }
echo "$(date -u +%FT%TZ) QUEUE 31 (sequential) STARTED" >> "$P"

C=scripts.classical_rev; N=scripts.neural_rev; E=scripts.empirical_n
DA=a; DY=000a00000a00a000; D6=0050000500000500; DP=0000000100000000
TA=0x00000000,0x0000000a; TL=0x00000000,0x00000002; TY=0x000a0000,0x0a00a000; TP=0x00000001,0x00000000
B="--n-val 1000000 --n-test 1000000 --out $OUT --n-train 10000000"
M="$B --cipher midori64"; R="$B --cipher prince"; LR4="--epochs 40 --lr-high 5e-4 --lr-low 2.5e-5"

# 1 classical replications and combinations (queue 27, parts 1 and 2)
for est in jeffreys regemp; do
  run rev_reps_r5_${est} $C reps 5 $DA 22.25 20 2000 256 32768 est=$est
  run rev_reps_r5dy_${est} $C reps 5 $DY 22.25 20 2000 64 16384 est=$est
  run rev_reps_p4_${est} $C reps 4 $DP 22.25 10 2000 16 2048 est=$est cipher=prince
  run rev_reps_r5_1e7_${est} $C reps 5 $DA 23.25 10 2000 256 32768 est=$est
done
for est in reg regng; do run rev_reps_r5_${est} $C reps 5 $DA 22.25 5 2000 256 32768 est=$est; done
for b in equal large; do
  run rev_combo_r5dy_$b $C combo 5 $DY $b 4000 64 16384
  run rev_combo_r5_$b $C combo 5 $DA $b 4000 256 32768
done
run rev_combo_r5dy_equal_regemp $C combo 5 $DY equal 4000 64 16384 est=regemp
run rev_combo_r5_equal_regemp $C combo 5 $DA equal 4000 256 32768 est=regemp

# 2 training, tier 1 (queues 26a and 26b)
for s in 0 2; do run ckpt_main_r5_s$s nd.train $M --rounds 5 --delta $TA --rep pair --depth 10 --epochs 20 --seed $s --tag ckpt_main_rerun --save-epochs; done
for s in 0 1 2; do run pairdiff_r5_s$s nd.train $M --rounds 5 --delta $TA --rep pair_diff --depth 10 --epochs 20 --seed $s --tag grid_pairdiff; done
for s in 3 4; do run prince_r5_s$s nd.train $R --rounds 5 --delta $TP --rep pair --depth 10 --epochs 20 --seed $s --tag asym_2_1; done
for s in 0 1 2; do run lowlr40_r5_s$s nd.train $M --rounds 5 --delta $TA --rep pair --depth 10 $LR4 --seed $s --tag grid_lowlr40; done
for s in 0 1 2; do run prince_r5_stream40_s$s nd.train_stream --cipher prince --rounds 5 --delta $TP --epochs 40 --seed $s --tag grid_stream40 --out $OUT; done
evalpass 1

# 3 the other analyses of queue 27
run cb_r6_direct scripts.classical_baselines 6 $D6 32 24
run emp_r6_direct_cols $E classical:cols_nb:32 6 $D6 emp 2000 524288 16777216
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b 99220db50b03 92c0c2e3e691 67f18e99c4c1 8cc4a23b3fc3 72a27fcba464 78b13c893aa7; do
  run rev_calib_r5_$m $N calib neural:$m 5 $DA 2000 256 32768
done
run rev_calib_r5_cols $N calib classical:cols_nb:22.25 5 $DA 2000 256 32768
for m in 6084b4ac4b7d 71f209594aad d9fb64a53bb6; do run rev_calib_r5dy_$m $N calib neural:$m 5 $DY 2000 64 16384; done
run perkey_extra_r6_cols scripts.perkey_extra classical:cols_nb:32:prefix 6 $D6 96 25
for m in a66377279c9d 695f9e4712c8 5e1da3568d0b; do run perkey_extra_r6_$m scripts.perkey_extra neural:$m 6 $D6 96 24; done
run mixture_keys scripts.mixture_keys

# 4 training, tier 2
for s in 7 8 9; do run yan_r5_s$s nd.train $M --rounds 5 --delta $TY --rep pair --depth 10 --epochs 20 --seed $s --tag yan_delta_confirm --save-epochs; done
for s in 3 4; do run prince_r4_s$s nd.train $R --rounds 4 --delta $TP --rep pair --depth 10 --epochs 20 --seed $s --tag symmetric; done
run ckpt_main_r5_s3 nd.train $M --rounds 5 --delta $TA --rep pair --depth 10 --epochs 20 --seed 3 --tag ckpt_main_rerun --save-epochs
for s in 0 1 2; do run prince_r4_lowlr40_s$s nd.train $R --rounds 4 --delta $TP --rep pair --depth 10 $LR4 --seed $s --tag grid_lowlr40; done
for s in 0 1 2; do run prince_r4_depth1_s$s nd.train $R --rounds 4 --delta $TP --rep pair --depth 1 --epochs 20 --seed $s --tag grid_depth1; done
for r in 5 4; do for s in 0 1 2; do run prince_r${r}_diff_s$s nd.train $R --rounds $r --delta $TP --rep diff --depth 10 --epochs 20 --seed $s --tag grid_diff; done; done
for r in 5 4; do for s in 0 1 2; do run prince_r${r}_pairdiff_s$s nd.train $R --rounds $r --delta $TP --rep pair_diff --depth 10 --epochs 20 --seed $s --tag grid_pairdiff; done; done
for s in 0 1 2; do run prince_r4_stream40_s$s nd.train_stream --cipher prince --rounds 4 --delta $TP --epochs 40 --seed $s --tag grid_stream40 --out $OUT; done
evalpass 2

# 5 training, tier 3
for s in 0 1 2; do run stream40_r4_s$s nd.train_stream --cipher midori64 --rounds 4 --delta $TA --epochs 40 --seed $s --tag grid_stream40 --out $OUT; done
for s in 0 1 2; do run lowlr40_r4_s$s nd.train $M --rounds 4 --delta $TA --rep pair --depth 10 $LR4 --seed $s --tag grid_lowlr40; done
evalpass 3
evalpass 4   # retries jobs that failed in the passes before (once)

# 6 key mixture, diagnostics, summary (queue 28)
run rev_mixture_n scripts.mixture_n
run rev_liu_diagnostics scripts.liu_diagnostics
$PY -m scripts.rev_eval_select --summary > "$LOG/rev_eval_summary.txt" 2>&1
echo "$(date -u +%FT%TZ) QUEUE 31 TRAINING AND ANALYSES FINISHED" >> "$P"

# 7 timing on an idle GPU (queue 29 rule: utilisation below 5% for 20 samples 30 s apart)
if ! grep -q "DONE  timing_rev\$" "$P"; then
  ok=0
  while [ $ok -lt 20 ]; do
    u=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits | head -1 | tr -d ' \r')
    if [ "${u:-100}" -lt 5 ]; then ok=$((ok+1)); else ok=0; fi
    sleep 30
  done
  run timing_rev scripts.timing_rev
fi

# 8 reproduction of the queue_25 records (queue 30; runs its jobs one at a time and skips those already DONE)
bash scripts/queue_30_reproduce.sh "$W" > "$LOG/q30_in_q31.out" 2>&1
echo "$(date -u +%FT%TZ) QUEUE 31 FINISHED" >> "$P"
