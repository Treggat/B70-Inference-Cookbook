# Nemotron 3.5 Lightning on the Fusion Engine

[Back to the chapter](README.md)

NVIDIA's Nemotron 3.5 Lightning 30B-A3B, ported to the engine by us and run on one Intel Arc Pro B70. Since 2026-12-24 it is the model behind our coding agents,
in place of the [vLLM recipe](../vllm/nemotron-3.5-lightning/README.md).

In short: it writes faster than our vLLM setup at 1, 4 and 10 chats, is as often right on the 700 graded questions, and holds about a third more context on the
card. It is slower than vLLM 0.32 at 16 chats, and a run of sixteen agents took about as long as on vLLM, not less.

**These are notes, not a recipe.** Xenithium does not run this model, and our port (a Mamba-2 block, a ReLU expert block, the model's MTP drafter, about 7,400
lines) is not published. There are no patches or scripts here, and the raw result files are not in this repo. Every number below was measured by us, on our box,
on the dates given; the vLLM column was measured with the same script on the same evening unless the row says otherwise.

## What we ran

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

## Speed

One B70, the other engine unloaded, 2026-12-23 and 24. Single runs; a range is two or three runs. Tokens per second after the first token.

| what | Fusion | vLLM main, with its drafter |
|---|---|---|
| short chats, 1 / 4 / 10 at once, summed | 258-274 / 562-583 / 786-816 t/s | 208-234 / 486-513 / 749-753 t/s |
| 16 at once, summed | 867-888 t/s | not measured on vLLM main; 1,114 t/s on vLLM 0.32 with another script |
| reading a fresh prompt of 33k / 131k / 255k | 6,455 / 4,118 / 2,841 t/s | 6,000 / 3,919 / 2,719 t/s |
| writing after a 33k / 131k / 255k prompt | 325 / 267 / 226 t/s | 263 / 227 / 188 t/s |
| four chats of 387k each, read at once | 157-159 s each | about 190 s each |
| planted facts in those four chats | 29 of 32 | 28 of 32 |

The writing-after-a-prompt row was measured one build earlier than the others, with the faster prompt attention.

## Right answers

The same 700 questions as the [vLLM recipes](../vllm/nemotron-3.5-lightning/docs/RESULTS.md#thinking-budgets-gateseffort-plugin-graded-pairedcsv), the same
script, a token limit of the thinking budget plus about 3,000. 2026-12-24. The vLLM column is that page's, from 2026-10-27, not run again.

| thinking | Fusion: right / cut off | vLLM: right / cut off | Fusion, cut-off questions asked again at 32,000 tokens |
|---|---|---|---|
| low | 557 / 23 | 567 / 18 | 569 |
| medium | 568 / 12 | 557 / 13 | 572 |
| high | 565 / 8 | 566 / 4 | 569 |

No difference we can prove: the vLLM page calls the gap between its own three rows noise, and these are inside it. No reply looped in 2,100.

**Time per right answer: not measured.** The medium and high runs went through our router, which lets six requests through to this model at a time, with
sixteen clients waiting; their request times include that wait.

## Honesty

Three tests from our bake-off harness, described on the [vLLM page](../vllm/nemotron-3.5-lightning/docs/RESULTS.md#honesty-honestyjson-in-each-models-folder).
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

## Long prompts and tool calls

| what | Fusion | vLLM |
|---|---|---|
| eight planted facts at 217k, thinking on | 8 of 8, read in 62 s (with the faster attention; exact is about 9% slower) | 8 of 8, 71-76 s |
| all eight facts at 326k, same request repeated | 39 of 40 | 44 of 45 |
| replies there that think past 2,000 tokens | 1 of 40 | 3 of 45 |
| tool calls that arrive broken | 0 in 32, and 0 in 85 across 16 sessions | 0 in 40 |
| a chat that grows from 267k to 280k | reads only the new tokens each turn, 1-3 s | not measured |

## Sixteen agents at once

Our agent harness sends sixteen agents to survey a code base, six running at a time, each reading files into its own chat. 2026-12-24.

| run | time | agents that reported | what changed before it |
|---|---|---|---|
| vLLM (from its [results](../vllm/nemotron-3.5-lightning/docs/RESULTS.md)) | 35-39 minutes | 16 of 16 | |
| Fusion, first | about 42 minutes | 16 of 16 | |
| Fusion, second | 74 minutes | 14 of 16 | a brief that told agents to read every file in full: larger chats, not like for like |
| Fusion, third | 40 minutes | 15 of 16 | the two fixes below; a brief like vLLM's |

The second run is here because it showed two faults that short tests had not.

## What we learned

- **A long read can starve.** Prompt reading went to the prompt with the fewest tokens left. A 165k read made no progress in 300 s beside five clients sending
  short prompts, and the harness cut it and sent it again, for as long as the others were busy. Now a prompt that has waited half a second takes the next turn:
  the same read finishes in 168 s beside those clients, 46 s alone.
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

## Not measured

The [results sheet](../docs/results-sheet.md)'s own speed prompts, six 128k chats on four slots, files that quote tool calls, time and tokens per right answer,
and perplexity. Closeness to the unquantized model was measured another way (the same first word as an fp32 reference on 96.1% of positions; vLLM 94.5%), which
cannot be compared with another recipe's perplexity.

## Credits

- **[Niluthon](https://github.com/Niluthon/xenithium)** for Xenithium, the engine the port is built on.
- **[NVIDIA](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16)** for the model and its MTP layer.
- **[useful-quants](https://huggingface.co/useful-quants/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-W4A16)** for the 4-bit weights.
- **[vLLM](https://github.com/vllm-project/vllm)**, whose NemotronH model and grouped expert kernel the port was checked against.
- The port and these measurements were made with **Claude** (Anthropic), through Claude Code.
