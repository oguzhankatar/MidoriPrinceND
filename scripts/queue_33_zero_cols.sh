#!/usr/bin/env bash
# Column differences that never occur for real pairs (scripts/zero_cols.py), added after all other results had been
# seen (post hoc). These five commands were run from the shell at commit 3920fee, one at a time on the otherwise idle
# GPU; this file was written afterwards from the parameters stored in analysis/zero_cols.jsonl. The seeds depend only
# on the arguments, so it reproduces the records.
set -u
PY=${PY:-python}
M=scripts.zero_cols
$PY -m $M 5 000000000000000a 24 prefix 0050000500000500 24     # Delta_A, with the six-round prefix hit rates
$PY -m $M 5 000a00000a00a000 24                                # Delta_DL
$PY -m $M 5 0000000000000002 22                                # Delta_L
$PY -m $M 4 0000000100000000 24 cipher=prince                  # PRINCE, four S-layers
$PY -m $M 5 0000000100000000 24 cipher=prince                  # PRINCE, five S-layers
