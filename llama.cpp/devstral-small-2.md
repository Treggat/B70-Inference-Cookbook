# Devstral Small 2 on llama.cpp

[Back to the llama.cpp chapter](README.md)

Devstral Small 2: dense 24B.

Worked. Tested as a coding model, not kept.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | GGUF, quant not recorded |
| KV cache | q8_0, on purpose: it is a dense Mistral model like Magistral, where f16 KV gave garbage on older builds |
| build | b10143, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode | ~29-33 t/s | 2026-07-30, b10143 |
| prefill | not measured | |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **Its template rejects a second system message** with `System message must be at the beginning.` Agent clients send several, so every agent request failed until we served it with `--chat-template-file` and a template that folds them into one. See [the checks](EARLIER-MODELS.md#check-the-text-not-the-speed).
- Same speed band as the other dense 24B Mistral models here ([Magistral](magistral-small-2509.md), [Dolphin Venice](dolphin-mistral-24b-venice.md)).

## Credits

- **[Mistral AI](https://huggingface.co/mistralai)**: Devstral Small 2.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
