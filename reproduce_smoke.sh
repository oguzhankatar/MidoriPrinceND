#!/usr/bin/env bash
# About 5 minutes on a CPU (no GPU needed): archive check, implementation tests and analysis tests.
# Nothing in the archive is changed; the test log goes to a temporary file.
set -u
PY=${PY:-python}; export PY
$PY validate_artifact.py . || { echo "archive check failed"; exit 1; }
OUT=${OUT:-$(mktemp)} bash scripts/run_tests.sh || { echo "implementation tests failed"; exit 1; }
$PY -m tests.test_analysis || { echo "analysis tests failed"; exit 1; }
echo "smoke test passed"
