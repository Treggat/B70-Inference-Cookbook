# Magistral Small 2509 on llama.cpp

[Back to the llama.cpp chapter](README.md)

Magistral Small 2509: dense 24B, vision.

Worked. It was our main model for weeks in July and August 2026.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | Q4_K_M GGUF with its vision mmproj |
| KV cache | q8_0 (`--cache-type-k q8_0 --cache-type-v q8_0`) |
| context | `-c 204800` asked for; the server clamps it to the trained 131,072 |
| slots | `-np 2` |
| builds | b10066 to b10290, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode, shallow, q8_0 KV | 31-33 t/s | 2026-07-21, b10066 |
| prefill at 2k / 10k / 20k, q8_0 KV | 768 / 583 / 411 t/s | 2026-07-21, b10066 |
| decode, q8_0 KV | 30.8 and 31.4 t/s | 2026-08-01, b10143 and b10200 |
| prefill at 3.5k / 17.6k / 35k, q8_0 KV | 760 / 398 / 229 t/s | 2026-08-01, same on both builds |
| decode, f16 KV | 32.9 t/s shallow, 17.5 at 35k | 2026-08-01, b10200 |
| prefill at 17.6k / 35k, f16 KV | 870 / 827 t/s | 2026-08-01, b10200 |
| prefill at 22k / 43k | 961 / 805 t/s | 2026-08-07, b10290 |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **Prefill falls with depth on q8_0 KV** and stays flat on f16. See [KV cache type](EARLIER-MODELS.md#kv-cache-type-decides-the-speed-at-depth).
- **f16 KV was a correctness problem on this model.** It gave garbage on b10066. b10200 fixed text, but an image request with f16 KV still returned the same garbage twice, while q8_0 KV read the image correctly. We stayed on q8_0.
- **f16 KV fits about 64k of context** on 32 GB for this model; q8_0 fits the full 131k.
- **`reasoning_effort: none` and `enable_thinking: false` are ignored.** The template has no thinking switch; the thinking instruction is part of its default system message. The model thinks anyway and can return empty content with `finish_reason: length`.
- **Send your own system message to turn thinking off.** The template adds its thinking instructions only when the request has no system message. Same prompt, temperature 0: 24.8 s and 742 tokens by default, 0.6 s and 8 tokens with our own system message, same correct answer (b10133).
- **N-gram speculative decoding crashed on long prompts** on b10066. It did not crash on b10775 with another model.
- **A dense 24B decodes at about 31-33 t/s here.** Only a smaller or a MoE model goes faster on this card.

## Credits

- **[Mistral AI](https://huggingface.co/mistralai)**: Magistral Small 2509.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
