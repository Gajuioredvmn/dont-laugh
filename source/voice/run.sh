#!/bin/sh
cd /home/claude/tts; . v/bin/activate
export MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=100000 MALLOC_MMAP_THRESHOLD_=65536 PYTHONUNBUFFERED=1 TQDM_DISABLE=1
exec nice -n 10 python "$@"
