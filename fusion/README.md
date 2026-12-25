# Fusion Engine

[Back to the engines](../README.md)

Fusion is [Xenithium](https://github.com/Niluthon/xenithium) by Niluthon, plus our patches. You download Xenithium from its author, apply the patches in the
recipe's folder, and build.

## Who made what

**Xenithium** is the engine: a C++ and SYCL server written for the Arc Pro B70, with its own kernels, scheduler, prefix cache, speculative decoding, image input
and OpenAI-compatible API.

**Our patches** come per recipe: the Qwen4 recipe starts from an earlier commit of Xenithium than the other two. For Qwen4-35B-A3B on one card:

| patch | what it adds |
|---|---|
| 1. n-gram table scale | loads the FP8 n-gram table as the public checkpoint stores it |
| 2. 4-bit drafter | the draft model's matrices in 4 bits, for less memory traffic per draft |
| 3. audio input | speech and sound through a Qwen3-Omni encoder and a trained adapter; off by default, and our adapter is not published |
| 4. long chats | a chat that does not fit on the card is moved whole to RAM, or to a drive, and comes back without being read again |
| 5. many pictures | pictures already read wait in RAM, so one chat can hold more of them than the card has room for |
| 6. effort name | accepts `max` as a reasoning effort |
| 7. tool calls | a real tool call is told from a quoted one by its token, so a file about tool calls is not cut short |
| 8. Docker image | builds the image with xgrammar, and makes the number of build jobs a setting |

For Muse Glimmer 1.5, which Xenithium itself supports (the work of [munikor](https://github.com/Niluthon/xenithium/pull/96) and others):

| patch | what it adds |
|---|---|
| 1. memory plan | plans one card's context pool at its real size: it had counted all 52 layers for every token instead of 13 |
| 2. formats and quoted tool calls | a JSON format or a forced tool works with thinking on; a file that quotes tool calls is not cut short |
| 3. cut tool messages | a reply that stops at its token limit inside a tool call is no longer returned as a finished call when its file had quoted one: the file would have ended inside the quote |
| 4. Docker image | as patch 8 above |

For Nemotron 3.5 Lightning, which Xenithium does not run. The recipe's first three patches are the two Glimmer patches above and the seven Qwen4 patches
carried to its commit as one; then:

| patch | what it adds |
|---|---|
| 4. the parts | the model's config, 4-bit weights in groups of 64, a Mamba-2 block, a ReLU expert block, its tokenizer and chat format |
| 5. the whole model | Nemotron on Xenithium's runtime, without a drafter |
| 6. speed | top-p sampling in bulk (every model gains), prompt reading on all of the card, expert rows read as blocks |
| 7. drafter | drafts with the model's own MTP layer, up to 3 guesses a step |
| 8. thinking budgets | `reasoning_effort` is a budget of thinking tokens; the answer starts when it is spent |
| 9. long chats | patch 4 of Qwen4 for this model: whole chats move to RAM, then to a drive |
| 10. what sixteen agents found | exact prompt attention, a long read no longer starves, swap memory reserved at load, earlier thinking kept in the prompt |
| 11. tool calls | a real tool call is told from a quoted one by its token, as patch 7 above does for Qwen4. This model's tokenizer does not mark those tokens as special, so the engine had read its replies as plain text |
| 12. cut tool messages | Glimmer's patch 3 above |
| 13. Docker image | as patch 8 above |

## Recipes

| recipe | model | format | what's in it | speed on one B70 |
|---|---|---|---|---|
| [**Qwen4-35B-A3B**](qwen4-35b-a3b/README.md) | Alibaba Qwen4-35B-A3B, image input on | AutoRound W4A16 (int4 g128), fp8 n-gram table | chats of up to 500,032 tokens and four slots on a shared pool of 850,816; chats that do not fit together take turns through 7 GiB of RAM; and a [results sheet](qwen4-35b-a3b/README.md#results-sheet) against our best vLLM setup | 399-423 t/s one stream on code, 180-186 behind 28.6k of context, 448 across 4 |
| [**Muse Glimmer 1.5 30B**](muse-glimmer-1.5-30b/README.md) | Meta Muse Glimmer 1.5 30B (dense), image input on | GPTQ W4A16 (int4 g128) | thinking with JSON formats and forced tools; eight remembered chats of up to 524,288 tokens on a shared pool of about 1.26M; a [results sheet](muse-glimmer-1.5-30b/README.md#results-sheet), the vLLM side still to come | 180 t/s one stream on code, 55-59 behind 25.9k of context, 188 across 4 |
| [**Nemotron 3.5 Lightning**](nemotron-3.5-lightning/README.md) | NVIDIA Nemotron 3.5 Lightning 30B-A3B, text only | useful-quants W4A16 (int4 g64) | our own port of a model Xenithium does not run; thinking budgets; sixteen remembered chats of up to 400,000 tokens on a shared pool of about 3.7M; a [results sheet](nemotron-3.5-lightning/README.md#results-sheet), with graded questions, perplexity and sixteen-agent runs beside the [vLLM recipe](../vllm/nemotron-3.5-lightning/README.md), and [honesty tests](nemotron-3.5-lightning/docs/RESULTS.md) | 300-312 t/s one stream on code, 178-199 behind 28.6k of context, 393 across 4 |

## Choose it when

- you run Qwen4-35B-A3B, Muse Glimmer 1.5 or Nemotron 3.5 Lightning on one B70
- your chats are long, or several long ones take turns

For any other model, use [vLLM](../vllm/README.md).

## Credits

**[Niluthon](https://github.com/Niluthon/xenithium)** wrote Xenithium. Please go star it. Our patches were written, tested and measured with **Claude**
(Anthropic), through Claude Code. The recipe page credits the model, drafter and quantization.

## License

Xenithium is Apache-2.0 and so are our patches to it. The text is MIT.
