# Qwen3.6-27B Fable Fusion 711 on llama.cpp

[Back to the llama.cpp chapter](README.md)

Qwen3.6-27B Fable Fusion 711: dense hybrid 27B, vision, MTP heads.

Worked. Served from August 2026 until the Qwen3.8 merges replaced it. The [Qwen3.8-27B recipe](qwen38-27b/README.md) covers those.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | Q4_K_M GGUF (16.81 GB) with its mmproj; the MTP variant for speculative decoding |
| KV cache | f16 |
| context | `-c 131072`, later `-c 204800`; `-c 32768` when MTP was first turned on |
| flags | `--image-min-tokens 1024 --reasoning-preserve`, both asked for by the load log; `--chat-template-file` with a patched template |
| sampling | `--temp 1.0 --top-p 0.95 --top-k 20` |
| builds | b10290 and b10357, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode, no MTP | 23.7 and 23.8 t/s | 2026-08-11, an older build and b10357 |
| decode, MTP (`--spec-type draft-mtp`) | 30.8 t/s, 91.4% of 729 drafted tokens accepted | 2026-08-11, b10357 |
| decode, MTP, on code / prose | 36.7 t/s at 85% acceptance / 29.6 t/s | 2026-08-15, b10357 |
| prefill | ~623 t/s | 2026-08-11, b10357 |
| 185,666-token prompt, `-c 204800` | prefill 486 t/s (6.4 minutes), decode 7.9 t/s | 2026-08-07, b10290 |
| Q5_K_M with MTP | 30.2 t/s at 98.3% of VRAM, against Q4_K_M's 32.7 at 89.8% | 2026-08-11, b10357 |
| prefix reuse on a resent 4.3k prompt | 88% | 2026-08-11, b10357 |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **MTP added 29%.** The heads were trained on these weights, so they predict its output better than a separate draft model can. See [speculative decoding](EARLIER-MODELS.md#speculative-decoding).
- **Q4_K_M is the right quant.** Q5_K_M was slower and left 0.5 GiB free.
- **The drafter inherits `-c`.** At 131k or 204k the server exited at start, which we first read as an MTP crash. It ran at `-c 32768`.
- **No small draft model fits it.** Qwen3-1.7B has another vocabulary; the server logs that and then serves without drafting.
- **N-gram drafting did nothing on code**: the best type was accepted 13.8% of the time and made decode 10% slower.
- **`-b 4096 -ub 2048` gave +22% prefill on the MTP weights and nothing on the base weights.**
- **Its template rejects a second system message.** We served a patched one. See [the checks](EARLIER-MODELS.md#check-the-text-not-the-speed).
- **It is a thinking model.** A caller with a small `max_tokens` gets empty content when the thinking uses the budget; `enable_thinking: false` in `chat_template_kwargs` works on this template.
- Greedy output was byte-identical at 105 and at about 3,000 tokens. Images and tool calls worked. It recalled a marker from the top of the 185,666-token prompt.

## Credits

- **[DavidAU](https://huggingface.co/DavidAU)**: the Fable Fusion 711 merge and its MTP GGUF.
- **[Qwen team, Alibaba](https://huggingface.co/Qwen)**: Qwen3.6-27B.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
