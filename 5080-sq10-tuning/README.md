# Vanilla Strata + minimal knobs (SQ-10, one RTX 5080)
Base: Strata 0.2.23, commit 4560d0379. `vanilla-knobs.diff` (uncommitted in worktree `strata/vanilla-strata`, branch `vanilla-bench`) adds env knobs only:
STRATA_INK_KV_INIT_CAP=max (ink_runner.cuh), STRATA_INK_DSPARK_GLOB_INIT=max, STRATA_INK_DSPARK_CTX_FMT=1 (fp8 only), STRATA_INK_DF2_CTXCOST (ink_dspark.cuh).
No fused-kernel changes (no K8V4 loaders, no SK6 GEMV). Stock env also set: SM120_PF_ATTN=1, SM120_TC_ATTN=1, TC_ATTN_SPLITS=64, DRAFTER=dspark. Flags: --gpus 1 --kv fp8 --kv-offload off.
Build: venv cmake 4.x, -DSTRATA_ENABLE_CUDA=ON, archs 86;120 (see maya-model-tune SKILL 8.6.3).
Measured (3000-token thinking, median of 3): 120K chunk 1024: prefill 4390, decode 112.7 (chunk 2048 turns DSpark off: 75). 153K chunk 1024: 4118 / 119.2; chunk 768: 3950 / 117.4. 182K does not fit (context capped 182,016 < 189,627).
Configs reference absolute paths to the engine build and model files.
