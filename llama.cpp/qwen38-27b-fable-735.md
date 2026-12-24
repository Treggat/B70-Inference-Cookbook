# Qwen3.8-27B Fable 735 on llama.cpp

[Back to the llama.cpp chapter](README.md)

Qwen3.8-27B Fable 735: dense hybrid 27B, vision, MTP heads.

Worked. A sibling of the 709-L merge that the [Qwen3.8-27B recipe](qwen38-27b/README.md) was measured on. These are its numbers on stock builds, before any of our patches.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | Q4_K_M GGUF with its mmproj; the MTP variant from 2026-09-04 evening |
| KV cache | q8_0 with `-c 204800` at first, then f16 with `-c 131072` |
| MTP | `--spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.5` |
| builds | b10775 and b10816, stock upstream SYCL |

## Measured

| depth | decode, q8_0 KV | decode, f16 KV |
|---|---|---|
| 1k | 25.1 t/s | 25.3 t/s |
| 30k | 16.8 | 18.8 |
| 60k | 12.6 | 14.9 |
| 90k | 10.1 | 12.4 |

No MTP, back to back (2026-09-04, b10775). Prefill was 934-1,119 t/s. More points:

| what | speed | date, build |
|---|---|---|
| coding agent at 32-35k, no MTP, q8_0 / f16 KV | 16.2 / 18.7 t/s | 2026-09-04, b10775 |
| second agent at 40-49k, no MTP, q8_0 / f16 KV | 13.6 / 16.4 t/s (median) | 2026-09-04, b10775 |
| coding agent at 32-36k, MTP on | 37.0 t/s, 88% acceptance | 2026-09-04, b10816 |
| MTP on, code at 1k / 30k | 45.7 / 38.3 t/s | 2026-09-04, b10816 |
| MTP on, image turn at 60-96k | 21.5-25.4 t/s | 2026-09-04, b10816 |
| MTP on, text at 60k / 96k | 21.8-27.9 / 23.9 t/s (14.9 / 12.4 without) | 2026-09-04, b10816 |
| one day of all traffic, 777 requests | 30.1 t/s, 89.2% acceptance | 2026-09-05, b10816 |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **Agents never see the shallow speed.** Ours started every session with a 32k or 40k system prompt, where this model did 15-16 t/s, not 25.
- **f16 KV was 12-21% faster on real traffic** and the gain grew with depth. See [KV cache type](EARLIER-MODELS.md#kv-cache-type-decides-the-speed-at-depth).
- **MTP doubled real-traffic decode** (18.7 to 37.0 t/s) and worked in the same server as image input on stock b10816.
- **The default draft settings won** a sweep of n-max 2, 3, 4, 6 and p-min 0.3, 0.5, 0.7.
- **Temperature 0.7 against 1.0 changed nothing measurable**: 88.7% against 85.0% acceptance, 35.7 against 37.4 t/s, one run each.
- **b10816 measured the same as b10775** at every depth.
- **`ngram-mod` drafting was neutral** on the same traffic: 18.3 against 18.7 t/s.
- **A timestamp in the system prompt broke the prompt cache** for one agent. See [prompt cache](EARLIER-MODELS.md#prompt-cache).
- **Cutting the agent's first prompt from 32,140 to 17,586 tokens** saved about 14 s of prefill on every session start, at 1,040 t/s.

## Credits

- **[DavidAU](https://huggingface.co/DavidAU)**: the Fable 735 merge and its MTP GGUF.
- **[Qwen team, Alibaba](https://huggingface.co/Qwen)**: Qwen3.8-27B.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
