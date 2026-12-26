#!/usr/bin/env bash
# Qwen3-1.7B fully on the Hexagon NPU (HTP0), tuned on this tablet.
# Measured (llama-cli, n=24): ~180 t/s prompt, ~40-48 t/s generation with
# -t 8 -b 256 -ub 64.
# Coherence: HMX matmul is correct (PPL 39.8 vs 41.0 HVX on Qwen3-1.7B)
# as long as flash attention stays on HVX: -fa on + FA_SELECT=1. The FP16
# HMX flash-attention path is the broken one on this v73 part (HMX without
# FP16 support). MM_SELECT stays at its default 3 (W8A8 INT HMX first).
# usage: qwen-htp.sh [cli|server] [extra llama args...]
set -Eeuo pipefail
mode=${1:-cli}; shift || true
rt=$HOME/npu-runtime/llama-b13548
model=$HOME/Models/Qwen3-1.7B-Q4_0.gguf
export LD_LIBRARY_PATH=$rt/lib
# the CDSP loads its shell by relative name from this search path
export ADSP_LIBRARY_PATH="/usr/lib/dsp/cdsp;$rt/lib"
export GGML_HEXAGON_FA_SELECT=1
common=(-m "$model" --device HTP0 -ngl 99 -t 8 -b 256 -ub 64 -fa on)
case $mode in
  cli)    exec "$rt/bin/llama-cli"    "${common[@]}" "$@" ;;
  server) exec "$rt/bin/llama-server" "${common[@]}" "$@" ;;
  *) echo "usage: $0 [cli|server] [args...]" >&2; exit 2 ;;
esac
