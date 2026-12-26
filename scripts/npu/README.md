# NPU (Hexagon HTP) bring-up on Xiaomi Pad 7 / SM7675

Status: **working** - Qwen3-1.7B runs fully on HTP0 (~40 t/s generation,
~170-350 t/s prompt processing), including `llama-server`.


## Symptom

The Hexagon backend enumerates `HTP0` but every session open fails:

```
HTP0 failed to open session : uri file:///libggml-htp-v73.so?...&_dom=cdsp&_session=0 error 0x72
```

`0x72` = no CDSP device: `/dev/fastrpc-cdsp` does not exist because the CDSP
remoteproc never probed.

## Root causes and fixes

1. **Kernel must carry the CDSP stack** for `qcom,cliffs-cdsp-pas`
   (the 7.3.5 source has it; booted as 7.3.5-46).
2. **CDSP firmware** at `qcom/uke/cdsp/` (`cdsp.mdt`, `cdsp.b*`,
   `cdsp_dtb.mdt`, `cdsp_dtb.b*`) - the path the driver requests.
3. **Start the CDSP** (`echo start > /sys/class/remoteproc/remoteprocN/state`).
   Then the rpmsg channels probe and `/dev/fastrpc-cdsp` (+ `-secure`) appear.
4. **FastRPC shells must be discoverable by the DSP.** It loads its shell by
   *relative name* (`fastrpc_shell_unsigned_3`) through the host search path
   (split on `;` in this libcdsprpc). Put the shells from the device's `dsp_a`
   partition at `/usr/lib/dsp/cdsp/` and export
   `ADSP_LIBRARY_PATH="/usr/lib/dsp/cdsp;<ggml lib dir>"`. Firmware and shell
   must be the same build (here `CDSP.HT.3.0-00875.4-LANAI-1`).
   This fixes the remaining `0x80000600` (DSP rejected shell creation).

## Coherence (verified)

Running on HTP0 is not enough - the output must be correct. On this Hexagon
v73 part (4 MB VTCM) the HMX has no FP16 datapath, so the FP16 HMX kernels
compute garbage while integer HMX and HVX are correct.

The working fast configuration is `-fa on` with
`GGML_HEXAGON_FA_SELECT=1` and `GGML_HEXAGON_MM_SELECT` left at its default
(3): flash attention runs on HVX, matmuls on HMX.

Measured with `llama-perplexity` on Qwen3-1.7B-Q4_0:

| configuration | perplexity |
|---|---|
| `-fa on` + `GGML_HEXAGON_FA_SELECT=1` (HMX matmul) | **39.81** |
| `-fa off` + `GGML_HEXAGON_MM_SELECT=1` (HVX only) | 41.01 |
| `-fa off` + `GGML_HEXAGON_MM_SELECT=2` (FP16 HMX only) | 151,936 |
| `-fa off` + `GGML_HEXAGON_MM_SELECT=3` (W8A8 + FP16 HMX) | 2,584,543 |

The FP16 HMX path silently returns zero/constant data - the worst case has a
perplexity exactly equal to the vocabulary size. Speed with HMX matmul:
Qwen2.5-0.5B answers "The capital of France is Paris." at 887.8 t/s prompt /
82.2 t/s generation; Qwen3-1.7B runs ~147 t/s prompt / 31.9 t/s generation.
HMX only engages for batches of at least 5 tokens, so token generation stays
on HVX; this is a prefill win. `-ub 64` is coherent and fast.

## Runtime pieces provided here

- `scripts/npu/setup-htp.sh`: idempotent setup (shells from dsp_a if present,
  udev rule for fastrpc, modules-load for the dma heap, CDSP start).
- `scripts/npu/qwen-htp.sh`: tuned llama launcher (`-t 8 -b 256 -ub 64
  -fa off`, `GGML_HEXAGON_MM_SELECT=1`; see Coherence).
- `scripts/npu/htp-smoke-test.sh`: end-to-end check.

## Verification

- `/dev/fastrpc-cdsp` present; CDSP survives forced stop/start cycles (3x).
- `llama-cli`/`llama-server` on HTP0 at ~40 t/s generation with `-ngl 99`,
  including a ~1600-token prompt (1546 t/s prompt processing).
- Output coherence verified: HTP0 perplexity 1.92 (CPU reference 1.92) with
  `-fa off` + `GGML_HEXAGON_MM_SELECT=1`; correct free-form answers.
