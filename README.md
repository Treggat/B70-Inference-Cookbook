# B70 Inference Cookbook

Recipes for running LLMs on the **Intel Arc Pro B70 (32 GB)**. There is more than one way to cook a steak, and more than one engine that runs your model. Pick
an engine, then a recipe. Every recipe was run on the same box, and every number in it is ours.

## Pick an engine

| engine | choose it when | models | state |
|---|---|---|---|
| [**vLLM**](vllm/README.md) | you want the widest choice of models, or many streams at once | 8 recipes | current |
| [**Fusion Engine**](fusion/README.md) | you run Qwen4-35B-A3B or Muse Glimmer 1.5 on one card with long chats. [Xenithium](https://github.com/Niluthon/xenithium) by Niluthon, plus our patches | 2 recipes | current |
| [**llama.cpp**](llama.cpp/README.md) | you have a GGUF file and want one binary | 1 recipe | finished, October 2026 |

## Or start from the model

| model | vLLM | Fusion Engine | llama.cpp |
|---|---|---|---|
| Qwen4-35B-A3B | [recipe](vllm/qwen4-35b-a3b-vision/README.md): 181-184 t/s, code, same prompts as Fusion, with 8-bit layers that need an audio adapter you train yourself | [recipe](fusion/qwen4-35b-a3b/README.md): 399-423 t/s, code, same prompts as vLLM | |
| Muse Glimmer 1.5 30B | TBD | [recipe](fusion/muse-glimmer-1.5-30b/README.md): 180 t/s, code | |
| Qwen4-35B-A3B, 10 streams (archived) | [recipe](vllm/qwen4-35b-a3b/README.md): 110 t/s, short prompts | | |
| Qwen4-35B-A3B Heavy Deckard | [recipe](vllm/qwen4-35b-a3b-heavy-deckard/README.md): 161 t/s, short prompts | | |
| Qwen3.8-27B | [recipe](vllm/qwen38-709l/README.md): 135 t/s, code | | [recipe](llama.cpp/qwen38-27b/README.md): ~75-80 t/s, agent traffic at 30-75k of context |
| Nemotron 3.5 Lightning | [recipe](vllm/nemotron-3.5-lightning/README.md): 201 t/s on vLLM main | | |
| gpt-oss-20b (archived) | [recipe](vllm/gpt-oss-20b/README.md): 117 t/s | | |
| Inkling 2 Mini (archived) | [recipe](vllm/inkling-2-mini/README.md): 51 t/s, code | | |
| Tiel-Coder 35B-A3B (archived) | [recipe](vllm/tiel-coder-35b-a3b/README.md): 178 t/s, short prompts | | |

One stream on one card. **The speeds come from different tests, so do not compare them with each other,** except in the first row, where both engines got the same prompts
([the whole comparison](fusion/qwen4-35b-a3b/README.md#results-sheet)). From December 2026 on, new recipes fill in the same
[results sheet](docs/results-sheet.md), which can be compared. An archived recipe still works as written but is no longer kept up to date.

The table lists recipes only. Models we ran on llama.cpp without writing a recipe, with their speeds, are in
[earlier models on llama.cpp](llama.cpp/EARLIER-MODELS.md).

## Before you cook

- [Hardware checklist](docs/hardware.md): the three things to check on any B70 box.
- [Measuring honestly](docs/measuring.md): how not to fool yourself.
- [The results sheet](docs/results-sheet.md): speed, right answers, time per right answer, perplexity.

## Credits

Each recipe credits the people and projects it builds on. Please go star them, [Xenithium](https://github.com/Niluthon/xenithium),
[vLLM](https://github.com/vllm-project/vllm) and [llama.cpp](https://github.com/ggml-org/llama.cpp) first. The recipes were ported, tested, measured and written with
**Claude** (Anthropic), through Claude Code.

## License

Our code and docs: MIT ([LICENSE](LICENSE)). Our patches to Xenithium: Apache-2.0. Upstream patches, kernels, models and training code keep their own licenses, and
each recipe says which.

## History

This book joins two older ones, with their full history: the B70 vLLM Cookbook and the B70 llama.cpp Cookbook. A pull request number in a commit from before
2026-12-23 belongs to the old vLLM book, even if GitHub links it to one here.
