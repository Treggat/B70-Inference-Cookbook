# GLM-4.7-Flash on llama.cpp

[Back to the llama.cpp chapter](README.md)

GLM-4.7-Flash: 30B-A3B MoE.

Coherent, but slow and wordy. Not kept.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | UD-Q4_K_XL GGUF |
| KV cache | f16 |
| context | `-c 131072` |
| sampling | `--temp 0.7 --top-p 1.0 --min-p 0.01`, as the quant's publisher recommends |
| build | b10143, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode | 35 t/s | 2026-07-31, b10143 |
| prefill | not measured | |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **Greedy output is not reproducible between a cold prefill and a cached one.** The first run differed; the second and third were byte-identical to each other. The long output was coherent and correct either way, so we read it as a numeric difference between the two prefill paths, not as corruption.
- **It used 2,595 tokens to answer a question that asked for 250 words.**
- For scale: [Qwen3-Coder-30B-A3B](qwen3-coder-30b-a3b.md), also a 30B MoE with 3B active, decoded at 100 t/s on the next day's build.

## Credits

- **[Z.ai](https://huggingface.co/zai-org)**: GLM-4.7-Flash.
- **[Unsloth](https://huggingface.co/unsloth)**: the GGUF quant.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
