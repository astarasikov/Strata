#!/bin/bash
# Vanilla Strata (stock 4560d0379, tune/vanilla-build without our patches), SQ-10, one RTX 5080, fp8 KV, DFlash2, chunk 2048, context 98304.
# Usage: run-90k.sh serve    -> start the server on :8080
#        run-90k.sh bench    -> start it on :8090 and run the 60K+90K thinking benchmark (3000 tokens, 2 follow-ups); results in v-df2-90k.res.json
HERE=$(cd $(dirname $0) && pwd)
T=/home/alexander/Documents/workspace/builds/llm/strata/Strata/terminal
case "${1:-serve}" in
  serve) cd $T && exec .venv/bin/python serve/server.py --engine strata --config $HERE/v-df2-90k.json --port 8080 --host 0.0.0.0 ;;
  bench) cd $HERE && THINK=1 GEN=3000 REPS=2 $T/.venv/bin/python -I $HERE/strata_prompts.py $HERE/v-df2-90k.json $HERE/v-df2-90k.res.json 60 90 ;;
esac
