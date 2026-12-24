# gpt-oss-20b on llama.cpp

[Back to the llama.cpp chapter](README.md)

gpt-oss-20b: MoE, harmony format.

Worked on llama.cpp. We later served it on vLLM instead: see the [vLLM recipe](../vllm/gpt-oss-20b/README.md).

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | MXFP4 GGUF |
| KV cache | f16 |
| context | `-c 131072` |
| sampling | `--temp 1.0 --top-p 1.0` |
| build | b10143, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode | 54.3 t/s | 2026-07-31, b10143 |
| prefill | not measured | |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **MXFP4 works on the SYCL backend.** That was the open question. Greedy output was byte-identical twice, and a 469-token answer read clean.
- The vLLM recipe measured 117 t/s on one stream with other prompts, months later. The two numbers are not a comparison.

## Credits

- **[OpenAI](https://huggingface.co/openai)**: gpt-oss-20b.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
