# Muse Glimmer 1.5 30B on the Fusion Engine

[Back to the chapter](../README.md)

Meta's Muse Glimmer 1.5 30B on one Intel Arc Pro B70: text, pictures, video and tool calls, with thinking, and up to 524,288 tokens in one chat.

In short: with thinking on low it got 629 of our 700 questions right (89.9%). It writes code at about 180 t/s and prose behind a long context at 55-59 t/s. It is a dense model, so a long prompt takes
a while to read the first time; after that the chat is remembered.

## Results sheet

What each test is: [the results sheet](../../docs/results-sheet.md). How to run them: [step 6 of the recipe](docs/RECIPE.md#6-check-it-before-you-trust-it).

| test | Fusion | vLLM |
|---|---|---|
| prose behind 25.9k of context, one stream | 55-59 t/s | TBD |
| code, one stream | 180 t/s | TBD |
| whole-file edit, one stream | 267-295 t/s | TBD |
| short chats, one stream | 75-80 t/s | TBD |
| two / three / four chats at once, together | 106 / 155 / 188 t/s | TBD |
| fresh 123k prompt | first word after 59 s, 5 of 5 codes | TBD |
| fresh 491k prompt | 472 s, 5 of 5 codes | TBD |
| six 128k chats | all answered after 501 s, 6 of 6 codes; second message after 1.6-14 s, nothing read twice | TBD |
| files that quote tool calls, whole, of 24 | 24 | TBD |
| JSON and forced tools with thinking on, right, of 48 | 48 | TBD |
| graded questions, of 700, low thinking | 629 (89.9%) | TBD |
| graded questions, of 700, default thinking | 593 (84.7%), 46 cut off at 4,000 tokens | TBD |
| the same, with the cut-off questions asked again at 32,000 tokens | 626 (89.4%): no proven difference from low | TBD |
| request seconds per right answer, low / default thinking | 5.2 s / 30.0 s | TBD |
| tokens written per right answer, low / default thinking | 276 / 1,604 | TBD |
| perplexity: prose / docs / code | 8.051 / 8.406 / 3.038 | TBD |

2026-12-22 and 23, one Arc Pro B70, thinking low unless said. A range is greedy and sampled runs. Single runs: read a difference under about 10% as noise.
Speeds are tokens per second after the first token, thinking included.

**TBD:** the vLLM side gets the same prompts on the same box and is not run yet. It will use other 4-bit weights (Meta's own INT4 file), which this engine
cannot load, so perplexity and right answers will compare engine and weights together.

**Measured on our own build** of the engine: the same Xenithium commit with these patches, and with our Qwen4 patches, which Glimmer does not use.
Xenithium with only these four patches compiles without a warning and passes its 47 CPU tests; we have not run it on a card, and have not built the Docker image.
Patch 3 was added on 2026-12-24, after these measurements: it changes only how a reply cut at its token limit is read.

Do not compare the perplexity with another model's: each splits the text into different tokens. [docs/RESULTS.md](docs/RESULTS.md) has the conditions and raw files.

## Which thinking level

The model thinks at `xhigh` unless a request says otherwise. For questions like the graded ones, **use low**: it is as often right, and it writes about a sixth of the tokens.

| | low | default (`xhigh`) |
|---|---|---|
| right of 700, at most 4,000 tokens | **629** | 593, with 46 cut off |
| the 46 asked again with 32,000 tokens | none were cut off | 33 more right: 626 |
| tokens written per right answer | **276** | 1,604 |

The second try can only add right answers, so 626 flatters the default a little. The questions are short. Long coding or agent work may still gain from more thinking;
we have not tested that. If you use the default level, allow 10,000 tokens or more for an answer.

## Quick start

In this recipe's folder, with `RAW`, `MODEL` and `DRAFTER` set to three folders of your choice:

```bash
scripts/fetch.sh            # Xenithium from its author, at the pinned commit
scripts/apply_patches.sh    # our patches, in order
scripts/build.sh            # the Docker image; runs the CPU tests
hf download diyarcelik/Muse-Glimmer-1.5-30B-GPTQ-Int4 --local-dir "$RAW"
hf download meta-models/Muse-Glimmer-1.5-30B-assistant --local-dir "$DRAFTER"
python3 scripts/relay_weights.py "$RAW" "$MODEL"     # the same numbers in the order the engine reads
cp serve/glimmer.env.example serve/glimmer.env
MODEL="$MODEL" DRAFTER="$DRAFTER" serve/serve-glimmer.sh
```

[docs/RECIPE.md](docs/RECIPE.md) explains each step and pins the versions.

## What you need

- one Arc Pro B70 (32 GB); see the [hardware checklist](../../docs/hardware.md)
- Linux with the `xe` kernel driver. We run kernel 6.18; Xenithium asks for 7.0 or newer
- Docker, and Python 3 with numpy for the weights
- about 50 GB of disk while the weights are rearranged, 28 GB after
- 64 GB of RAM is what we use; less is untested
- for the build, about 32 GB of free memory, or fewer jobs (`JOBS=3 LINK_JOBS=2 scripts/build.sh`)

## The config

| setting | value | why |
|---|---|---|
| longest chat | 524,288 tokens | the longest we tested, up to 491k |
| shared pool | what is left of the card, 1,264,704 tokens for us | |
| slots | 8 | a chat is remembered while it holds a slot. With 4, four of six long chats were read again; the speed is the same |
| drafter | Meta's own, in 4 bits | |
| guesses per step | 15, 15, 5, 3 for one to four chats | about 3% more than 15, 15, 9, 7 at four chats |
| pictures | on, 4.45 GiB of the card | `XEN_VISION=0` gives the room to the pool |

## Layout

| path | what it is |
|---|---|
| `bench/` | the tests of the results sheet, plain Python: `sanity.py` first, then `formats.py`, `speed.py`, `long_prompt.py`, `many_chats.py`, `quoted_calls.py`, `perplexity.py`; `again.py` repeats graded questions that hit the token cap; `client.py` is what they share, `data/` their fixed prompts |
| `docs/` | the recipe, the results and the pitfalls |
| `results/` | raw numbers of every run, without the generated text |
| `patches/` | four patches for the pinned commit, with Xenithium's `LICENSE` and `NOTICE`; the message at the top of each says what it changes |
| `scripts/` | fetch, apply, build, and `relay_weights.py` for the weights |
| `serve/` | the launcher and its settings |

## Credits

- **[Niluthon](https://github.com/Niluthon/xenithium)** for Xenithium, the engine.
- **[munikor](https://github.com/Niluthon/xenithium/pull/96)** for bringing Glimmer to Xenithium, and **[TanWeiXuan](https://github.com/TanWeiXuan)** for its
  picture and message fixes.
- **[Meta](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B)** for the model and the [drafter](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-assistant).
- **[diyarcelik](https://huggingface.co/diyarcelik/Muse-Glimmer-1.5-30B-GPTQ-Int4)** for the 4-bit weights.
- **[Vcvzgbzz](https://github.com/Vcvzgbzz/qwen4-35b-3Ab-b70-cookbook)** for the shapes of the speed tests. The prompts are our own.
- **[Project Gutenberg](https://www.gutenberg.org/)** for the prose of the perplexity test, *The Hound of the Baskervilles*.
- **[xgrammar](https://github.com/mlc-ai/xgrammar)**, which Xenithium uses for some output formats.

## License

The patches change Xenithium and are Apache-2.0, as it is: [LICENSE](patches/LICENSE), [NOTICE](patches/NOTICE). The scripts and the text are MIT. The model has its own
license and usage policy: read them on its page.
