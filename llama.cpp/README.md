# llama.cpp on the B70

[Back to the engines](../README.md)

llama.cpp runs GGUF files with one server program and few moving parts. Its SYCL backend drives the B70.

**State: finished, October 2026.** We moved to other engines and this chapter gets no new work. The recipe stays because it is complete: every patch it
needs is in its folder. The same patches as git commits are in our archived fork,
[Treggat/llama.cpp-b70-patches](https://github.com/Treggat/llama.cpp-b70-patches).

## Recipes

| recipe | model | format | what's in it | speed on one B70 |
|---|---|---|---|---|
| [**Qwen3.8-27B**](qwen38-27b/README.md) | the Qwen3.8-27B family, any GGUF with the MTP tensors | Q4_K_M | two tiers: upstream plus 3 patches (small, what most people should run), or all 27 patches with our XMX kernels (about twice the decode speed); images, video and MTP in one server | ~36-38 t/s with 3 patches, ~75-80 t/s with all 27, both at 30-75k of context on real agent traffic |

## Earlier models

Before that recipe we ran about a dozen other models on stock llama.cpp SYCL builds, July to September 2026: Magistral,
Qwen3-Coder-30B-A3B, Qwen3.6, gpt-oss-20b, Agents-A1 and others. None became a recipe. [Earlier models](EARLIER-MODELS.md)
has their speeds, the three that produced garbage, and what we learned: why a quantized KV cache was up to four times
slower at depth, the checks we ran on every new model, and a B70 next to an NVIDIA card in one server.

## Choose it when

- your model is a GGUF file
- you want one binary and one command
- one conversation at a time is enough

For many streams at once, or the newest models, use [vLLM](../vllm/README.md).
