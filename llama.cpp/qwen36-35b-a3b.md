# Qwen3.6-35B-A3B on llama.cpp

[Back to the llama.cpp chapter](README.md)

Qwen3.6-35B-A3B: hybrid MoE, thinking.

Worked. Tested as a coding model, not kept.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | UD-Q4_K_XL GGUF |
| KV cache | f16 |
| build | b10143, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode | 79-81 t/s | 2026-07-30, b10143 |
| prefill | not measured | |
| prefix reuse on a resent 4.3k prompt | 88% | 2026-08-11, b10357 |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **It stalled in the middle of an agent task** and needed a nudge. Clients that speak the OpenAI format drop `reasoning_content` from the history, and this model loses its place without it. Keep the thinking in the template (`preserve_thinking`) or serve with `--reasoning-format none`.
- It wrote the best code of the three models in that test, on one task each. That is one run, not a ranking.
- The prefix reuse number is explained under [prompt cache](EARLIER-MODELS.md#prompt-cache).

## Credits

- **[Qwen team, Alibaba](https://huggingface.co/Qwen)**: Qwen3.6-35B-A3B.
- **[Unsloth](https://huggingface.co/unsloth)**: the GGUF quant.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
