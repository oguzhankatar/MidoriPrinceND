#!/usr/bin/env bash
# Effect of the round-key cell RK_3[s9] on the five-round DL bias of Yan et al. under independent round keys.
# Both commands were run from the shell on 2026-11-30; both records store the git commit. Re-running reproduces
# them (deterministic seeds; the exact computation has no randomness).
set -u
PY=${PY:-python}
$PY -m scripts.dl_localize_cell RK3 9 26        # Monte Carlo, 2^26 pairs per value -> analysis/dl_localize_cell_r5.jsonl
$PY scripts/dl_exact_cell.py                    # exact values -> analysis/dl_exact_rk3_r5.json
