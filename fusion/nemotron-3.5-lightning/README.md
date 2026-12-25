# Nemotron 3.5 Lightning on the Fusion Engine

[Back to the chapter](../README.md)

NVIDIA's Nemotron 3.5 Lightning 30B-A3B on one Intel Arc Pro B70: text and tool calls, with thinking budgets, sixteen remembered chats and up to 400,000
tokens in one. Xenithium does not run this model; eight of the thirteen patches here add it. Since 2026-12-24 it is the model behind our coding agents, in place of
the [vLLM recipe](../../vllm/nemotron-3.5-lightning/README.md).

In short: it writes faster than our vLLM setup at 1, 4 and 10 chats, is as often right on the 700 graded questions, is as close to the model by perplexity, and
holds about a third more context on the card. It is slower than vLLM 0.32 at 16 chats, and a run of sixteen agents took about as long as on vLLM, not less.

## Results sheet

What each test is: [the results sheet](../../docs/results-sheet.md). How to run them: [step 6 of the recipe](docs/RECIPE.md#6-check-it-before-you-trust-it).

| test | Fusion | vLLM, [our recipe](../../vllm/nemotron-3.5-lightning/README.md) |
|---|---|---|
| prose behind 28.6k of context, one stream | 178-199 t/s | not measured |
| code, one stream | 300-312 t/s | not measured |
| whole-file edit, one stream | 345-360 t/s | not measured |
| short chats, one stream | 227-245 t/s | not measured |
| two / three / four chats at once, together | 279 / 354 / 393 t/s | not measured |
| fresh 123k prompt | first word after 29 s, 5 of 5 codes | not measured |
| fresh 381k prompt | 176 s, 5 of 5 codes | not measured |
| six 128k chats, a slot each (16 slots) | all answered after 199 s, 6 of 6 codes; second message after 0.5-3.9 s, no chat read again from the start | not measured |
| files that quote tool calls, whole, of 24 | 21 (5 before patch 11) | not measured |
| graded questions, of 700, thinking low / medium / high | 557 / 568 / 565 | 567 / 557 / 566 on vLLM 0.32: no proven difference |
| the same, with the cut-off questions asked again at 32,000 tokens | 569 / 572 / 569 | not measured |
| request seconds per right answer, six at once | not measured | not measured |
| tokens written per right answer, low / medium / high | 1,357 / 1,508 / 1,828 | 1,368 / 1,553 / 1,793 on vLLM 0.32 |
| perplexity: prose / docs / code | 8.472 / 16.633 / 5.234 | 8.467 / 16.717 / 5.247 |

The sheet's speed, long-prompt, many-chats and tool-call tests have not been run on the vLLM recipe. What else we have for both engines: the first four rows
are one script on both, the last four come from other runs, as each says.

| test | Fusion | vLLM |
|---|---|---|
| a short coding task, 1 / 4 / 10 chats at once, together | **258-274 / 562-583 / 786-816 t/s** | 208-234 / 486-513 / 749-753 t/s |
| reading a fresh prompt of 33k / 131k / 255k | 6,455 / 4,118 / 2,841 t/s | 6,000 / 3,919 / 2,719 t/s |
| a 387k prompt, four read one after another and all kept on the card | 157-159 s each, with a faster prompt attention that is now off; 29 of 32 planted codes | 192-206 s each, 28 of 32 |
| a question in all four at once afterwards | 1.5-2.4 s | 4.0-4.2 s |
| 16 at once, together | 867-888 t/s (no raw file) | not measured on this vLLM; **1,114 t/s** on vLLM 0.32, 2026-10-27, with another script |
| chat pool on the card | **3,718,080 tokens** (no raw file) | 2,728,813 tokens (its recipe, 2026-12-13) |
| load to first answer | 36 s, before the drafter was added (no raw file) | about 4 to 6 minutes (its recipe) |
| sixteen agents surveying a code base, six at a time | 40 minutes, 15 of 16 reported: the third of [three runs](docs/RESULTS.md#sixteen-agents-at-once), timed by the harness | 35 minutes on vLLM main, 39 on vLLM 0.32, 16 of 16 (its recipe, 2026-12-13) |

**The sheet:** 2026-12-24, one Arc Pro B70, thinking off; a range is greedy and sampled runs, and speeds are tokens per second after the first token. The
vLLM graded questions and their tokens per right answer are that recipe's runs of 2026-10-27 on vLLM 0.32.0 (16 streams, a 131k window), not run again.

**The second table's first four rows:** the night of 2026-12-23 to 24, one Arc Pro B70, the other engine unloaded, vLLM main `0b77a0f7` with its MTP
drafter, thinking off. The short-task range is three runs, and its speed is all tokens over the whole time, the wait for the first token included. The
four-chat ranges are the spread over the four chats of one run. Everything else is a single run: read a difference under about 10% as noise.

**Measured on our own build** of the engine: the same Xenithium commit with these patches, plus two private changes that the patches leave out (a redirect to
our web console, and names of our machines in comments). The tool call row is from the build with patch 11. Every other number is from a build without it;
speed and perplexity were measured again with it and did not move, and the graded questions, the honesty tests and the agent run were not repeated. Patch 12
is for Glimmer's replies and was added after all of them. Xenithium with only these patches compiles without a warning and passes its 51 CPU tests; we have not run it on a card, and have not built the Docker image.

Do not compare the perplexity with another model's: each splits the text into different tokens. [docs/RESULTS.md](docs/RESULTS.md) has the conditions, the
honesty tests and the raw files.

## Which thinking level

`reasoning_effort` is a budget of thinking tokens here: `low` 2,048, `medium` 4,096, `high` 8,192, and 8,192 when a request names none. `none`, as the
request's top-level `reasoning_effort`, turns thinking off. On the graded questions the three levels are equally often right, and low writes the least:

| | low | medium | high |
|---|---|---|---|
| right of 700, limit = budget + 3,000 tokens | 557 | 568 | 565 |
| cut off at the limit | 23 | 12 | 8 |
| tokens written per right answer | **1,357** | 1,508 | 1,828 |

The questions are short. Long coding or agent work may gain from more thinking; we have not tested that.

## Quick start

In this recipe's folder, with `MODEL` and `DRAFTER` set to two folders of your choice:

```bash
scripts/fetch.sh            # Xenithium from its author, at the pinned commit
scripts/apply_patches.sh    # our patches, in order
scripts/build.sh            # the Docker image; runs the CPU tests
hf download useful-quants/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-W4A16 --revision cc977f002c7a396da87dc34c7bb4e5cdba710e24 --local-dir "$MODEL"
# the drafter is built from one file of NVIDIA's own checkpoint: step 4 of the recipe
cp serve/nemotron.env.example serve/nemotron.env
MODEL="$MODEL" DRAFTER="$DRAFTER" serve/serve-nemotron.sh
```

[docs/RECIPE.md](docs/RECIPE.md) explains each step and pins the versions.

## What you need

- one Arc Pro B70 (32 GB); see the [hardware checklist](../../docs/hardware.md)
- Linux with the `xe` kernel driver. We run kernel 6.18; Xenithium asks for 7.0 or newer
- Docker, the `hf` command (`pip install huggingface_hub`), and for the drafter Python 3 with `torch`, `safetensors` and `compressed-tensors`
- about 19 GB of disk for the weights and the drafter, and 6 GB more while the drafter is built
- 64 GB of RAM is what we use; less is untested
- for the build, about 32 GB of free memory (our estimate: we have not built this image), or fewer jobs (`JOBS=3 LINK_JOBS=2 scripts/build.sh`)

## The config

| setting | value | why |
|---|---|---|
| longest chat | 400,000 tokens | what our agents had on vLLM; four chats of 387k were held on the card at once |
| shared pool | what is left of the card, 3,718,080 tokens for us | 8-bit KV |
| slots | 16 | a chat is remembered while it holds a slot |
| drafter | the model's own MTP layer, in 4 bits | up to 3 guesses a step, 2 at 9 and 10 chats, 1 from 11 on |
| thinking | a budget per `reasoning_effort` | left alone, the model thinks for up to about 22,000 tokens (21,845 in [the vLLM recipe's results](../../vllm/nemotron-3.5-lightning/docs/RESULTS.md)) |
| earlier thinking | kept in the prompt | the model's template drops it at a user message, and the chat is then read again ([pitfalls](docs/PITFALLS.md)) |
| prompt attention | exact | a faster form made replies loop behind 326k tokens |
| RAM for chats that do not fit | 6 GiB | they come back without being read again; not kept across a restart |
| swapping to a drive | off | it writes a lot; [the recipe](docs/RECIPE.md#7-swap-to-a-drive-as-well-optional) turns it on |

## Layout

| path | what it is |
|---|---|
| `bench/` | the tests of the results sheet, plain Python: `sanity.py` first, then `speed.py`, `long_prompt.py`, `many_chats.py`, `quoted_calls.py`, `perplexity.py`; `client.py` is what they share, `data/` their fixed prompts |
| `docs/` | the recipe, the results and the pitfalls |
| `results/` | raw numbers of the runs, without the generated text |
| `patches/` | thirteen patches for the pinned commit, with Xenithium's `LICENSE` and `NOTICE`; the message at the top of each says what it changes |
| `scripts/` | fetch, apply, build |
| `serve/` | the launcher and its settings |

## Credits

- **[Niluthon](https://github.com/Niluthon/xenithium)** for Xenithium, the engine the port is built on.
- **[NVIDIA](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16)** for the model and its MTP layer.
- **[useful-quants](https://huggingface.co/useful-quants/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-W4A16)** for the 4-bit weights.
- **[vLLM](https://github.com/vllm-project/vllm)**, whose NemotronH model and grouped expert kernel the port was checked against.
- **[munikor](https://github.com/Niluthon/xenithium/pull/96)** and the others who brought Glimmer to Xenithium: four of the patches (1, 2, 12 and 13) are also the Glimmer recipe's.
- **[Vcvzgbzz](https://github.com/Vcvzgbzz/qwen4-35b-3Ab-b70-cookbook)** for the shapes of the speed tests. The prompts are our own.
- **[Project Gutenberg](https://www.gutenberg.org/)** for the prose of the perplexity test, *The Hound of the Baskervilles*.
- **[xgrammar](https://github.com/mlc-ai/xgrammar)**, which Xenithium uses for some output formats.
- The port and these measurements were made with **Claude** (Anthropic), through Claude Code.

## License

The patches change Xenithium and are Apache-2.0, as it is: [LICENSE](patches/LICENSE), [NOTICE](patches/NOTICE). The scripts and the text are MIT. The model,
the quantized checkpoint and the MTP layer keep NVIDIA's license: read it on the model's page. Patch 4 carries the checkpoint's chat template, its
config and prompts rendered from them as test data (`tests/data/nemotron_*`, `chat_golden_nemotron.json`): those come from NVIDIA's checkpoint and keep its
license too.
