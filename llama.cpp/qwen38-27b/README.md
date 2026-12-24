# Qwen3.8-27B on llama.cpp

[Back to the llama.cpp chapter](../README.md)

**We no longer run this recipe.** We moved this model to vLLM in October 2026 ([Status](#status)). The page is kept
as it is and is no longer updated.

How to run a dense 27B hybrid (the Qwen3.8-27B family, any GGUF that ships the MTP tensors) on one **Intel Arc Pro B70 (32 GB)** with llama.cpp
SYCL, with fast prefill, image and video input, and MTP speculative decoding in the same `llama-server`.

This is a record of about a month of measured work on one box, written so you can skip the parts that did not
pay off. It has two tiers:

| tier | what you build | decode at 30-75k depth | fresh prefill, 40k prompt |
|---|---|---|---|
| **A. Stock + 3 patches** | upstream `b11095` + patches `0001`-`0003` from [`patches/`](patches/) | ~36-38 t/s | ~900-1000 t/s |
| **B. Full XMX build** | upstream `b11095` + all 27 patches in [`patches/`](patches/) | **~75-80 t/s** | **~1,230 t/s** |

Tier A is small, easy to rebase, and is what most people should run. Tier B roughly doubles decode, but it is
27 patches (~17.5k lines, mostly SYCL kernels) pinned to one upstream tag, most of it behind environment
switches, and it is **no longer maintained** (see [Status](#status)). Everything needed to build either tier is in
this folder.

## Start here

1. [Hardware checklist](../../docs/hardware.md): ReBAR, PCIe link, memory.
2. [Recipe](docs/RECIPE.md): build either tier in Docker, launch it, images and video.
3. [Results](docs/RESULTS.md): the measured numbers, and what the three patches fix.
4. [Pitfalls](docs/PITFALLS.md): everything we tried that did not help.
5. [Measuring honestly](../../docs/measuring.md): how not to fool yourself.

This recipe has no raw result files: it was written before we kept them.

## The short version

- **SYCL, not Vulkan.** Vulkan was 208 vs 902 t/s prefill and 7.6 vs 35.8 t/s decode on this card.
- **`-b 4096 -ub 2048`** is the biggest prefill lever. The default `-ub 512` leaves the card idle.
- **MTP (`--spec-type draft-mtp`)** takes decode from ~26 to ~42 t/s on Tier A. The MTP heads ship inside the
  GGUF; there is no separate draft model.
- **Stock llama.cpp cannot run MTP and vision together correctly.** Patch 0001 fixes that. Patch 0002 cuts
  the cost of returning to a long image chat from minutes to 0.6 s.
- **Q4_K_M is the right quant.** Q5 was slower and left no room for context.
- **Decode is about 98% GPU-bound.** Host-side tuning was never the lever; the kernels were.
- **XMX (`joint_matrix`) needs the oneAPI 2026.1 runtime.** 2025.3 reports no matrix aspect on Battlemage.

## Status

Finished, October 2026. We moved our main server to vLLM (the [vLLM chapter](../../vllm/README.md)),
so neither tier gets new work. Upstream has moved on;
if you port the patches to a newer tag, expect conflicts in `ggml-sycl` and `tools/server`.

The same 27 patches exist as git history, one commit each, on branch `build/b11095-seats-cachefix` of our
archived fork [Treggat/llama.cpp-b70-patches](https://github.com/Treggat/llama.cpp-b70-patches) (last commit
`14964cee31`). Start there for a port; the [recipe](docs/RECIPE.md#or-clone-the-patched-tree) shows the clone.
The patch files in this folder and that branch give the same source tree.

## Credits

- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors): everything here is a patch on top of it.
- **[praneshgo](https://github.com/praneshgo)**: patch `0004` is a cherry-pick of their probabilistic drafter,
  upstream PR [#27694](https://github.com/ggml-org/llama.cpp/pull/27694).
- **Anant Shrivastava**: patch `0005` is a cherry-pick of their SYCL MMVQ fusion work, upstream PR
  [#28931](https://github.com/ggml-org/llama.cpp/pull/28931).
- **[DavidAU](https://huggingface.co/DavidAU)** for the
  [Qwen3.8-27B 709-L merge](https://huggingface.co/DavidAU/Qwen3.8-27B-TWIN-TURBO-Fable-Cold-Fusion-709-L-Uncensored-NM-DAU-NEO-MTP-GGUF)
  the numbers were measured on.
- **Claude** (Anthropic; Claude Opus 5.5 and Claude Fable 5.1, through Claude Code): co-wrote the patches and kernels,
  ran the A/B measurements and helped write this cookbook. Each patch says which model assisted in its
  `Assisted-by:` line.

## Licence

The patches are derived from [llama.cpp](https://github.com/ggml-org/llama.cpp) and carry its MIT
licence ([LICENSE](patches/LICENSE)). The text of this recipe is MIT as well.

## Layout

| path | what it is |
|---|---|
| `patches/` | the 27 patches for upstream tag `b11095`, in order; the message at the top of each says what it adds |
