# Reproduction of the queue_25 records at a clean commit

Worktree commit 66e530316b1ed797e5f7565714f09132ad930278.

| file | lines | numeric leaves | exactly equal | max abs diff | max rel diff | other differing leaves |
|---|---|---|---|---|---|---|
| probes/bias_midori64.jsonl | → | 10800 | 10800 | 0 | 0 | 0 |
| probes/bias_prince.jsonl | → | 1200 | 1200 | 0 | 0 | 0 |
| analysis/prefix_probability.json | → | 7 | 7 | 0 | 0 | 0 |
| analysis/dl_check_perkey_r5.json | → | 146 | 146 | 0 | 0 | 0 |
| analysis/dl_perkey_gpu_r6.json | → | 1074 | 1074 | 0 | 0 | 0 |
| analysis/dl_perkey_gpu_r5_validation.json | → | 1074 | 1074 | 0 | 0 | 0 |
| analysis/dl_localize_r5.json | → | 112 | 112 | 0 | 0 | 0 |
| analysis/dl_mechanism_r5.json | → | 216 | 216 | 0 | 0 | 0 |
| analysis/dl_readings.json | → | 171 | 171 | 0 | 0 | 0 |
| analysis/dl_s13_fixed_r6.json | → | 569 | 569 | 0 | 0 | 0 |
| analysis/dl_exact_r5.json | → | 59 | 59 | 0 | 0 | 0 |
| analysis/dl_keybits_flip_r5.json | → | 268 | 268 | 0 | 0 | 0 |
| analysis/dl_keybits_walsh_r5.json | → | 51 | 51 | 0 | 0 | 0 |
| analysis/dl_check.jsonl | 1→4 | 10 | 10 | 0 | 0 | 0 |
| analysis/dl_check.jsonl | 2→5 | 10 | 10 | 0 | 0 | 0 |
| analysis/dl_check.jsonl | 3→6 | 10 | 10 | 0 | 0 | 0 |
| analysis/neural_perkey.jsonl | 1→7 | 274 | 274 | 0 | 0 | 0 |
| analysis/neural_perkey.jsonl | 2→8 | 274 | 274 | 0 | 0 | 0 |
| analysis/neural_perkey.jsonl | 3→9 | 274 | 274 | 0 | 0 | 0 |
| analysis/neural_perkey.jsonl | 4→10 | 274 | 274 | 0 | 0 | 0 |
| analysis/neural_perkey.jsonl | 5→11 | 274 | 274 | 0 | 0 | 0 |
| analysis/neural_perkey.jsonl | 6→12 | 274 | 274 | 0 | 0 | 0 |
| analysis/ntest_validate.jsonl | 1→6 | 21 | 21 | 0 | 0 | 0 |
| analysis/ntest_validate.jsonl | 3→7 | 21 | 21 | 0 | 0 | 0 |
| analysis/ntest_validate.jsonl | 5→8 | 21 | 21 | 0 | 0 | 0 |
| analysis/prepend_eval.jsonl | 1→39 | 14 | 3 | 34.1 | 0.0261 | 2 (matched on shared fields; absent from the original: data_seed) |
| analysis/prepend_eval.jsonl | 2→40 | 14 | 3 | 9.77e+05 | 0.209 | 2 (matched on shared fields; absent from the original: data_seed) |
| analysis/prepend_eval.jsonl | 3→41 | 14 | 3 | 3.68e+08 | 0.872 | 2 (matched on shared fields; absent from the original: data_seed) |
| analysis/prepend_eval.jsonl | 4→42 | 14 | 3 | 4.49e+04 | 0.00906 | 2 (matched on shared fields; absent from the original: data_seed) |
| analysis/prepend_eval.jsonl | 5→43 | 14 | 3 | 1.65e+05 | 0.0356 | 2 (matched on shared fields; absent from the original: data_seed) |
| analysis/prepend_eval.jsonl | 6→44 | 14 | 3 | 4.01e+05 | 0.0725 | 2 (matched on shared fields; absent from the original: data_seed) |
| analysis/prepend_eval.jsonl | 7→45 | 12 | 3 | inf | 1.62 | 4 (matched on shared fields; absent from the original: data_seed) |
| analysis/prepend_eval.jsonl | 8→46 | 16 | 16 | 0 | 0 | 0 |
| analysis/prepend_eval.jsonl | 9→47 | 16 | 16 | 0 | 0 | 0 |
| analysis/prepend_eval.jsonl | 10→48 | 16 | 16 | 0 | 0 | 0 |
| analysis/prepend_eval.jsonl | 11→49 | 16 | 16 | 0 | 0 | 0 |
| analysis/prepend_eval.jsonl | 12→50 | 16 | 16 | 0 | 0 | 0 |
| analysis/prepend_eval.jsonl | 13→51 | 16 | 16 | 0 | 0 | 0 |
| analysis/prepend_eval.jsonl | 14→52 | 16 | 16 | 0 | 0 | 0 |
| analysis/prepend_eval.jsonl | 15→53 | 16 | 16 | 0 | 0 | 0 |
| analysis/classical_baselines.jsonl | 1→15 | 61 | 61 | 0 | 0 | 1 (matched on shared fields; absent from the original: cipher) |
| analysis/classical_baselines.jsonl | 2→16 | 61 | 61 | 0 | 0 | 1 (matched on shared fields; absent from the original: cipher) |
| analysis/classical_baselines.jsonl | 3→17 | 61 | 61 | 0 | 0 | 1 (matched on shared fields; absent from the original: cipher) |
| analysis/classical_baselines.jsonl | 10→18 | 61 | 61 | 0 | 0 | 0 |
| Speck32/64 5 rounds, test accuracy | | original [0.927195] | repro 0.927357 | | | |
| Speck32/64 6 rounds, test accuracy | | original [0.787201] | repro 0.786578 | | | |
| Speck32/64 7 rounds, test accuracy | | original [0.614924] | repro 0.613957 | | | |
