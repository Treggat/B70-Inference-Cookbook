# B70 Inference Cookbook

Recipes for running LLMs on the **Intel Arc Pro B70 (32 GB)**. There is more than one way to cook a steak, and more than one engine that runs your model. Pick
an engine, then a recipe. Every recipe was run on the same box, and every number in it is ours.

## Pick an engine

| engine | choose it when | models | state |
|---|---|---|---|
| [**vLLM**](vllm/README.md) | you want the widest choice of models, or many streams at once | 8 recipes | current |
| [**Fusion Engine**](fusion/README.md) | you run Qwen4-35B-A3B or Muse Glimmer 1.5 on one card with long chats. [Xenithium](https://github.com/Niluthon/xenithium) by Niluthon, plus our patches | 2 recipes | current |
| [**llama.cpp**](llama.cpp/README.md) | you have a GGUF file and want one binary | 1 recipe, 15 models with notes | finished, October 2026 |

## Or start from the model

| model | vLLM | Fusion Engine | llama.cpp |
|---|---|---|---|
| Qwen4-35B-A3B | [recipe](vllm/qwen4-35b-a3b-vision/README.md): 181-184 t/s, code, same prompts as Fusion, with 8-bit layers that need an audio adapter you train yourself | [recipe](fusion/qwen4-35b-a3b/README.md): 399-423 t/s, code, same prompts as vLLM | |
| Muse Glimmer 1.5 30B | TBD | [recipe](fusion/muse-glimmer-1.5-30b/README.md): 180 t/s, code | |
| Qwen4-35B-A3B, 10 streams (archived) | [recipe](vllm/qwen4-35b-a3b/README.md): 110 t/s, short prompts | | |
| Qwen4-35B-A3B Heavy Deckard | [recipe](vllm/qwen4-35b-a3b-heavy-deckard/README.md): 161 t/s, short prompts | | |
| Qwen3.8-27B | [recipe](vllm/qwen38-709l/README.md): 135 t/s, code | | [recipe](llama.cpp/qwen38-27b/README.md): ~75-80 t/s, agent traffic at 30-75k of context |
| Nemotron 3.5 Lightning | [recipe](vllm/nemotron-3.5-lightning/README.md): 201 t/s on vLLM main | | |
| gpt-oss-20b (archived) | [recipe](vllm/gpt-oss-20b/README.md): 117 t/s | | [notes](llama.cpp/gpt-oss-20b.md): 54.3 t/s |
| Inkling 2 Mini (archived) | [recipe](vllm/inkling-2-mini/README.md): 51 t/s, code | | |
| Tiel-Coder 35B-A3B (archived) | [recipe](vllm/tiel-coder-35b-a3b/README.md): 178 t/s, short prompts | | |
| Magistral Small 2509 (notes only) | | | [notes](llama.cpp/magistral-small-2509.md): 31-33 t/s |
| Devstral Small 2 (notes only) | | | [notes](llama.cpp/devstral-small-2.md): ~29-33 t/s |
| Dolphin Mistral 24B Venice Edition (notes only) | | | [notes](llama.cpp/dolphin-mistral-24b-venice.md): 31.5 t/s |
| Qwen3-Coder-30B-A3B (notes only) | | | [notes](llama.cpp/qwen3-coder-30b-a3b.md): 91 t/s at 1k, 17.6 at 101k |
| Qwen3.6-35B-A3B (notes only) | | | [notes](llama.cpp/qwen36-35b-a3b.md): 79-81 t/s |
| GLM-4.7-Flash (notes only) | | | [notes](llama.cpp/glm-47-flash.md): 35 t/s |
| Agents-A1 (notes only) | | | [notes](llama.cpp/agents-a1.md): 80 t/s, 73 at 28k |
| Qwen3.6-27B Fable Fusion 711 (notes only) | | | [notes](llama.cpp/qwen36-27b-fable-fusion-711.md): 30.8 t/s with MTP |
| Muse Glimmer (notes only) | | | [notes](llama.cpp/muse-glimmer.md): 29-33 t/s |
| Seed-OSS-36B (notes only) | | | [notes](llama.cpp/seed-oss-36b.md): garbage on long output |
| GLM-4-32B-0414 (notes only) | | | [notes](llama.cpp/glm-4-32b-0414.md): garbage on SYCL |
| Laguna XS 2.1 (notes only) | | | [notes](llama.cpp/laguna-xs-21.md): garbage on SYCL |
| bge-m3 (notes only) | | | [notes](llama.cpp/bge-m3.md): 5,475 tokens in 0.70 s |

One stream on one card. **The speeds come from different tests, so do not compare them with each other,** except in the first row, where both engines got the same prompts
([the whole comparison](fusion/qwen4-35b-a3b/README.md#results-sheet)). From December 2026 on, new recipes fill in the same
[results sheet](docs/results-sheet.md), which can be compared. An archived recipe still works as written but is no longer kept up to date.

A row marked "notes only" is a model we ran and measured on llama.cpp in 2026 without writing a recipe: stock builds, single runs.
Its page says what we ran and what broke, and [the findings](llama.cpp/EARLIER-MODELS.md) keep what holds across them.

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
