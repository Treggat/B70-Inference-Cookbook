# Earlier models on llama.cpp

[Back to the llama.cpp chapter](README.md)

Before the [Qwen3.8-27B recipe](qwen38-27b/README.md) we ran about a dozen other models on one B70 with llama.cpp
SYCL, from July to September 2026. None of them became a recipe. This page keeps what we measured and what we
learned, so you can skip the same tests.

Read it as a lab notebook, not as a recipe:

- **Stock upstream builds, none of our patches.** Release builds `b10066` to `b10816`. Each number names its build
  and date.
- **Nothing here was rerun on `b11095`**, the tag the recipe uses. A fault may be fixed there, and a speed may differ.
- **No raw result files.** These numbers come from our notes of the time. They were written before this book
  required a raw file next to every number.
- **Single runs.** One model measured 29.3 and then 33.2 t/s on the same config minutes apart (2026-08-11), so
  treat any gap under about 15% as unresolved.
- One stream, one card, `-ngl 99 -fa on -np 1` unless a row says otherwise. Decode is at a shallow context unless a
  depth is given.

## What ran

| model | quant, KV | decode | prefill | date, build | verdict |
|---|---|---|---|---|---|
| Magistral Small 2509 (dense 24B) | Q4_K_M, q8_0 KV, `-np 2` | 31-33 t/s | 768 / 583 / 411 t/s at 2k / 10k / 20k | 2026-07-21, b10066 | ran for weeks; prefill falls with depth |
| Magistral Small 2509 | Q4_K_M, f16 KV | 32.9 t/s shallow, 17.5 at 35k | 870 / 827 t/s at 17.6k / 35k | 2026-08-01, b10200 | text is right; image input returns garbage (see [KV cache type](#kv-cache-type-decides-the-speed-at-depth)) |
| Devstral Small 2 (dense 24B) | q8_0 KV | ~29-33 t/s | not measured | 2026-07-30, b10143 | works; its template rejects a second system message |
| Dolphin Mistral 24B Venice Edition | Q4_K_M, q8_0 KV | 31.5 t/s | not measured | 2026-07-30, b10143 | works, text only |
| Qwen3-Coder-30B-A3B (MoE) | Q5_K_M, f16 KV | 91 t/s at 1k, 25.4 at 60k, 17.6 at 101k | 1,414 / 1,155 / 857 t/s at 10k / 30k / 60k | 2026-07-28, b10133 | works; the full table is [below](#kv-cache-type-decides-the-speed-at-depth) |
| Qwen3-Coder-30B-A3B | IQ4_XS, f16 KV, 150k context | 23.2 t/s at 45k | 945 t/s at 45k | 2026-07-28, b10143 | works; the smaller quant buys the longer context |
| Qwen3.6-35B-A3B (MoE) | UD-Q4_K_XL, f16 KV | 79-81 t/s | not measured | 2026-07-30, b10143 | works |
| gpt-oss-20b | MXFP4, f16 KV | 54.3 t/s | not measured | 2026-07-31, b10143 | works; MXFP4 is fine on SYCL |
| GLM-4.7-Flash (30B-A3B MoE) | UD-Q4_K_XL, f16 KV | 35 t/s | not measured | 2026-07-31, b10143 | coherent, slow and wordy; a cold prefill and a cached one give different greedy output |
| Agents-A1 (hybrid MoE, vision) | Q4_K_M, f16 KV | 80 t/s warm (58 cold), 73 at 28k | 826 t/s at 28k | 2026-08-02, b10200 | works with images and tools; q8_0 KV corrupts its output |
| Qwen3.6-27B Fable Fusion 711 (dense hybrid, vision) | Q4_K_M, f16 KV | 23.7 t/s; 30.8 with MTP | ~623 t/s | 2026-08-11, b10357 | works; MTP adds 29% at 91.4% draft acceptance |
| Qwen3.6-27B Fable Fusion 711 | Q4_K_M, 204,800 context | 7.9 t/s at 186k | 486 t/s at 186k (6.4 minutes) | 2026-08-07, b10290 | recalls a marker from the top of a 185,666-token prompt |
| Muse Glimmer (version not recorded) | Q6_K_XL with its DFlash drafter | 29.3 and 33.2 t/s, same config | ~349 t/s | 2026-08-11, b10357 | works; 94.6% of VRAM at 131k of context |
| Qwen3.8-27B Fable 735 | Q4_K_M, f16 KV, no MTP | 25.3 / 18.8 / 14.9 / 12.4 t/s at 1k / 30k / 60k / 90k | 934-1,119 t/s | 2026-09-04, b10816 | the recipe's model family before MTP was on |
| Seed-OSS-36B (dense) | f16 KV, 32k context | 19.5 t/s | not measured | 2026-07-31, b10143 | **garbage on long output**; our notes say b10200 fixed it, speed not measured again |
| GLM-4-32B-0414 (dense) | f16 KV | not measured | not measured | 2026-07-31 and 08-01, b10143 and b10200 | **garbage on SYCL** on both builds |
| Laguna XS 2.1 | not recorded | not measured | not measured | 2026-07-29, b10143 | **garbage on SYCL**; the architecture was a week old upstream |
| bge-m3 (embeddings) | 1.00 GiB of VRAM | 5,475 tokens in 0.70 s | | 2026-10-05, build not recorded | the same GGUF on the host CPU took 28.1 s |

Seed-OSS-36B needs about 256 KB of f16 KV per token, so 32k of context is the ceiling on one 32 GB card.

## KV cache type decides the speed at depth

On these builds a quantized KV cache (`-ctk` / `-ctv`, any type, on K or V or both) keeps `-fa on` set but runs
attention on a slow fallback. With f16 KV, the default, the fused kernel runs. Per-token decode time grows linearly
with depth either way; the slope is about 2.3 ms per 1k tokens of context with q8_0 and 0.45 ms with f16.

Qwen3-Coder-30B-A3B Q5_K_M, same day, same file, output checked at every point (2026-07-28, b10133):

| depth | decode, q8_0 KV | decode, f16 KV | prefill, q8_0 KV | prefill, f16 KV |
|---|---|---|---|---|
| 1k | 64.3 t/s | 91.1 t/s | 1,234 t/s | not usable (first-run compile) |
| 10k | 26.5 | 64.9 | 882 | 1,414 |
| 30k | 11.6 | 39.8 | 452 | 1,155 |
| 60k | 6.27 | 25.4 | 255 | 857 |

A live agent session on the q8_0 config decoded at 3.45 t/s behind 120k tokens. That number started the test.
Mixing types (q8_0 on K only, or on V only) stayed on the slow path: 38.1 and 36.3 t/s at 10k, against 64.9 with
f16 on both.

The same effect on a later build and another model, Qwen3.8-27B Fable 735 Q4_K_M (2026-09-04, b10775, back to back; the
q8_0 run had a 204,800-token context, the f16 run 131,072):

| depth | q8_0 KV | f16 KV |
|---|---|---|
| 1k | 25.1 t/s | 25.3 t/s |
| 30k | 16.8 | 18.8 |
| 60k | 12.6 | 14.9 |
| 90k | 10.1 | 12.4 |

On real agent traffic at 32-49k that was 12-21% faster with f16. The gap is much smaller than on Qwen3-Coder.

What to do with it:

- **Drop the KV quant flags and shrink `-c` until f16 fits.** Qwen3-Coder Q5_K_M with f16 KV fits 102,400 tokens
  on 32 GB; f16 KV costs it about 96 KiB per token.
- **Measure at the depth you work at.** At 1k the two configs look the same.
- **It is per architecture, and it can be a correctness question.** q8_0 KV corrupted Agents-A1's output (July
  2026). Dense Mistral models were the other way round: f16 KV gave garbage on b10066, was fixed for text by b10200,
  and still returned the same garbage twice for an image request on b10200 while q8_0 KV read the image correctly.
  After any change to the KV type or the build, run an image request too, not only a text one.

The recipe's Tier B quantizes only the drafter's KV and keeps the target's f16, for the same reason.

## Check the text, not the speed

Three of the models above produced garbage that a speed number did not show.

- **A short right answer proves nothing.** Seed-OSS-36B gave byte-identical greedy output twice, answered a
  one-line question correctly at 19.5 t/s, then wrote 2,048 tokens of multilingual gibberish.
- **An HTTP 500 that says the output "does not match the expected peg-native format" means the model is producing
  garbage.** It reads like a template problem. `--reasoning-format none` removed the error on Seed-OSS and showed
  the gibberish under it.
- **Read the load log.** It is free and it catches what no request does. One GGUF had its two end-of-sequence ids
  flattened to one by the converter; llama.cpp said so at load, and nothing else would have.

The checks we ended up running on every new model, in order:

1. Read the lines llama.cpp prints while loading: context clamps, tokenizer warnings.
2. Send the same short prompt twice at temperature 0. The two answers must be identical and correct.
3. Read a long generation, a few hundred tokens at least.
4. Put a marker at the top of a long prompt (30k tokens or more) and ask for it back.
5. Send an image, if the model takes images.
6. Ask for a tool call.
7. Send two system messages, and a third after the user turn.

The last one is there because several templates raise `System message must be at the beginning.` on any system
message after the first: Devstral Small 2, Agents-A1 and Fable Fusion 711 all did. Agent clients send several. A
model can pass every other check and fail every request from an agent. The fix is `--chat-template-file` with a
template that folds the system messages into one.

A control worth having: Qwen3-Coder gave byte-identical greedy output over 282 tokens on this card, so SYCL can
hold a long deterministic generation. When a model drifts, suspect the model.

## Speculative decoding

- **MTP works when the heads ship in the weights.** Fable Fusion 711 went from 23.8 to 30.8 t/s (+29%) with
  `--spec-type draft-mtp`, 729 tokens drafted at 91.4% acceptance (2026-08-11, b10357).
- **N-gram drafting does nothing for code.** All five n-gram types on the same model, 1,200 tokens of code:
  three drafted nothing, one was accepted 7.6% of the time, and the cache type 13.8%, which made decode 10% slower
  than no drafter. On real agent traffic on b10775, `ngram-mod` was neutral: 18.3 against 18.7 t/s.
- **The drafter inherits the server's `-c`.** With a 131k or 204k context the draft allocates a KV cache that
  large and the server exits at start. We read that as "MTP crashes on SYCL" twice before reading the log. Lower
  `-c` first.
- **A separate small draft model needs the same vocabulary.** Qwen3-1.7B as a drafter for a Qwen3.6-27B target
  loads, logs that the vocabularies are not compatible, and then serves normally without ever drafting.
- **`reasoning_effort` did nothing on two templates.** On Muse Glimmer (b10357) low, medium and high gave
  byte-identical output at temperature 0. Magistral ignored it too (b10133), and returned empty content when the
  thinking used up the token budget. Compare the length of the reasoning text before you trust the switch.

## Prompt cache

- **Count what the server prefilled.** llama.cpp reports it as `timings.prompt_n`. A client's "cached tokens: 0"
  proves nothing, because llama.cpp does not send that field.
- **Hybrid models do reuse the prefix.** Resending a 4.3k-token prompt with a short suffix prefilled 4 tokens on a
  plain attention model and 516 on four hybrid ones (Fable Fusion 711, Qwen3.6-35B-A3B, Agents-A1 and one more):
  88% reuse (2026-08-11, b10357).
- **A timestamp in the system prompt breaks it.** One agent plugin wrote the time to the millisecond into every
  request, so the whole conversation was prefilled on every turn.

## A second card of another make

One `llama-server` can drive an NVIDIA card and the B70 together. Upstream's release builds load backends at run
time, so the CUDA backend library from the CUDA build of the same build number can be placed next to the SYCL
binary. We ran an RTX 3080 (10 GB, on a PCIe 3.0 x4 slot) beside the B70.

Qwen3-Coder-30B-A3B IQ4_XS, `-c 16384`, a 13,263-token prompt and 2,500 generated tokens (2026-08-03, b10223):

| placement | prefill | decode |
|---|---|---|
| B70 alone | 646.6 t/s | 37.5 t/s |
| layers split 23 / 77 (`-ts 23,77`) | 786.6 | 45.0 |
| dense layers on the 3080, MoE experts on the B70 | 836.0 | 37.0 |

- **The layer split gained about 20% on both.** The x4 slot did not limit it.
- **The expert split helps prefill only**, and only on models with full attention in every layer. On a hybrid MoE
  it was 3-4% slower on both (805.3 / 72.3 against 778.9 / 69.3 t/s).
- **Do not start the container with `--runtime=nvidia`.** Level Zero then finds no device and the server exits
  with "No device of requested type available", while every device node is present. Pass the NVIDIA device nodes
  with `--device` instead.
- **llama.cpp uses every registered device unless `-dev` says otherwise.** Once the CUDA backend loads, every
  model without `-dev SYCL0` spreads over both cards.
- **The backend library and the server must be the same build number.**

We took it out again the same day and later added a second B70, which needs none of this.

## Smaller findings

- **Vulkan at depth** (Qwen3-Coder, q8_0 KV, b10143): prefill 168 t/s at 10k and 60 t/s at 30k, decode 15.1 and
  6.06 t/s. Slower than the slow SYCL path at every point. GLM-4-32B was the one model that ran correctly on Vulkan
  and not on SYCL.
- **Newer builds did not add speed.** b10143 to b10200, an older build to b10357, and b10775 to b10816 each measured the
  same on the same weights and flags. The exception: b10290 made Magistral's prefill flat, 961 t/s at 22k and 805
  at 43k where the older build gave 397 and 228.
- **`-b` / `-ub` tuning does not carry over between models.** +22% prefill on one, flat on its sibling, and HTTP
  502 at `-ub 2048` on a model with 1.7 GiB of VRAM free.
- **A MoE with 3B active parameters decodes two to three times faster than a dense 24B** on this card: 73-91 t/s
  against 31-33. Decode is limited by how many bytes of weights each token reads.
- **The first request after a load is slow.** SYCL compiles kernels on first use: 58 t/s cold against 80 warm on
  Agents-A1.
- **`-c` above the model's trained context is clamped.** Old builds did it silently; b10200 prints a warning.
