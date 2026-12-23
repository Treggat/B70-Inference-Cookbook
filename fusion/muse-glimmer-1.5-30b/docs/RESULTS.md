# Results

The summary is the [results sheet](../README.md#results-sheet) on the recipe page. Newest first.

## 2026-12-23: Fusion, before the vLLM side

Xenithium `f1cdf12` with this recipe's patches and our Qwen4 patches, which Glimmer does not use. Settings as in `serve/glimmer.env.example`. One Arc Pro B70 (PCIe 3.0 x4),
Ryzen 5 5600, 64 GB of RAM. Thinking low unless said. One run each. Raw files: `results/2026-12-22/fusion/`. **vLLM: TBD**, same prompts.

### Speed (`speed.json`)

| | greedy | sampled |
|---|---|---|
| prose behind 25,941 tokens of context | 58.9 t/s | 55.1 |
| code | 179.8 | 179.5 |
| whole-file edit | 295.3 | 267.4 |
| short chats | 80.1 | 74.5 |

At once, all chats together: 105.8 / 154.8 / 187.8 t/s for two, three and four.

(The files call the first row "28.6k": that is the same prompt counted by Qwen4's tokenizer.)

### Long prompts (`long_prompt.json`)

| fresh prompt | first word after | read at | codes |
|---|---|---|---|
| 123,434 tokens | 59.4 s | 2,077 t/s | 5 of 5 |
| 490,634 tokens | 471.6 s | 1,040 t/s | 5 of 5 |

Reading gets slower with depth: 13 of the 52 layers look at the whole context.

### Six chats of 128k (`many_chats.json`), and why eight slots

All six at once, 770k tokens in all, then a second message in each.

| | 8 slots | 4 slots (`results/2026-12-22/fusion-4-slots/`) |
|---|---|---|
| all first answers after | 501 s | 492 s |
| codes, first / second message | 6 / 6 of 6 | 6 / 6 of 6 |
| chats read again for the second message | 0 | 4 |
| second message, first word after | 1.6-13.9 s | 1.8-256.8 s |
| shared pool | 1,264,704 tokens | 1,367,680 |
| two / three / four chats at once | 105.8 / 154.8 / 187.8 t/s | 105.3 / 154.3 / 188.9 t/s |

### Formats and tool calls (`quoted_calls.json`)

With thinking on: 48 of 48 requests for a JSON schema, a JSON object, a named, required or free tool, a schema beside tools, and a plain chat, streamed and not. 24 of 24 files
about the model's own tool call format arrived whole. Without patch 2 (`fusion-4-slots/quoted_calls.json`) none did.

### Graded questions (`graded-*.jsonl`)

700 questions (GSM8K 200, MATH-500 150, MMLU 200, CommonsenseQA 150), temperature 0.1, 4,000 tokens at most, six at once, all six running. The script is the
[gpt-oss recipe's](../../../vllm/gpt-oss-20b/bench/grade_eval.py).

Thinking low (`graded-6-at-once-low.jsonl`): 629 right (89.9%): GSM8K 193, MATH-500 129, MMLU 180, CommonsenseQA 127. None hit the token cap. 5.2 request seconds and
276 tokens per right answer.

Default thinking: running.

### Perplexity (`perplexity.json`)

8.051 for prose, 8.406 for docs, 3.038 for code, 5.902 over all 48 windows. The same to the third decimal before and after the patches and with 4 or 8 slots.
