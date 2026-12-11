#!/usr/bin/env bash
# Runs the implementation tests. The log goes to $OUT (default: a temporary file, so that the shipped
# analysis/tests_log.txt, which MANIFEST.sha256 lists, is not changed); OUT=analysis/tests_log.txt rewrites the shipped log.
# Exit code 1 if any test fails.
set -u
PY=${PY:-python}
OUT=${OUT:-$(mktemp)}
fail=0
{
  if git rev-parse HEAD >/dev/null 2>&1; then
    echo "commit $(git rev-parse HEAD)  dirty=$(git status --porcelain --untracked-files=no -- . ':!analysis/tests_log.txt' | wc -l)  date $(date -u +%FT%TZ)"
  else
    echo "commit n/a (not a git checkout)  dirty=n/a  date $(date -u +%FT%TZ)"
  fi
  for t in test_vectors test_midori test_prince test_stats; do
    echo "== tests/$t.py"; $PY -I tests/$t.py . 2>&1; echo "exit $?"
  done
  for t in test_midori_torch test_prince_torch; do
    echo "== tests.$t"; $PY -m tests.$t 2>&1; echo "exit $?"
  done
} > "$OUT" 2>&1
tr -d '\r' < "$OUT" | grep -E "^==|^exit|commit"
echo "log: $OUT"
grep -qE "^exit [1-9]" "$OUT" && exit 1
exit 0
