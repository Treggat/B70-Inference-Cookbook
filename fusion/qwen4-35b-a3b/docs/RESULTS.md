# Results

The summary is the [results sheet](../README.md#results-sheet) on the recipe page. Newest first.

## 2026-12-22: the image of this recipe against vLLM

**Fusion:** Xenithium `4cf7f86` with this recipe's patches, image from `scripts/build.sh`, `serve/qwen4.env.example` unchanged, started with
`serve/serve-qwen4.sh`. It was serving 38 s after the start command (server log).

**vLLM:** main `0b77a0f7`, the [vision recipe](../../../vllm/qwen4-35b-a3b-vision/README.md) with audio input, 8-bit dense layers and an 850k window: our best vLLM setup.
Pool 918,548 tokens at this start; the size differs a little from start to start.
Its KV offload to a drive was on, as in the recipe, and writes every prompt it reads. In the recipe's own test, four large reads at once were a third slower with it, so
part of vLLM's time in the six-chat test may be that. Fusion ran without a drive.

Both: one Arc Pro B70 (PCIe 3.0 x4), Ryzen 5 5600, 64 GB of RAM, the same checkpoint, thinking off unless said. One run each.
Raw files: `results/2026-12-22/fusion/` and `results/2026-12-22/vllm-8bit/`.

### Speed (`speed.json`)

| | Fusion greedy | Fusion sampled | vLLM greedy | vLLM sampled |
|---|---|---|---|---|
| prose behind 28,636 tokens of context | 180.4 t/s | 186.4 | 94.6 | 83.5 |
| code | 422.5 | 399.3 | 184.2 | 180.8 |
| whole-file edit | 568.8 | 569.1 | 229.5 | 222.8 |
| short chats | 244.5 | 231.2 | 109.7 | 108.0 |

At once, all chats together: 291.9 / 365.7 / 448.1 t/s for two, three and four on Fusion, 136.7 / 191.9 / 217.2 on vLLM.

### Long prompts (`long_prompt*.json`)

| fresh prompt | Fusion | vLLM, warm, two runs | vLLM, first after its load |
|---|---|---|---|
| about 123k tokens | 18.8 s (6,545 t/s) | 32.2 and 35.6 s (3,820 and 3,449 t/s) | 53.2 s |
| about 491k tokens | 92.2 s (5,332 t/s) | 154.3 and 164.5 s (3,184 and 2,987 t/s) | 139.3 s (3,528 t/s) |

All five codes came back every time. The first long prompt after a vLLM load is slower, so the sheet uses the warm runs for 123k. Each run has its own text
(`SEED`), so nothing comes from a cache.

### Six chats of 128k on four slots (`many_chats.json`)

767k tokens in all. They fit the pool of either engine; what is short is the slots. Every code came back, in the first answer and in the second message of each chat. All first answers were done after 149 s on Fusion and 259 s
on vLLM. The second message found its chat in the cache every time: first word after 2.6-5.0 s on Fusion, 5.6-22.1 s on vLLM, with all six asking at once.

### More than the pool holds (`many_chats-8x128k.json`, `many_chats-4x252k.json`)

Fusion only, a fresh start of the same image and config: a pool of 850,816 tokens, 7 GiB of RAM for chats that do not fit, no drive.

| | tokens in all | codes, first / second message | all first answers after | second message, first word |
|---|---|---|---|---|
| eight chats of 128k | 1,022,729 | 8 / 8 of 8 | 196 s | 3.3-7.9 s |
| four chats of 252k, all active | 1,007,999 | 4 / 4 of 4 | 188 s | 1.7-3.7 s |

No chat was read twice: by the server's counters it computed 1,025,250 and 1,009,190 prompt tokens in the two tests, second messages included. `many_chats.py 8 5200` and
`many_chats.py 4 10200` repeat them.

### Files that quote tool calls (`quoted_calls.json`)

24 runs of one hard request: write a file about the model's own tool call format. Fusion: 18 whole, 1 without the closing line the request asked for (in an earlier look at the same case the model had left it out), 5 where the model answered in the
chat. No call lost its content and none was invented. vLLM: none whole; its parser ends a call at the first quoted end. An ordinary tool call works on both.

### Graded questions (`graded-6-at-once.jsonl`)

700 questions (GSM8K 200, MATH-500 150, MMLU 200, CommonsenseQA 150), temperature 0.1, thinking on at the server's default, 4,000 tokens at most, six at once. The
script is the [gpt-oss recipe's](../../../vllm/gpt-oss-20b/bench/grade_eval.py). The vLLM run is from 2026-12-21, same setup.

| | Fusion | vLLM |
|---|---|---|
| right | 619 (88.4%) | 623 (89.0%) |
| gsm8k / math500 / mmlu / csqa | 195 / 127 / 170 / 127 | 196 / 128 / 174 / 125 |
| hit the token cap | 7 | 7 |
| request seconds per right answer | 5.6 | 10.8 |
| tokens written per right answer | 550 | 558 |

Only Fusion was right on 14 questions, only vLLM on 18: a gap like that comes up by chance more often than not (p = 0.60). A second Fusion run with four at once gave 616 right
and 3.9 s per right answer (`graded-4-at-once.jsonl`; p = 0.30 against vLLM). The time per right answer depends on how many questions run at once, so compare
only runs with the same number.

### Perplexity (`perplexity.json`)

| | vLLM | Fusion | change, paired |
|---|---|---|---|
| prose | 5.106 | 5.243 | +2.67% (+/- 1.27%) |
| docs | 8.429 | 8.416 | -0.15% (+/- 0.48%) |
| code | 3.158 | 3.150 | -0.24% (+/- 0.52%) |
| all | 5.141 | 5.180 | +0.75% (+/- 0.61%) |

The +/- is two standard errors.

On prose Fusion is slightly worse, by more than the error. We do not know why yet. The two engines differ in the format of the KV cache and of several layers.

### Sanity

Six of six on Fusion. Five of six on vLLM: it filled a JSON schema with a wrong name, once. The test prints its result and saves no file.
