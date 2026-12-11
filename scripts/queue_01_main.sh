#!/usr/bin/env bash
# Main training runs (2026-11-28). Run from the archive root; in a git checkout, on a clean tree (the commit is
# recorded; outside a checkout the commit field is empty):
#   bash scripts/queue_01_main.sh
# All runs: 10^7 training / 10^6 validation / 10^6 own test / 10^6 common test pairs, 20 epochs, depth 10;
# output in results_v2/.
set -u
PY=${PY:-python}
OUT=results_v2
LOG=queue_logs
mkdir -p "$LOG"
COMMON="--n-train 10000000 --n-val 1000000 --n-test 1000000 --epochs 20 --depth 10 --out $OUT"

run () {  # name, args...
  local name=$1; shift
  echo "$(date -u +%FT%TZ) START $name" >> "$LOG/progress.txt"
  if $PY -m nd.train "$@" $COMMON > "$LOG/$name.log" 2>&1; then
    echo "$(date -u +%FT%TZ) DONE  $name" >> "$LOG/progress.txt"
  else
    echo "$(date -u +%FT%TZ) FAIL  $name (exit $?)" >> "$LOG/progress.txt"
  fi
}

DA=0x00000000,0x0000000a      # Midori64 delta used in the earlier single runs (bias-score selected)
DL=0x00000000,0x00000002      # input difference published by Liu et al. (IEICE 2026, p. 246)
DP=0x00000001,0x00000000      # PRINCE: top bias-score single-nibble difference at 4 S-layers (probes/bias_prince.jsonl)

# 1) Midori64, 5 rounds: 5 independent seeds (seed 0 repeats the earlier untracked run's data streams)
for s in 0 1 2 3 4; do run m64_r5_dA_pair_s$s --cipher midori64 --rounds 5 --delta $DA --rep pair --seed $s --tag main; done
# 2) Midori64, 4 rounds: 5 independent seeds
for s in 0 1 2 3 4; do run m64_r4_dA_pair_s$s --cipher midori64 --rounds 4 --delta $DA --rep pair --seed $s --tag main; done
# 3) Controlled comparison at 4 rounds under our protocol: Liu et al.'s published difference, our representation
for s in 0 1 2; do run m64_r4_dL_pair_s$s --cipher midori64 --rounds 4 --delta $DL --rep pair --seed $s --tag liu_delta; done
# 4) Input representation ct0||ct1||ct0^ct1 (as in Liu et al.'s code) with both differences
for s in 0 1 2; do run m64_r4_dL_pdiff_s$s --cipher midori64 --rounds 4 --delta $DL --rep pair_diff --seed $s --tag liu_delta_rep; done
for s in 0 1 2; do run m64_r4_dA_pdiff_s$s --cipher midori64 --rounds 4 --delta $DA --rep pair_diff --seed $s --tag rep_pairdiff; done
# 5) PRINCE, designer-symmetric reduction with 4 S-layers (1 forward round, middle, 1 backward round)
for s in 0 1 2; do run prince_r4_dP_pair_s$s --cipher prince --rounds 4 --delta $DP --rep pair --seed $s --tag symmetric; done

echo "$(date -u +%FT%TZ) QUEUE 01 FINISHED" >> "$LOG/progress.txt"
