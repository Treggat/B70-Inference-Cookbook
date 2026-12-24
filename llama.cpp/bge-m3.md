# bge-m3 on llama.cpp

[Back to the llama.cpp chapter](README.md)

bge-m3: embedding model.

Worked. Ran beside a chat model on the same card for three days.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | the same GGUF we ran on the CPU, so the vectors are the same |
| VRAM | 1.00 GiB loaded, 1.05-1.07 after long inputs |
| build | not recorded |

## Measured

| input | B70, beside a busy chat model | host CPU |
|---|---|---|
| 10 tokens | 0.02 s | 0.18 s |
| 562 tokens | 0.15 s | 1.06 s |
| 1,941 tokens | 0.25 s | 5.96 s |
| 5,475 tokens | 0.70 s | 28.1 s |

Measured 2026-10-05. The CPU is a Ryzen 5 5600.

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **It fits beside a large model.** A 27B chat model on vLLM loaded cold next to it and left about 2 GiB free.
- We took it off the card again to give the chat model that 1 GiB for its KV cache.

## Credits

- **[BAAI](https://huggingface.co/BAAI)**: bge-m3.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
