#!/usr/bin/env bash
# Idempotent setup for running llama.cpp on the Hexagon HTP0 (CDSP) of the
# Xiaomi Pad 7 (uke, SM7675). Run as root once per boot (or install as a unit).
#
#   sudo scripts/npu/setup-htp.sh
#
# Afterwards, run llama-cli/llama-server with:
#   export LD_LIBRARY_PATH=<dir with libggml-hexagon.so>:...
#   export ADSP_LIBRARY_PATH="/usr/lib/dsp/cdsp;$LD_LIBRARY_PATH"
#   llama-cli -m model.gguf --device HTP0 -ngl 99
set -Eeuo pipefail

fw_dir=/lib/firmware/qcom/uke/cdsp
shell_dir=/usr/lib/dsp/cdsp
err() { echo "setup-htp: $*" >&2; }

# 1. CDSP firmware must be staged where qcom_q6v5_pas looks for it.
if [ -d "$fw_dir" ]; then
  echo "firmware: $fw_dir present"
else
  err "missing $fw_dir - install the CDSP firmware first"
fi

# 2. FastRPC shells: the CDSP loads its shell by RELATIVE NAME through the
#    host search path (ADSP_LIBRARY_PATH, split on ';'; <dir>/cdsp/<name> is
#    searched, /usr/lib/dsp is a compiled-in default). The shells must come
#    from the device's dsp_a partition and match the firmware build.
if [ ! -e "$shell_dir/fastrpc_shell_unsigned_3" ]; then
  mkdir -p "$shell_dir"
  src=""
  for c in /mnt/dsp_a /var/lib/uke/dsp_a /usr/lib/firmware/qcom/dsp; do
    [ -e "$c/fastrpc_shell_unsigned_3" ] && src=$c && break
  done
  if [ -n "$src" ]; then
    cp -a "$src"/fastrpc_shell* "$shell_dir"/
    echo "shells: copied from $src"
  else
    err "no fastrpc shells found - mount the dsp_a partition and re-run"
  fi
else
  echo "shells: $shell_dir already populated"
fi

# 3. Start the CDSP (creates /dev/fastrpc-cdsp and friends).
for rp in /sys/class/remoteproc/remoteproc*; do
  [ "$(cat "$rp/name" 2>/dev/null)" = cdsp ] || continue
  if [ "$(cat "$rp/state")" != running ]; then
    echo start > "$rp/state"
  fi
  echo "cdsp: $(cat "$rp/state")"
done
[ -e /dev/fastrpc-cdsp ] || err "/dev/fastrpc-cdsp missing after CDSP start"

# 4. Udev rule so the user session can open the FastRPC devices.
cat > /etc/udev/rules.d/60-fastrpc.rules <<'EOF'
SUBSYSTEM=="fastrpc", MODE="0666"
KERNEL=="fastrpc-*", MODE="0666"
EOF
udevadm control --reload-rules && udevadm trigger --subsystem-match=fastrpc || true

# 5. dma-heap needed by the Hexagon backend.
echo "system" > /etc/modules-load.d/dma-heap-system.conf 2>/dev/null || true
modprobe dma_heap 2>/dev/null || true
modprobe system_heap 2>/dev/null || true

echo "setup-htp: done. Export ADSP_LIBRARY_PATH=\"/usr/lib/dsp/cdsp;\$LD_LIBRARY_PATH\" before running llama.cpp."
