# llama.cpp on the B70

[Back to the engines](../README.md)

llama.cpp runs GGUF files with one server program and few moving parts. Its SYCL backend drives the B70.

**State: finished, October 2026.** We moved to other engines and this chapter gets no new work. The recipe stays because it is complete: every patch it
needs is in its folder. The same patches as git commits are in our archived fork,
[Treggat/llama.cpp-b70-patches](https://github.com/Treggat/llama.cpp-b70-patches).

## Archive

The chapter's one recipe. We no longer run it: the model moved to vLLM in October 2026. Its page and patches stay as
they were.

| recipe | model | format | what's in it | speed on one B70 |
|---|---|---|---|---|
| [**Qwen3.8-27B**](qwen38-27b/README.md) | the Qwen3.8-27B family, any GGUF with the MTP tensors | Q4_K_M | two tiers: upstream plus 3 patches (small, what most people should run), or all 27 patches with our XMX kernels (about twice the decode speed); images, video and MTP in one server | ~36-38 t/s with 3 patches, ~75-80 t/s with all 27, both at 30-75k of context on real agent traffic |

## Models without a recipe

Before that recipe we ran these on stock llama.cpp SYCL builds, July to October 2026. None became a recipe, and each has
its own page of notes: what we ran, what we measured, what broke. The numbers are single runs from our notes, on builds
`b10066` to `b10816` without our patches, and were not rerun on `b11095`.

| model | quant, KV | decode | date, build | verdict |
|---|---|---|---|---|
| [**Magistral Small 2509**](magistral-small-2509.md) | Q4_K_M, q8_0 KV | 31-33 t/s | 2026-07-21, b10066 | worked; our main model for weeks |
| [**Devstral Small 2**](devstral-small-2.md) | q8_0 KV | ~29-33 t/s | 2026-07-30, b10143 | worked; template rejects a second system message |
| [**Dolphin Mistral 24B Venice Edition**](dolphin-mistral-24b-venice.md) | Q4_K_M, q8_0 KV | 31.5 t/s | 2026-07-30, b10143 | worked, text only |
| [**Qwen3-Coder-30B-A3B**](qwen3-coder-30b-a3b.md) | Q5_K_M, f16 KV | 91 t/s at 1k, 39.8 at 30k, 17.6 at 101k | 2026-07-28, b10133 | worked; our coding model for three weeks |
| [**Qwen3.6-35B-A3B**](qwen36-35b-a3b.md) | UD-Q4_K_XL, f16 KV | 79-81 t/s | 2026-07-30, b10143 | worked; stalls when the client drops its reasoning |
| [**gpt-oss-20b**](gpt-oss-20b.md) | MXFP4, f16 KV | 54.3 t/s | 2026-07-31, b10143 | worked; MXFP4 is fine on SYCL |
| [**GLM-4.7-Flash**](glm-47-flash.md) | UD-Q4_K_XL, f16 KV | 35 t/s | 2026-07-31, b10143 | coherent, slow and wordy |
| [**Agents-A1**](agents-a1.md) | Q4_K_M, f16 KV | 80 t/s, 73 at 28k | 2026-08-02, b10200 | worked with images and tools; q8_0 KV corrupts it |
| [**Qwen3.6-27B Fable Fusion 711**](qwen36-27b-fable-fusion-711.md) | Q4_K_M, f16 KV | 23.7 t/s; 30.8 with MTP | 2026-08-11, b10357 | worked; MTP adds 29% |
| [**Muse Glimmer**](muse-glimmer.md) | Q6_K_XL with its DFlash drafter | 29.3 and 33.2 t/s, same config | 2026-08-11, b10357 | worked; 94.6% of VRAM at 131k |
| [**Qwen3.8-27B Fable 735**](qwen38-27b-fable-735.md) | Q4_K_M, f16 KV | 25.3 t/s at 1k, 12.4 at 90k; 37.0 with MTP on agent traffic | 2026-09-04, b10816 | worked; the recipe's model family on stock builds |
| [**Seed-OSS-36B**](seed-oss-36b.md) | f16 KV, 32k context | 19.5 t/s | 2026-07-31, b10143 | **garbage on long output**; fixed on b10200 by our notes, not measured again |
| [**GLM-4-32B-0414**](glm-4-32b-0414.md) | f16 KV | not measured | 2026-07-31 and 08-01, b10143 and b10200 | **garbage on SYCL**; correct on Vulkan |
| [**Laguna XS 2.1**](laguna-xs-21.md) | not recorded | not measured | 2026-07-29, b10143 | **garbage on SYCL**; the architecture was a week old upstream |
| [**bge-m3**](bge-m3.md) | 1.00 GiB of VRAM | 5,475 tokens in 0.70 s | 2026-10-05, build not recorded | worked; 40 times faster than the host CPU on long inputs |

What they taught us together is in [the findings](EARLIER-MODELS.md): why a quantized KV cache was up to four times
slower at depth, the checks we ran on every new model, speculative decoding, the prompt cache, and a B70 next to an
NVIDIA card in one server.

## Choose it when

- your model is a GGUF file
- you want one binary and one command
- one conversation at a time is enough

For many streams at once, or the newest models, use [vLLM](../vllm/README.md).
