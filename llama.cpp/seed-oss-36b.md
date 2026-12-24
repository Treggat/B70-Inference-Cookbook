# Seed-OSS-36B on llama.cpp

[Back to the llama.cpp chapter](README.md)

Seed-OSS-36B: dense 36B, thinking.

**Did not work on b10143: garbage on long output.** Our notes say b10200 fixed it; we did not measure it again.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | GGUF, 20.52 GB |
| KV cache | f16, about 256 KB per token |
| context | `-c 32768`, the ceiling on one 32 GB card with this KV size |
| sampling | `--temp 1.1 --top-p 0.95`; thinking is unlimited by default, so callers must send `max_tokens` |
| build | b10143, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode, on a short correct answer | 19.5 t/s | 2026-07-31, b10143 |
| prefill | not measured | |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **It passed the short checks and failed the long one.** Greedy output was byte-identical twice, and a one-line question got the right answer. A long generation was 2,048 tokens of multilingual gibberish.
- **The first sign was an HTTP 500** saying the output "does not match the expected peg-native format". That error means the model is producing garbage. `--reasoning-format none` removed the error and showed the gibberish. See [the checks](EARLIER-MODELS.md#check-the-text-not-the-speed).
- With a second card the context ceiling would rise: 49,152 tokens need about 32.5 GB and 65,536 about 36.5 GB.

## Credits

- **[ByteDance Seed](https://huggingface.co/ByteDance-Seed)**: Seed-OSS-36B.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
