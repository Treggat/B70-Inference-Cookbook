# Qwen4-35B-A3B on the Fusion Engine

[Back to the chapter](../README.md)

Alibaba's Qwen4-35B-A3B on one Intel Arc Pro B70: text, images, video and tool calls, with up to 500,032 tokens in one chat.

> **Preview.** Nothing here has been measured on the build a reader makes. Every cell is filled from that build, or stays "not measured".

## Results sheet

What each test is, and how to run it: [the results sheet](../../docs/results-sheet.md).

| test | Fusion | vLLM, same prompts |
|---|---|---|
| prose behind 24k of context, one stream | not measured | not measured |
| code, one stream | not measured | not measured |
| whole-file edit, one stream | not measured | not measured |
| short chats, one / two / three / four at once | not measured | not measured |
| fresh long prompt: read time, codes found | not measured | not measured |
| six 128k chats on four slots | not measured | not run |
| tool calls that quote tool calls, 24 runs | not measured | not run |
| graded questions, of 700 | not measured | 615 ([run](../../vllm/qwen4-35b-a3b-vision/docs/RESULTS.md)) |
| request seconds per right answer | not measured | not measured |
| tokens written per right answer | not measured | not measured |
| perplexity: prose / docs / code | not measured | not measured |

Speeds are tokens per second after the first token.

## Quick start

The steps are in [docs/RECIPE.md](docs/RECIPE.md): fetch Xenithium at the pinned commit, apply seven patches, build the image, download the model and the
drafter, start the server.

## What you need

- one Arc Pro B70 (32 GB); see the [hardware checklist](../../docs/hardware.md)
- Linux with the `xe` kernel driver. We run kernel 6.18; Xenithium asks for 7.0 or newer
- Docker
- 64 GB of RAM is what we tested; less is untested

## The config

| setting | value | why |
|---|---|---|
| longest chat | 500,032 tokens | one large chat beside a few small ones |
| shared pool | 850,816 tokens | the most that keeps every expert on the card |
| chats at once | 4 | |
| RAM for chats that do not fit | 7 GiB | they come back without being read again |
| RAM for pictures | 7 GiB | about 555k tokens of pictures |
| swapping to a drive | off | it writes a lot; one setting turns it on |
| audio | off | needs an adapter you train yourself |

## Layout

| path | what it is |
|---|---|
| `docs/` | the recipe, the results and the pitfalls |

## Credits

- **[Niluthon](https://github.com/Niluthon/xenithium)** for Xenithium, the engine.
- **[Alibaba Qwen](https://huggingface.co/Qwen/Qwen4-35B-A3B)** for the model.
- **[chwar102145](https://huggingface.co/chwar102145/Qwen4-35B-A3B-W4A16-G128-AutoRound-FP8PLE)** for the AutoRound checkpoint.
- **[RadixArk](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2)** for the DFlash2 drafter.
- **[xgrammar](https://github.com/mlc-ai/xgrammar)** for the tool call grammars, and **[vLLM](https://github.com/vllm-project/vllm)**, whose Qwen4 parser
  opens a tool call on its token; patch 7 takes that idea further.

## License

The patches are Apache-2.0, as Xenithium. The text is MIT.
