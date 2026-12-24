# Dolphin Mistral 24B Venice Edition on llama.cpp

[Back to the llama.cpp chapter](README.md)

Dolphin Mistral 24B Venice Edition: dense 24B, text only.

Worked. Served for role-play text for about a week.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | Q4_K_M GGUF, 14.33 GB |
| KV cache | q8_0, the dense Mistral rule (see [Magistral](magistral-small-2509.md)) |
| context | `-c 131072` |
| build | b10143, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode | 31.5 t/s | 2026-07-30, b10143 |
| prefill, short prompt | 174 t/s | 2026-07-30, b10143 |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- The 174 t/s prefill is from a short prompt, where start-up cost dominates. It is not a prefill rate for long prompts.
- **The GGUF is not in the publisher's own GGUF repo**, which held only a README when we looked. We used bartowski's quant.
- The architecture is `mistral3` with a 131,072-token context. There is no mmproj, so no image input.
- Greedy output was identical twice, and prose at temperature 0.8 read clean.

## Credits

- **[Cognitive Computations / Dolphin](https://huggingface.co/dphn)**: the model.
- **[bartowski](https://huggingface.co/bartowski)**: the GGUF quant.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
