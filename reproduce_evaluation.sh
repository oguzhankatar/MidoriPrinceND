#!/usr/bin/env bash
# Reruns the pre-specified evaluation of the three equal-data settings (protocol: analysis/confirm_protocol.md) on one
# CUDA GPU with at least 10 GB free memory; about 3 hours on an RTX 4090. The records are appended to
# analysis/confirm_eval.jsonl, so work on a copy of the archive. The measurement scripts are deterministic; the new
# records repeat the shipped ones up to floating-point differences between GPU models.
set -u
PY=${PY:-python}; export PY
mkdir -p queue_logs
bash scripts/queue_35_confirm.sh
