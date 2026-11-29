#!/bin/bash
# Vanilla Strata 0.2.23 (4560d0379) + vanilla-knobs.diff (env knobs only, no kernel changes), SQ-10, one RTX 5080, fp8 KV, DSpark.
# Usage: run.sh serve [120k-c1k|153k|153k-c768]   start the server on :8080
#        run.sh bench [120k-c1k|153k|153k-c768]   start on :8090, run the 3000-token thinking benchmark (cold + 2 follow-ups)
# Engine: /home/alexander/Documents/workspace/builds/llm/strata/tune/vanilla-build/strata-inkling (rebuild: apply the diff to a 4560d0379 checkout; see README.md)
HERE=$(cd $(dirname $0) && pwd); T=/home/alexander/Documents/workspace/builds/llm/strata/Strata/terminal; C=${2:-120k-c1k}; K=${C%%k*}
case "${1:-serve}" in
  serve) cd $T && exec .venv/bin/python serve/server.py --engine strata --config $HERE/kd-$C.json --port 8080 --host 0.0.0.0 ;;
  bench) cd $HERE && THINK=1 GEN=3000 REPS=2 $T/.venv/bin/python -I $HERE/strata_prompts.py $HERE/kd-$C.json $HERE/kd-$C.res.json $K ;;
esac
