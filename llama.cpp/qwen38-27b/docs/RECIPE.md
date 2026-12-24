# Recipe

Build one of the two tiers, launch it, then set up images and video. Paths are relative to this recipe's folder.

## Build

Both tiers build in Intel's `deep-learning-essentials` image with the source mounted, using the same settings
as upstream's SYCL release job (fp16, `$ORIGIN` rpath, no native tuning).

### Tier A: upstream b11095 + three patches

```bash
git clone https://github.com/ggml-org/llama.cpp && cd llama.cpp
git checkout b11095
git am /path/to/cookbook/llama.cpp/qwen38-27b/patches/000[1-3]-*.patch

docker run --rm -it -v "$PWD:/src" -w /src \
  intel/deep-learning-essentials:2025.3.3-0-devel-ubuntu24.04 bash
```

Inside the container:

```bash
apt-get update -qq && apt-get install -y -qq git cmake ninja-build build-essential libcurl4-openssl-dev
cmake -B build-sycl -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DGGML_SYCL=ON -DGGML_SYCL_F16=ON \
  -DCMAKE_C_COMPILER=icx -DCMAKE_CXX_COMPILER=icpx \
  -DCMAKE_INSTALL_RPATH='$ORIGIN' -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON \
  -DGGML_NATIVE=OFF -DLLAMA_OPENSSL=OFF
cmake --build build-sycl --config Release
```

Ship `build-sycl/bin/*` and run it with the matching oneAPI runtime libraries on `LD_LIBRARY_PATH`.

### Tier B: the full XMX build

The XMX kernels use the SYCL matrix extension (`joint_matrix`), which needs the **oneAPI 2026.1** toolchain
and runtime. On 2025.3 the device does not report `aspect::ext_intel_matrix` for Battlemage and the XMX paths
stay off.

All 27 patches, in order, on the same tag. Patches `0001`-`0003` are Tier A; `0004` and `0005` are two upstream
PRs (#27694, #28931) that were not in `b11095` yet; the rest is ours.

```bash
git clone https://github.com/ggml-org/llama.cpp && cd llama.cpp
git checkout b11095
git am /path/to/cookbook/llama.cpp/qwen38-27b/patches/*.patch

docker run --rm -it -v "$PWD:/src" -w /src \
  intel/deep-learning-essentials:2026.1.3-devel-ubuntu24.04 bash
```

Inside the container:

```bash
apt-get update -qq
apt-get install -y -qq --no-install-recommends intel-oneapi-dnnl-devel-2026.0 \
  git libcurl4-openssl-dev cmake build-essential ninja-build ca-certificates
cmake -B build-sycl -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DGGML_SYCL=ON -DGGML_SYCL_F16=ON -DGGML_SYCL_DNN=ON -DGGML_SYCL_XMX=ON \
  -DDNNL_DIR=/opt/intel/oneapi/dnnl/2026.0/lib/cmake/dnnl \
  -DCMAKE_C_COMPILER=icx -DCMAKE_CXX_COMPILER=icpx \
  -DCMAKE_INSTALL_RPATH='$ORIGIN' -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON \
  -DGGML_NATIVE=OFF -DLLAMA_OPENSSL=OFF
cmake --build build-sycl --config Release
```

`-DGGML_SYCL_XMX=ON` also builds the register-fed DPAS kernels as their own library
(`libggml-sycl-xmxd.so`); ship it next to `libggml-sycl.so`. Run Tier B with the oneAPI **2026.1** runtime
libraries on `LD_LIBRARY_PATH`.

### Or clone the patched tree

The 27 patches are also a branch of our llama.cpp fork,
[Treggat/llama.cpp-b70-patches](https://github.com/Treggat/llama.cpp-b70-patches): one commit per patch, in the
same order, on top of `b11095`. The fork is archived (read-only) and still clones. Use it instead of `git am`
if you want the history, for example to rebase the work onto a newer tag.

Run this where you want the source tree:

```bash
git clone --single-branch -b build/b11095-seats-cachefix \
  https://github.com/Treggat/llama.cpp-b70-patches llama.cpp
cd llama.cpp
git log --oneline 58367713a6..HEAD | wc -l    # 27; 58367713a6 is upstream b11095
```

That is the Tier B tree, last commit `14964cee31`. For Tier A, check out the third commit instead
(`git checkout e896907dfc`). Then start the container for your tier and build as above. The fork's `master`
branch is only an upstream mirror; the work is on `build/b11095-seats-cachefix`.

### Tips

- **On Windows, clone with `git -c core.autocrlf=false clone ...`.** With CRLF conversion on, `git am` fails
  with "does not match index".
- Keep the build tree in a named Docker volume. A one-file change then rebuilds in about a minute.
- Exit code 0 does not prove a rebuild. Check the mtime of the object or `.so` you expected to change.
- Before deploying, diff the new bundle's file list against the build you are replacing, not against an old
  reference build. A missing `.so` shows up as a load failure only on the server.

## Launch, Tier A (stock + 3 patches)

```bash
LD_LIBRARY_PATH=/path/to/llama-build:/path/to/oneapi-2025.3:$LD_LIBRARY_PATH \
llama-server \
  -m  Qwen3.8-27B-...-MTP-Q4_K_M.gguf \
  --mmproj mmproj-BF16.gguf \
  -ngl 99 -fa on -fit off \
  -np 1 --kv-unified \
  -c 131072 \
  -b 4096 -ub 2048 \
  --cache-ram 16384 \
  --image-min-tokens 1024 --image-max-tokens 8192 \
  --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.5 \
  --temp 1.0 --top-p 0.95 --top-k 20 \
  --jinja --reasoning-preserve
```

### Prefill

- **`-b 4096 -ub 2048`.** The biggest prefill lever: bigger matmuls per launch. It did not help every model
  equally (+22% on one model, +8% on another), and the compute buffer grows with `-ub`, so on a server already near the
  VRAM limit, requests failed with HTTP 502. Check your headroom.
- **`-fa on`.** Leave flash attention on.
- **`-np 1 --kv-unified`.** One slot, so the whole batch goes to one sequence and the KV cache is not split
  across idle slots.
- **f16 KV (the default).** We ran f16 at 131k context.

### Decode

- **MTP takes decode from ~26 to ~42 t/s** at shallow depth, with 87-89% draft acceptance on text.
- **`--spec-draft-n-max 3 --spec-draft-p-min 0.5`** is the tuned setting for this tier. We swept 8 draft
  geometries. The arch has 48 Gated-DeltaNet layers, so every extra verified token costs about 14 ms per step
  with the stock kernels; the limit is per-step cost, not the drafter. (Tier B's faster verify kernels move
  the best `n-max` to 7.)
- **Decode is bandwidth times quant size.** Without MTP every token reads all the weights, which puts a 27B at
  Q4_K_M near 40 t/s. IQ4_XS would project to ~47 and Q3_K_M to ~52, both with a quality cost.

### Prompt cache

`--cache-ram 16384` keeps recent conversation states in host RAM. With patch 0002 the server switches to a
cached state whenever it covers more of the new prompt than the current slot does, so going back to a long
conversation costs a restore instead of a re-prefill. See [`../patches/`](../patches/) and the patch notes in
[`RESULTS.md`](RESULTS.md#what-the-three-patches-fix).

### Warm up

The first request after a load pays a one-time SYCL JIT cost (~30% slower on the first image). Send one
throwaway request before you measure anything.

## Launch, Tier B (the full XMX build)

This is the exact command our production server ran on the full Tier B build with the oneAPI 2026.1 runtime.
Most of what patches `0010`-`0027` add is **off by default** and turned on by an environment variable. With
no variables set the binary still differs from Tier A: the MMVQ fusions, GQA padding and Q6_K paths from
patches `0005`-`0007` and the bug fixes in later patches are always on, and patch `0004` adds the
`--spec-draft-sampling probabilistic` option.

```bash
export GGML_SYCL_ENABLE_GRAPH=1 GGML_SYCL_GRAPH_MAX_TOKENS=8 GGML_SYCL_GRAPH_ROT_ROWS=1 \
       GGML_SYCL_GRAPH_RECORD_AHEAD=1 GGML_SYCL_GRAPH_SIG_MEMO=1
export GGML_SYCL_XMX_Q4K=1 GGML_SYCL_XMX_Q6K=1 GGML_SYCL_XMX_Q80=1 \
       GGML_SYCL_XMX_Q4K_DIRECT=1 GGML_SYCL_XMX_Q6K_DIRECT=1 \
       GGML_SYCL_XMX_GATEUP=2 GGML_SYCL_XMX_GLUE=1 GGML_SYCL_XMX_KS_V2=1
export GGML_SYCL_XMX_FA=1 GGML_SYCL_XMX_FA_V2=1 GGML_SYCL_XMX_FA_Q8=1 GGML_SYCL_FA_CAUSAL=1
export GGML_SYCL_DQ_GEMM=1 GGML_SYCL_Q6K_DQ_FAST=1 GGML_SYCL_SMALLROW=1 \
       GGML_SYCL_GDN_CHUNKED=1 GGML_SYCL_GDN_FUSE=1 GGML_SYCL_GDN_GATHER=1 GGML_SYCL_CONV_STEP=1
export GGML_SYCL_ASYNC_INPUTS=2 GGML_SYCL_H2D_DIRECT=1 GGML_SYCL_TOPK_BATCH=1 GGML_SYCL_DNN_DETERMINISTIC=1
export LLAMA_KQ_MASK_HINT=3 LLAMA_KQ_MASK_HINT_NOFILL=1 LLAMA_KQ_MASK_FAST=1 \
       LLAMA_MTP_H_DEVICE=1 LLAMA_MTP_DRAFT_NOPAD=1 LLAMA_KV_ROT_DEVICE=1 LLAMA_TGT_TOPK_DEVICE=1 \
       LLAMA_SAMPLER_FAST_TOPK=1 LLAMA_BALLOC_FAST=1 LLAMA_GRAPH_REUSE_MULTI=1 \
       LLAMA_KV_SEQ_RM_FAST=1 LLAMA_SYNC_SKIP_IDLE=1
export LLAMA_PCACHE_POOL=1 LLAMA_PCACHE_CKPT_MOVE=1 LLAMA_CKPT_POOL=1 LLAMA_KV_CKPT_PARTIAL_SKIP=1

LD_LIBRARY_PATH=/path/to/llama-build:/path/to/oneapi-2026.1:$LD_LIBRARY_PATH \
llama-server \
  -m  Qwen3.8-27B-...-MTP-Q4_K_M-q8head-dh98k.gguf \
  --mmproj mmproj-BF16.gguf \
  -ngl 99 --load-mode dio -fa on -fit off \
  -np 1 --kv-unified -c 131072 \
  -b 4096 -ub 2048 \
  --cache-ram 16384 --ctx-checkpoints 8 \
  --image-min-tokens 1024 --image-max-tokens 8192 \
  --spec-type draft-mtp -ctkd q8_0 -ctvd q8_0 \
  --spec-draft-n-max 7 --spec-draft-p-min 0.5 --spec-draft-sampling probabilistic \
  --temp 1.0 --top-p 0.95 --top-k 20 \
  --jinja --reasoning-preserve
```

### What the switches do, by group

| group | switches | effect |
|---|---|---|
| Command-graph replay | `GGML_SYCL_ENABLE_GRAPH`, `GRAPH_*` | records the decode/verify graph once and replays it; ~91% of steps replay |
| XMX matmul | `XMX_Q4K`, `XMX_Q6K`, `XMX_Q80`, `*_DIRECT`, `GATEUP`, `GLUE`, `KS_V2` | `joint_matrix` and register-fed DPAS kernels for 2-8 column verify batches, the q8_0 LM head, split-K tables |
| XMX flash attention | `XMX_FA`, `XMX_FA_V2`, `XMX_FA_Q8`, `FA_CAUSAL` | decode FA on XMX, q8_0 draft KV, causal masking without uploading a mask (bit-identical) |
| Prefill | `DQ_GEMM`, `Q6K_DQ_FAST`, `SMALLROW`, `GDN_CHUNKED`, `GDN_FUSE`, `GDN_GATHER`, `CONV_STEP` | fused q4_K dequant + f16 GEMM for short ubatches, chunked (WY) gated-delta prefill, fusions |
| Host traffic | `ASYNC_INPUTS`, `H2D_DIRECT`, `KQ_MASK_*`, `*_DEVICE`, `SYNC_SKIP_IDLE` | keeps decode-step data on the device, skips mask uploads and idle syncs |
| Sampling | `TOPK_BATCH`, `TGT_TOPK_DEVICE`, `SAMPLER_FAST_TOPK` | top-k on the device |
| Prompt cache | `PCACHE_POOL`, `PCACHE_CKPT_MOVE`, `CKPT_POOL`, `KV_CKPT_PARTIAL_SKIP` | cheaper conversation switches: pooled save/restore instead of fresh zero-filled allocations |
| Determinism | `DNN_DETERMINISTIC` | forces oneDNN's deterministic GEMM (see below) |

Each switch went in after a same-workload A/B against the previous build; the gains are in
[`RESULTS.md`](RESULTS.md#tier-b-step-by-step). The message at the top of each file in [`patches/`](../patches/)
describes what that patch adds and names its switches.

### The model file

`-q8head-dh98k` means the GGUF was rewritten with `scripts/b70/gguf_q8_head_draft_head.py`, which patch
[`0009`](../patches/0009-scripts-GGUF-tool-for-a-Q8_0-LM-head-plus-MTP-draft-.patch) adds to the tree:

```bash
python scripts/b70/gguf_q8_head_draft_head.py src.gguf dst.gguf 98304
```

It re-encodes `output.weight` from BF16 to Q8_0 and adds `nextn.draft_head`, the first 98,304 rows of that
head, which the MTP drafter uses instead of the full 248k vocab (the target still verifies over the full vocab;
98,304 rows cover ~99.95% of tokens). We also requantized the draft head and the MTP layer to Q4_K for another
-419 MiB; that step used a separate script and is optional.

### Rules that will bite you

- **`GGML_SYCL_GRAPH_MAX_TOKENS=8` is required with `XMX_Q4K_DIRECT`.** Recording 9-32 token ubatches makes
  the server exit.
- **`-ctkd q8_0 -ctvd q8_0` quantizes only the draft KV.** Target KV stays f16. Target q8_0 KV was a dead end.
- **`--spec-draft-n-max 7`, not 3.** The faster verify kernels moved the optimum. Above 7 the gain was 2-3%,
  inside noise.
- **oneDNN f16 GEMM is non-deterministic** for small M x N with large K (it picks a split-K kernel with float
  atomics). `GGML_SYCL_DNN_DETERMINISTIC=1` fixes it; without it, fixed-seed comparisons drift.
- **Any in-place weight repack must own every consumer of the tensor,** including multi-sequence ubatches and
  warmup.
- **Never enable `LLAMA_MTP_DEFER_CATCHUP`.** It is broken.
- **A 256-GRF XMX kernel next to 128-GRF kernels costs ~6.5 us per mode switch.** Keep register modes
  consistent inside a graph.
- **Smoke-test sampler changes,** not just output: request logprobs, `top_k 0` and tools between ordinary
  requests. A top-k re-attach crash (fixed in patch `0026`) passed fixed-seed screens, KL checks and real
  traffic before a logprobs request found it.

## Vision and video

- **Use the BF16 mmproj.** bf16 to f16 clips the exponent range, a known source of NaNs and garbage on Qwen-VL
  vision encoders. In our A/B BF16 cost nothing (372 vs 371 t/s) and does not fall back to the CPU on SYCL.
- **`--image-min-tokens 1024 --image-max-tokens 8192`** lets full-resolution photos through: ~2.2k tokens for
  a phone photo, ~8.1k for 4K. Image tokens prefill about 2.4x slower per token than text; that is the price
  of the detail. With patch 0002, `--cache-ram` makes re-sends nearly free.
- **Send video as an `image_url` part** with `data:video/mp4;base64,...`. A `video_url` part returns HTTP 400.
- **The client must budget frames.** `llama-server` samples at `--video-fps` (default 4) and does not cap the frame
  count. Cost is roughly `frames / 2 x 1024` tokens.
- **Control frame count without restarting the server** by re-timing the clip:

  ```bash
  ffmpeg -i in.mp4 -vf "fps=S,setpts=(S/4)*PTS" -r 4 out.mp4   # S = targetFrames / duration
  ```

- **The model cannot hear.** Audio in the mp4 is discarded; transcribe it separately and send the text.
- **MTP and vision together need patch 0001.** Without it, draft acceptance collapses after the first image in
  a chat. With it we see 72-80% acceptance on image turns vs ~87% on text.
