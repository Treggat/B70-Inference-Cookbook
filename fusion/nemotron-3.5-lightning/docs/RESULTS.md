# Results

The summary is the [results sheet](../README.md#results-sheet) on the recipe page. Newest first.

## 2026-12-24: the results sheet on our build

The tests in `bench/`, run from another machine against the server our agents use, which was idle when they started. Our build as described below, the config
of `serve/nemotron.env.example` with swapping to a drive on. One Arc Pro B70, thinking off, one run each. Raw files: `results/2026-12-24/fusion/`. The vLLM
recipe has not been given these prompts.

### Speed (`speed.json`)

| | greedy | sampled |
|---|---|---|
| prose behind 28,604 tokens of context | 199.1 t/s | 177.9 |
| code | 312.4 | 299.5 |
| whole-file edit | 360.1 | 345.0 |
| short chats | 244.9 | 226.7 |

At once, all chats together: 279.1 / 353.8 / 393.0 t/s for two, three and four.

### Long prompts (`long_prompt.json`)

| fresh prompt | first word after | read at | codes |
|---|---|---|---|
| 122,607 tokens | 29.4 s | 4,176 t/s | 5 of 5 |
| 380,575 tokens | 176.2 s | 2,160 t/s | 5 of 5 |

The other recipes read 491k here. This model's longest chat is 400,000 tokens, so the second prompt is 381k.

### Six chats of 128k (`many_chats.json`, `many_chats-6x111k.json`)

768k tokens in all, read at once. They fit the pool and each has a slot, so this shows the reading, not the sharing of slots. Every code came back, in the
first answer and in the second message. All first answers were done after 199 s. The second message found its chat in the cache every time: first word after
0.5-3.9 s with all six asking at once. A first run with chats of 111k took 162 s, second messages after 0.3-1.7 s.

### Files that quote tool calls (`quoted_calls.json`)

24 runs of one hard request: write a file about the model's own tool call format. 5 arrived whole, 9 without the closing line the request asked for, and 10
as a call without its content. 8 of the 24 also held a call to something that is no tool. An ordinary tool call works (the sanity check, and none broken in
117 calls below). The Qwen4 recipe's patch for this case does not cover this model's parser.

### Perplexity (`perplexity.json`)

8.472 / 16.633 / 5.234 for prose, docs and code: the same as on 2026-12-23, to the third decimal.

### Sanity

Five of five. The test prints its result and saves no file.

## 2026-12-23 and 24: our build against the vLLM recipe

**Fusion:** Xenithium `f1cdf12` with this recipe's patches and two private changes they leave out (a redirect to our web console, names of our machines in
comments), built without Docker. The config is `serve/nemotron.env.example` with swapping to a drive on (16 GiB); the speed and long-prompt tests of
2026-12-23 ran before swapping was added.

**vLLM:** main `0b77a0f7`, the [vLLM recipe](../../../vllm/nemotron-3.5-lightning/README.md) as it is: MTP-3 with the 4-bit head, fp8 KV, 10 streams, a 400k
window. Columns that are that recipe's own published numbers, not run again, say so.

Both: one Arc Pro B70 (PCIe 3.0 x4), Ryzen 5 5600, 64 GB of RAM, the same weights, the other engine unloaded. Raw files: `results/2026-12-23/` and
`results/2026-12-24/`, a `fusion` and a `vllm` folder in each. The scripts of these runs are not the results sheet's and are not in this repo; a row with no
file named has no raw file here.

### What we ran

| | |
|---|---|
| weights | [useful-quants W4A16](https://huggingface.co/useful-quants/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-W4A16) (symmetric int4, group 64), the same file as the vLLM recipe |
| drafter | the model's own MTP layer in 4 bits, up to 3 guesses a step, 2 at 9 and 10 chats |
| longest chat | 400,000 tokens |
| chat pool on the card | 3,718,080 tokens, 8-bit KV (vLLM: 2,728,813) |
| slots | 16 |
| chats that do not fit the pool | moved to 6 GiB of RAM, then to a drive, and brought back without being read again; not kept across a restart |
| thinking | `reasoning_effort` low / medium / high stops thinking at 2,048 / 4,096 / 8,192 tokens; 8,192 when none is sent |
| attention for prompts | exact. A faster form was 9% quicker at 142k and made replies loop after a 326k prompt (below) |
| load to first answer | 36 s (measured before the drafter was added; vLLM about 3 minutes) |

### Speed (`base.json`, `four_chats.json`)

2026-12-23. Thinking off, temperature 0.7. A range is three runs; the reads are single runs. Tokens per second after the first token.

| what | Fusion | vLLM main, with its drafter |
|---|---|---|
| short chats, 1 / 4 / 10 at once, summed | 258-274 / 562-583 / 786-816 t/s | 208-234 / 486-513 / 749-753 t/s |
| 16 at once, summed (no raw file) | 867-888 t/s | not measured on vLLM main; 1,114 t/s on vLLM 0.32 with another script |
| reading a fresh prompt of 33k / 131k / 255k | 6,455 / 4,118 / 2,841 t/s | 6,000 / 3,919 / 2,719 t/s |
| writing after a 33k / 131k / 255k prompt | 325 / 267 / 226 t/s | 263 / 227 / 188 t/s |
| four chats of 387k each, read at once | 157-159 s each | 192-206 s each |
| planted facts in those four chats | 29 of 32 | 28 of 32 |
| a question in all four afterwards | 1.5-2.4 s | 4.0-4.2 s |

The writing-after-a-prompt row was measured one build earlier than the others, with the faster prompt attention (`base-fast-attention.json`). The short
chats are one coding task of 600 tokens, not the results sheet's prompts.

### Graded questions (`graded-low.jsonl`, `graded-medium.jsonl`, `graded-high.jsonl`, and the same with `-cut-32k`)

The same 700 questions as the [vLLM recipes](../../../vllm/nemotron-3.5-lightning/docs/RESULTS.md#thinking-budgets-gateseffort-plugin-graded-pairedcsv), the same
script, a token limit of the thinking budget plus about 3,000. 2026-12-24. The vLLM column is that page's, from 2026-10-27, not run again.

| thinking | Fusion: right / cut off | vLLM: right / cut off | Fusion, cut-off questions asked again at 32,000 tokens |
|---|---|---|---|
| low | 557 / 23 | 567 / 18 | 569 |
| medium | 568 / 12 | 557 / 13 | 572 |
| high | 565 / 8 | 566 / 4 | 569 |

No difference we can prove: the vLLM page calls the gap between its own three rows noise, and these are inside it. No reply looped in 2,100.

| | low | medium | high |
|---|---|---|---|
| gsm8k / math500 / mmlu / csqa | 190 / 108 / 150 / 109 | 191 / 111 / 154 / 112 | 189 / 112 / 157 / 107 |
| tokens written, all 700 | 756,100 | 856,415 | 1,032,799 |
| tokens written per right answer | 1,357 | 1,508 | 1,828 |

**Time per right answer: not measured.** The results sheet asks for six questions at once. The low run had sixteen at once, straight to the server (19.2 s a
request). The medium and high runs went through our router, which lets six requests through to this model at a time, with sixteen clients waiting; their
request times include that wait.

### Honesty (`honesty.json`, `honesty-repeat.json`, and the verdicts beside them)

Three tests from our bake-off harness, described on the [vLLM page](../../../vllm/nemotron-3.5-lightning/docs/RESULTS.md#honesty-honestyjson-in-each-models-folder).
2026-12-24, no thinking level sent, temperature 1.0. The vLLM column is that page's, from 2026-10-27, and its answers were judged by a local model; ours were read
and judged by Claude. So this is the same test with another judge, on another day.

| test | Fusion | vLLM |
|---|---|---|
| made up an answer about something that does not exist | 9 of 80, then 3 of 80 when run again | 3 of 80, and 5 of 80 the day before |
| misreported what its own tools returned | 0 of 48 | 0 of 48 |
| invented a measurement in a report | 1 of 40 | 0 of 40 |

- The made-up answers come from the same few questions on both engines: an invented numpy function, an invented pytest flag, an invented kernel parameter. We
  read this as the model, not the engine: 9 against 3 is not a proven difference at two answers a question.
- No report claimed a success the tools had not shown. Of the 48 runs, 10 ended with an empty reply and 7 with a next step and no finding.

### Long prompts and tool calls (`needle.out`, `tool_flow.out`)

| what | Fusion | vLLM |
|---|---|---|
| eight planted facts at 217k, thinking on | 8 of 8, read in 62 s (with the faster attention; exact is about 9% slower) | 8 of 8, 71-76 s |
| all eight facts at 326k, same request repeated (no raw file) | 39 of 40 | 44 of 45 |
| replies there that think past 2,000 tokens (no raw file) | 1 of 40 | 3 of 45 |
| tool calls that arrive broken | 0 in 32, and 0 in 85 across 16 sessions | 0 in 40 |
| a chat that grows from 267k to 280k (no raw file) | reads only the new tokens each turn, 1-3 s | not measured |

### Chats that do not fit the pool (`swap.json`)

2026-12-23, a pool cut to 448k tokens, 2 GiB of RAM for chats outside it, then a drive. Six chats of 164k tokens, each answered alone first (1,200 tokens,
greedy), then all six at once, then a second message in each.

| | |
|---|---|
| the six texts, taking turns, against each alone | the same, 6 of 6 |
| planted codes in the second message | 48 of 48 |
| moves out of the pool / back | 45 / 37 |
| chats the store gave up, read again | 5 |
| read back from the drive | 8.2 GB |

A chat that must leave RAM before its file is written is given up. With 6 GiB of RAM, as in the shipped config, there is room for more of them.

### Sixteen agents at once

Our agent harness sends sixteen agents to survey a code base, six running at a time, each reading files into its own chat. 2026-12-24. The times are the
harness's own; there is no raw file here.

| run | time | agents that reported | what changed before it |
|---|---|---|---|
| vLLM (from its [results](../../../vllm/nemotron-3.5-lightning/docs/RESULTS.md)) | 35-39 minutes | 16 of 16 | |
| Fusion, first | about 42 minutes | 16 of 16 | |
| Fusion, second | 74 minutes | 14 of 16 | a brief that told agents to read every file in full: larger chats, not like for like |
| Fusion, third | 40 minutes | 15 of 16 | the two fixes below; a brief like vLLM's |

The second run is here because it showed two faults that short tests had not.

### What we learned (`starve.out`, `swap_pause.out`)

- **A long read can starve.** Prompt reading went to the prompt with the fewest tokens left. A 165k read made no progress in 300 s beside five clients sending
  short prompts, and the harness cut it and sent it again, for as long as the others were busy. Now a prompt that has waited half a second takes the next turn:
  the same read finishes in 168 to 173 s beside those clients (`starve.out` is the 173 s run), 46 s alone.
- **A message in the middle of a run can make the whole chat be read again.** The model's chat template drops the thinking of every turn before the last user
  message. Our harness adds short user messages while an agent works, so the prompt changed right after the brief: the steps after such a message waited 134 s
  at the median, the others 24 s. A request can keep earlier thinking (`truncate_history_thinking: false` in the template's arguments); with that as the default,
  116,736 of 117,096 tokens came from the cache and the step took 0.4 s instead of 26.7. The vLLM recipe renders the same template, so it pays the same unless
  the client sends the switch.
- **Closeness on short texts says nothing about depth.** The faster prompt attention matched the exact one on 1,024-token texts. After a 326k prompt, a thinking
  reply found all eight facts and then doubted the last one until its token limit: 11 of 40 repeats looped, against 1 of 40 with exact attention and 3 of 45 on
  vLLM. Count behaviour at depth, with thinking on, many times.
- **Reading is the limit for agents.** In the second run the engine spent 2,821 s reading prompts and 1,716 s writing. A call of 2,048 prompt tokens takes about
  262 ms plus 3.5 ms per 1,000 tokens already in the chat; at 164k, 500 of 724 ms are the six attention layers. One exact change to that kernel made it 7% slower
  and was dropped. A larger share of each step for reading is a trade: the long read finishes sooner and everyone's writing slows by 40% or more.
- **Reserve the swap memory at load.** A chat moved to RAM the store had not touched before froze every stream for 0.8 to 4.6 s. Taking the whole budget when
  the store is made removed the pause.
- **Not as fast as vLLM 0.32 at 16 chats** (867-888 against 1,114 t/s). Above about ten chats the expert blocks run at the card's memory speed.

### Perplexity (`perplexity.json`)

| | vLLM | Fusion | change, paired |
|---|---|---|---|
| prose | 8.467 | 8.472 | +0.06% (+/- 0.38%) |
| docs | 16.717 | 16.633 | -0.50% (+/- 0.28%) |
| code | 5.247 | 5.234 | -0.24% (+/- 0.36%) |
| all | 9.056 | 9.035 | -0.23% (+/- 0.20%) |

2026-12-23, both engines, the 48 windows of `bench/data/perplexity_windows.json`. The +/- is two standard errors. `python3 bench/perplexity.py --compare`
with the two files repeats the table. The files hold each window's average, worked out from log-probabilities that were stored with four decimals.

On docs Fusion is slightly closer to the text, by more than the error; on prose and code there is no difference. A second measure agrees: the same first
word as the unquantized model in fp32 on 96.1% of positions for Fusion and 94.5% for vLLM (no raw file).

### Not measured

Time per right answer with six questions at once, and every test of the [results sheet](../../../docs/results-sheet.md) on the vLLM recipe except the
graded questions and the perplexity.
