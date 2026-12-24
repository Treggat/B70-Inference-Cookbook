# Agents-A1 on llama.cpp

[Back to the llama.cpp chapter](README.md)

Agents-A1: hybrid MoE, vision.

Worked, with images and tools.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | the official Q4_K_M GGUF (21.17 GB) with its mmproj (0.9 GB) |
| KV cache | f16. q8_0 corrupts this model's output |
| context | `-c 131072` |
| sampling | temperature 0.85, top-p 0.95, top-k 20, presence penalty 1.1, `--jinja` |
| builds | b10200 and b10357, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode, long generation | 80 t/s warm, 58 cold | 2026-08-02, b10200 |
| decode behind a 27.9k prompt | 73 t/s | 2026-08-02, b10200 |
| prefill at 28k | 826 t/s | 2026-08-02, b10200 |
| decode | 82.3 and 82.5 t/s | 2026-08-11, an older build and b10357 |
| prefix reuse on a resent 4.3k prompt | 88% | 2026-08-11, b10357 |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **q8_0 KV corrupts its output** (July 2026, an older build). Use f16. See [KV cache type](EARLIER-MODELS.md#kv-cache-type-decides-the-speed-at-depth).
- **Images work on SYCL with f16 KV**: it read a code and a shape from a test image exactly. Tool calls came back structured, with no text leaking into the content.
- **A fault at 30k from July was gone on b10200.** It recalled a marker from a 27.9k prompt.
- **Its template rejects a second system message**, so every request from an agent client failed until we served a patched template with `--chat-template-file`. It had passed every other check first. See [the checks](EARLIER-MODELS.md#check-the-text-not-the-speed).
- **Splitting it over two cards did not help.** Only about 10 of its 40 layers are full attention, so there is little to move. See [a second card of another make](EARLIER-MODELS.md#a-second-card-of-another-make).
- The first request after a load is slow: 58 against 80 t/s.

## Credits

- **[InternScience](https://huggingface.co/InternScience)**: Agents-A1 and its GGUF.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
