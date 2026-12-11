#!/usr/bin/env bash
# Analyses whose commands were run directly from the shell and were not written to a queue file at the time.
# The commands below were reconstructed afterwards from the parameters stored in each record (rounds, numbers of
# keys and pairs, run identifiers, input differences) and from the usage line of each script, so that every record
# has a documented command. Seeds are fixed in each script or derived from the arguments; dl_check and
# dl_check_perkey use os.cpu_count() workers by default, but their per-chunk and per-key seeds (7_000_000*r + i,
# 9_000_000*r + i) and integer sums do not depend on the number of workers.
set -u
PY=${PY:-python}
# Bias score of all single-nibble (and, for Midori64, two-nibble) differences, rounds 2-5, t = 20000
$PY -m scripts.bias_score midori64 2 5 20000 --two          # -> probes/bias_midori64.jsonl
$PY -m scripts.bias_score prince 2 5 20000                  # -> probes/bias_prince.jsonl
# Probability of the one-round prefix (2^24 pairs)
$PY -m scripts.prefix_probability 24                        # -> analysis/prefix_probability.json
# DL biases with a fresh key per pair (2^22, 2^28 and 2^32 samples at four, five and six rounds)
$PY -m scripts.dl_check 4 22; $PY -m scripts.dl_check 5 28; $PY -m scripts.dl_check 6 32   # -> analysis/dl_check.jsonl
# Per-key DL biases (128 keys at five rounds; 32 keys with 2^30 pairs at six rounds; 32 keys with 2^24 pairs at
# five rounds as a validation of the GPU code, renamed afterwards)
$PY -m scripts.dl_check_perkey 5 128                        # -> analysis/dl_check_perkey_r5.json
$PY -m scripts.dl_perkey_gpu 6 32 30                        # -> analysis/dl_perkey_gpu_r6.json
$PY -m scripts.dl_perkey_gpu 5 32 24 && mv analysis/dl_perkey_gpu_r5.json analysis/dl_perkey_gpu_r5_validation.json
# Localisation (2^24 pairs per value), mechanism (2^26 pairs), readings, fixed-key K0[s13] check
$PY -m scripts.dl_localize 24                               # -> analysis/dl_localize_r5.json
$PY -m scripts.dl_mechanism 26 26                           # -> analysis/dl_mechanism_r5.json
$PY -m scripts.dl_readings                                  # -> analysis/dl_readings.json
$PY -m scripts.dl_s13_fixed 16 30                           # -> analysis/dl_s13_fixed_r6.json
$PY -m scripts.dl_exact                                     # -> analysis/dl_exact_r5.json (exact computation; no arguments)
# Per-key accuracies of the networks (64 keys, 2^17 pairs per key, half of them real)
$PY -m scripts.neural_perkey 64 17 a66377279c9d 695f9e4712c8 5e1da3568d0b 99220db50b03 817a2949ef2d d817e57f25e8
# Pilot cell analysis (per-cell capacities, occlusion); exploratory, not used for any reported value
$PY -m scripts.cell_analysis 4 22 d817e57f25e8              # -> analysis/cell_analysis_r4.json
$PY -m scripts.cell_analysis 5 27 5e1da3568d0b              # -> analysis/cell_analysis_r5.json
$PY -m scripts.cell_analysis 5 27 - 2                       # -> analysis/cell_analysis_r5_d2.json (Delta_L)
# DL key-bit screening (four base keys, 2^22 pairs) and Walsh analysis of K0[s11] (bits 44-47, 2^26 pairs), five rounds
$PY -m scripts.dl_keybits flip 5 4 22                       # -> analysis/dl_keybits_flip_r5.json
$PY -m scripts.dl_keybits walsh 5 26 44,45,46,47            # -> analysis/dl_keybits_walsh_r5.json
# Validation of the N-pair test: lines 1, 3, 4 and 5 of analysis/ntest_validate.jsonl (line 2: queue_05). The r5_fig
# command was run twice; both records are kept and agree exactly.
$PY -m scripts.ntest_validate 5e1da3568d0b 5 0x00000000,0x0000000a 22 2600 1000 r5_validate
$PY -m scripts.ntest_validate 5e1da3568d0b 5 0x00000000,0x0000000a 22 2600 1000 r5_fig
$PY -m scripts.ntest_validate 5e1da3568d0b 5 0x00000000,0x0000000a 22 2600 1000 r5_fig
$PY -m scripts.ntest_validate 5e1da3568d0b 6 0x00500005,0x00000500 26 4194304 100 r6_fig
# Six-round prefix evaluation, lines 1-15 of analysis/prepend_eval.jsonl. Lines 1-7 were written by an earlier
# version that seeded with Python hash() and are not bit-reproducible (preliminary values, superseded by the
# prefix_r6_final records of queue_05); lines 8-15 carry deterministic seeds and are reproduced by these commands.
$PY -m scripts.prepend_eval 5e1da3568d0b 5 0x00000000,0x0000000a 22 sanity_r5
$PY -m scripts.prepend_eval 5e1da3568d0b 6 0x00500005,0x00000500 28 prefix_r6_s3
$PY -m scripts.prepend_eval 5e1da3568d0b 6 0x00000000,0x0000000a 26 control_r6_singlecell_s3
for id in a66377279c9d 695f9e4712c8 99220db50b03; do
  $PY -m scripts.prepend_eval $id 6 0x00500005,0x00000500 27 prefix_r6
done
$PY -m scripts.prepend_eval 5e1da3568d0b 6 0x00000000,0x0000000a 28 control_r6_singlecell_s3_big
for k in 0 1 2 3 4 5 6 7; do
  $PY -m scripts.prepend_eval 5e1da3568d0b 6 0x00500005,0x00000500 26 prefix_r6_fixedkey $k
done
# Classical baselines of the first analysis: lines 1, 2, 3 and 10 of analysis/classical_baselines.jsonl (lines 1-3
# were written before the cipher field was added and are Midori64 records)
$PY -m scripts.classical_baselines 4 a 26 24
$PY -m scripts.classical_baselines 5 a 32 26
$PY -m scripts.classical_baselines 6 0050000500000500 32 28 prefix
$PY -m scripts.classical_baselines 5 2 32 26
# Speck32/64 check of the training code (results_baseline/). These runs were made with an earlier nd/train.py that
# named the weights speck32_64_r<r>_s0.pt and wrote no run identifier or commit; the current script writes
# <run_id>.pt.
for r in 5 6 7; do
  $PY -m nd.train --cipher speck32_64 --rounds $r --n-train 10000000 --n-val 1000000 --n-test 1000000 --epochs 20 \
      --seed 0 --out results_baseline
done
# queue_logs/m64_r6_stream_from_r5s3_s0.log: direct six-round training with nd/train_stream.py, warm start from
# the five-round seed-3 model (--init results_v2/5e1da3568d0b.pt), stopped by hand after eight epochs. Its full
# command line was not recorded; its settings are listed in analysis/run_ledger.md. It wrote no training record.
