# Qwen4-35B-A3B on the Fusion Engine

[Back to the chapter](../README.md)

Alibaba's Qwen4-35B-A3B on one Intel Arc Pro B70: text, images, video and tool calls, with up to 500,032 tokens in one chat.

In short: about twice as fast as our best vLLM setup or better at writing, about 1.5 times as fast at reading a very long prompt, and as often right. vLLM keeps
a small edge in perplexity on prose, takes chats of up to 850,000 tokens, and restores a chat from a drive after a restart.

## Results sheet

What each test is: [the results sheet](../../docs/results-sheet.md). How to run them: [step 6 of the recipe](docs/RECIPE.md#6-check-it-before-you-trust-it).

| test | Fusion | vLLM, our best setup |
|---|---|---|
| prose behind 28.6k of context, one stream | **180-186 t/s** | 84-95 t/s |
| code, one stream | **399-423 t/s** | 181-184 t/s |
| whole-file edit, one stream | **569 t/s** | 223-230 t/s |
| short chats, one stream | **231-245 t/s** | 108-110 t/s |
| two / three / four chats at once, together | **292 / 366 / 448 t/s** | 137 / 192 / 217 t/s |
| fresh 123k prompt | **first word after 19 s**, 5 of 5 codes | 53 s, 5 of 5; the first long prompt after its load, see below |
| fresh 491k prompt | **92 s**, 5 of 5 codes | 139 s, 5 of 5 |
| six 128k chats on four slots | all answered after **149 s**, 6 of 6 codes | 259 s, 6 of 6 |
| files that quote tool calls, whole, of 24 | **18**, one more without its last line | 0 |
| graded questions, of 700 | 619 (88.4%) | 623 (89.0%): no proven difference |
| request seconds per right answer | **5.6 s** | 10.8 s |
| tokens written per right answer | 550 | 558 |
| perplexity: prose / docs / code | 5.243 / 8.416 / 3.150 | **5.106** / 8.429 / 3.158 |

2026-12-22, one Arc Pro B70, the image this recipe builds, against vLLM main `0b77a0f7` with our
[8-bit dense layers](../../vllm/qwen4-35b-a3b-vision/docs/RESULTS.md#8-bit-dense-layers). Same prompts, same box, same checkpoint. A range is greedy and sampled
runs. Single runs: read a difference under about 10% as noise. vLLM's 53 s is far slower than its own other reads and probably includes a one-time cost; at its
usual rate it would be 31-38 s.

**The vLLM column needs an audio adapter you train yourself:** its 8-bit layers are built on the audio plug-in, and our adapter is not published. They are
14-20% faster than the 16-bit setup anyone can build. [docs/RESULTS.md](docs/RESULTS.md) has the conditions and the raw files.

Speeds are tokens per second after the first token.

## Quick start

In this recipe's folder:

```bash
scripts/fetch.sh            # Xenithium from its author, at the pinned commit
scripts/apply_patches.sh    # our patches, in order
scripts/build.sh            # the Docker image; runs the CPU tests
cp serve/qwen4.env.example serve/qwen4.env
MODEL=/path/to/checkpoint DRAFTER=/path/to/drafter serve/serve-qwen4.sh
```

[docs/RECIPE.md](docs/RECIPE.md) explains each step and the downloads.

## What you need

- one Arc Pro B70 (32 GB); see the [hardware checklist](../../docs/hardware.md)
- Linux with the `xe` kernel driver. We run kernel 6.18; Xenithium asks for 7.0 or newer
- Docker
- 64 GB of RAM is what we use; less is untested
- for the build, about 32 GB of free memory, or fewer jobs (`JOBS=3 LINK_JOBS=2 scripts/build.sh`)

## The config

| setting | value | why |
|---|---|---|
| longest chat | 500,032 tokens | one large chat beside a few small ones |
| shared pool | 850,816 tokens | the most that keeps every expert on the card |
| chats at once | 4 | |
| RAM for chats that do not fit | 7 GiB | about 850k tokens in all; they come back without being read again |
| RAM for pictures | 7 GiB | about 555k tokens of pictures |
| swapping to a drive | off | it writes a lot; [the recipe](docs/RECIPE.md#7-swap-to-a-drive-as-well-optional) turns it on |
| audio | off | needs an adapter you train yourself |

## Layout

| path | what it is |
|---|---|
| `bench/` | the tests of the results sheet, plain Python: `sanity.py` first, then `speed.py`, `long_prompt.py`, `many_chats.py`, `quoted_calls.py`, `perplexity.py`; `client.py` is what they share, `data/` their fixed prompts |
| `docs/` | the recipe, the results and the pitfalls |
| `results/` | raw numbers of every run, without the generated text |
| `patches/` | eight patches for the pinned commit, with Xenithium's `LICENSE` and `NOTICE`; the message at the top of each says what it changes |
| `scripts/` | fetch, apply, build |
| `serve/` | the launcher and its settings |

## Credits

- **[Niluthon](https://github.com/Niluthon/xenithium)** for Xenithium, the engine.
- **[Alibaba Qwen](https://huggingface.co/Qwen/Qwen4-35B-A3B)** for the model.
- **[chwar102145](https://huggingface.co/chwar102145/Qwen4-35B-A3B-W4A16-G128-AutoRound-FP8PLE)** for the AutoRound checkpoint.
- **[RadixArk](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2)** for the DFlash2 drafter.
- **[Vcvzgbzz](https://github.com/Vcvzgbzz/qwen4-35b-3Ab-b70-cookbook)** for the shapes of the speed tests (prose behind a long context, code, a file edit) and
  the effort name `max`. The prompts are our own.
- **[Project Gutenberg](https://www.gutenberg.org/)** for the prose of the perplexity test, *The Hound of the Baskervilles*.
- **[xgrammar](https://github.com/mlc-ai/xgrammar)** for the tool call grammars, and **[vLLM](https://github.com/vllm-project/vllm)**, whose Qwen4 parser
  opens a tool call on its token; patch 7 takes that idea further.

## License

The patches change Xenithium and are Apache-2.0, as it is: [LICENSE](patches/LICENSE), [NOTICE](patches/NOTICE). The scripts and the text are MIT.
