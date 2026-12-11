#!/usr/bin/env bash
# Pre-specified evaluation on fresh data (scripts/confirm_eval.py, protocol analysis/confirm_protocol.md, both committed
# before the run). Added in the second phase; one job at a time on the otherwise idle GPU.
set -u
PY=${PY:-python}; LOG=queue_logs
free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1 | tr -d ' \r')
[ "${free:-0}" -ge 10240 ] || { echo "GPU memory below margin"; exit 1; }
$PY -m scripts.confirm_eval S1 > $LOG/confirm_S1.log 2>&1
$PY -m scripts.confirm_eval S2 > $LOG/confirm_S2.log 2>&1
$PY -m scripts.confirm_eval S3 cipher=prince > $LOG/confirm_S3.log 2>&1
echo "$(date -u +%FT%TZ) QUEUE 35 FINISHED" >> $LOG/confirm_S3.log
