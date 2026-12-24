# Qwen3-Coder-30B-A3B on llama.cpp

[Back to the llama.cpp chapter](README.md)

Qwen3-Coder-30B-A3B: MoE, about 3B active.

Worked. Our coding model from late July to mid August 2026, and the model the KV cache finding came from.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | Q5_K_M GGUF (21.73 GB); IQ4_XS (16.38 GB) for a longer context |
| KV cache | f16, by passing no KV type flags |
| context | `-c 102400` with Q5_K_M, `-c 153600` with IQ4_XS |
| builds | b10133 to b10223, stock upstream SYCL |

The command we served it with, run from the folder that holds `llama-server`:

```bash
llama-server -m Qwen3-Coder-30B-A3B-Instruct-Q5_K_M.gguf \
  -ngl 99 -fa on -fit off -np 1 --kv-unified -c 102400 \
  --temp 0.7 --top-p 0.8 --top-k 20 --repeat-penalty 1.05 --jinja
```

## Measured

| depth | decode, q8_0 KV | decode, f16 KV | prefill, q8_0 KV | prefill, f16 KV |
|---|---|---|---|---|
| 1k | 64.3 t/s | 91.1 t/s | 1,234 t/s | not usable (first-run compile) |
| 10k | 26.5 | 64.9 | 882 | 1,414 |
| 30k | 11.6 | 39.8 | 452 | 1,155 |
| 60k | 6.27 | 25.4 | 255 | 857 |

Q5_K_M, same day and file, output checked at every point (2026-07-28, b10133). More points:

| what | speed | date, build |
|---|---|---|
| Q5_K_M, f16 KV, 101,617-token prompt | decode 17.58 t/s, prefill 644 t/s (157.7 s cold) | 2026-07-28, b10133 |
| IQ4_XS, f16 KV, at 45k | decode 23.2 t/s, prefill 945 t/s | 2026-07-28, b10143 |
| Q5_K_M, f16 KV, shallow / 17.6k / 35k | decode 100 / 52.5 / 38.1 t/s | 2026-08-01, b10200 |
| Q5_K_M, q8_0 KV, live agent session at 120k | decode 3.45 t/s | 2026-07-27, b10133 |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **Quantized KV is the slow path.** The 3.45 t/s session above became 17.58 t/s at the same depth by dropping the KV flags. The whole story is in [KV cache type](EARLIER-MODELS.md#kv-cache-type-decides-the-speed-at-depth).
- **What fits in 32 GB with f16 KV** (about 96 KiB per token): Q5_K_M with 102,400 tokens, or IQ4_XS with 153,600. Q4_K_M (18.56 GB) with 150k did not fit, and Q5_K_M with 128k failed at the edge.
- **It recalled a marker from the top of a 101,617-token prompt**, so the long context is usable, not only allocated.
- **q8_0 KV does not corrupt this model**, unlike [Agents-A1](agents-a1.md). It only slows it.
- **Greedy output was byte-identical over 282 tokens**, which made it our control when another model drifted.
- **Lower the client's context limit to match `-c`**, or an agent client will send more than the server holds.
- This is the model we tested with an NVIDIA card beside the B70 ([a second card of another make](EARLIER-MODELS.md#a-second-card-of-another-make)) and on Vulkan ([smaller findings](EARLIER-MODELS.md#smaller-findings)).

## Credits

- **[Qwen team, Alibaba](https://huggingface.co/Qwen)**: Qwen3-Coder-30B-A3B-Instruct.
- **[Unsloth](https://huggingface.co/unsloth)**: the GGUF quants.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
