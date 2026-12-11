#!/usr/bin/env bash
# Analyses started directly from the shell on 2026-11-30, recorded here after they had run so that every command is
# documented (each record stores the git commit it ran at). Re-running this file with the final code reproduces
# version 3 of the calibration control and all other records (deterministic seeds). Versions 1 and 2 of the
# calibration control were produced by earlier states of scripts/complement2_flex.py; all three versions are kept in
# analysis/complement2_flex.jsonl (version-1 records carry no version field).
set -u
PY=${PY:-python}
DA=a; DY=000a00000a00a000
M4="d817e57f25e8 76823cba3592 6c32ef4257ca"
M5="a66377279c9d 695f9e4712c8 5e1da3568d0b 76ba558c9c24 06eecbf436fb 29f89ab7eb28"
MY="6084b4ac4b7d 71f209594aad d9fb64a53bb6"
# calibration control of the combination test: version 1 (grid), then versions 2 and 3 (scripts/complement2_flex.py was
# extended between them; every record stores its version and commit)
for m in $M4; do $PY -m scripts.complement2_flex $m 4 21 32 20 20; done
for m in $M5; do $PY -m scripts.complement2_flex $m 5 21 32 20 20; done
# networks on the DL input difference: combination test, its calibration control, column substitution, permutation
for m in $MY; do $PY -m scripts.complement2 $m 5 21 32 $DY; $PY -m scripts.complement2_flex $m 5 21 32 20 20 $DY; done
for m in $MY; do $PY -m scripts.feature_use $m 5 20 30 swap $DY; done
for m in $MY; do $PY -m scripts.feature_use $m 5 20 30 perm $DY; done
# activity-pattern statistic on the DL input difference (tables from 2^32 and 5*10^6 pairs)
$PY -m scripts.empirical_n classical:activity:32 5 $DY emp 4000 64 16384
$PY -m scripts.empirical_n classical:activity:22.25 5 $DY emp 4000 64 16384
# versions 2 and 3 of the calibration control for all twelve models
for v in 2 3; do   # with the final code both passes give version-3 records
  for m in $MY; do $PY -m scripts.complement2_flex $m 5 21 32 20 20 $DY; done
  for m in $M4; do $PY -m scripts.complement2_flex $m 4 21 32 20 20 $DA; done
  for m in $M5; do $PY -m scripts.complement2_flex $m 5 21 32 20 20 $DA; done
done
# key-mixture data complexities (shrinkage re-estimated inside the bootstrap)
$PY scripts/mixture_n.py
