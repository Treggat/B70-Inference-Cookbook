# Muse Glimmer on llama.cpp

[Back to the llama.cpp chapter](README.md)

Muse Glimmer: version not recorded.

Worked. Our notes do not say which Muse Glimmer release this was. For Muse Glimmer 1.5, see the [Fusion recipe](../fusion/muse-glimmer-1.5-30b/README.md).

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | Q6_K_XL GGUF with its DFlash drafter and a Q8 vision mmproj |
| context | `-c 131072` |
| VRAM | 94.6% of the card with the model loaded and idle, 1.7 GiB free |
| build | b10357, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode, with the drafter | 29.3 and 33.2 t/s, same config, minutes apart | 2026-08-11, b10357 |
| decode, Q4 quant | 28.5 t/s | 2026-08-11, b10357 |
| prefill | ~349 t/s | 2026-08-11, b10357 |
| prefix reuse on a resent 4.4k prompt | 99.9% (4 tokens prefilled) | 2026-08-11, b10357 |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **The two decode numbers are why we distrust small gaps.** Same config, 13% apart.
- **`reasoning_effort` did nothing.** Low, medium and high gave byte-identical output at temperature 0, through the request field and through `chat_template_kwargs`. See [speculative decoding](EARLIER-MODELS.md#speculative-decoding).
- **`-ub 2048` returned HTTP 502** with 1.7 GiB of VRAM free. `-b 4096 -ub 1024` gave +8.3% prefill.
- **It reads prompts about half as fast as [Fable Fusion 711](qwen36-27b-fable-fusion-711.md)** (349 against 623 t/s), which matters for agent work.
- An image test read a code from a picture exactly with q8_0 KV.

## Credits

- The model's publisher is not in our notes.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
