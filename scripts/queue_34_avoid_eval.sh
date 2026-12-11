#!/usr/bin/env bash
# Networks and equal-budget classical statistics against random pairs that avoid the column values impossible for
# real pairs (scripts/avoid_eval.py; post hoc, added after all other results had been seen).
# One job on the otherwise idle GPU; resource margins as in the earlier queues.
set -u
PY=${PY:-python}; LOG=queue_logs
free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1 | tr -d ' \r')
[ "${free:-0}" -ge 10240 ] || { echo "GPU memory below margin"; exit 1; }
$PY -m scripts.avoid_eval 4000 512 8192 > $LOG/avoid_eval.log 2>&1
echo "$(date -u +%FT%TZ) QUEUE 34 FINISHED" >> $LOG/avoid_eval.log
