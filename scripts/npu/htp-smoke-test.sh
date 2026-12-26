#!/usr/bin/env bash
# After reboot: confirm CDSP is up, /dev/fastrpc-cdsp exists, then run
# Qwen3-1.7B fully on HTP0.
set -uo pipefail
rt=$HOME/npu-runtime/llama-b13548
model=$HOME/Models/Qwen3-1.7B-Q4_0.gguf
bin=$rt/bin/llama-cli

echo "== kernel: $(uname -r)"
echo "== CDSP remoteproc"
found=0
for rp in /sys/class/remoteproc/remoteproc*; do
  name=$(cat "$rp/name" 2>/dev/null)
  [[ $name == *cdsp* ]] || continue
  found=1
  echo "$rp name=$name state=$(cat "$rp/state" 2>/dev/null)"
  if [[ $(cat "$rp/state") != running ]]; then
    echo start | sudo tee "$rp/state" >/dev/null
    sleep 5
    echo "after start: $(cat "$rp/state")"
  fi
done
[[ $found == 1 ]] || echo "NO CDSP REMOTEPROC - kernel lacks the node?"

echo "== fastrpc devices"
ls -l /dev/fastrpc-* 2>/dev/null
for i in $(seq 1 30); do
  [[ -e /dev/fastrpc-cdsp ]] && break
  sleep 2
done
[[ -e /dev/fastrpc-cdsp ]] || { echo "ABORT: /dev/fastrpc-cdsp never appeared"; exit 1; }

echo "== Qwen3-1.7B on HTP0"
export LD_LIBRARY_PATH=$rt/lib
# the CDSP loads its shell by relative name from this search path
export ADSP_LIBRARY_PATH="/usr/lib/dsp/cdsp;$rt/lib"
"$bin" -m "$model" --device HTP0 -ngl 99 -t 8 -b 256 -n 64 -p \
  "Explain in one sentence why the Hexagon NPU is efficient." 2>&1 | tail -30
