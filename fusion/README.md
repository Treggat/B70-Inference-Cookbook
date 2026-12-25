# Fusion Engine

[Back to the engines](../README.md)

Fusion is [Xenithium](https://github.com/Niluthon/xenithium) by Niluthon, plus our patches. You download Xenithium from its author, apply the patches in the
recipe's folder, and build.

## Who made what

**Xenithium** is the engine: a C++ and SYCL server written for the Arc Pro B70, with its own kernels, scheduler, prefix cache, speculative decoding, image input
and OpenAI-compatible API.

**Our patches** come per recipe, because the two recipes start from different commits of Xenithium. For Qwen4-35B-A3B on one card:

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
| 3. Docker image | as patch 8 above |

## Recipes

| recipe | model | format | what's in it | speed on one B70 |
|---|---|---|---|---|
| [**Qwen4-35B-A3B**](qwen4-35b-a3b/README.md) | Alibaba Qwen4-35B-A3B, image input on | AutoRound W4A16 (int4 g128), fp8 n-gram table | chats of up to 500,032 tokens and four slots on a shared pool of 850,816; chats that do not fit together take turns through 7 GiB of RAM; and a [results sheet](qwen4-35b-a3b/README.md#results-sheet) against our best vLLM setup | 399-423 t/s one stream on code, 180-186 behind 28.6k of context, 448 across 4 |
| [**Muse Glimmer 1.5 30B**](muse-glimmer-1.5-30b/README.md) | Meta Muse Glimmer 1.5 30B (dense), image input on | GPTQ W4A16 (int4 g128) | thinking with JSON formats and forced tools; eight remembered chats of up to 524,288 tokens on a shared pool of about 1.26M; a [results sheet](muse-glimmer-1.5-30b/README.md#results-sheet), the vLLM side still to come | 180 t/s one stream on code, 55-59 behind 25.9k of context, 188 across 4 |

## Measured, no recipe

| model | what we have | speed on one B70 |
|---|---|---|
| [**Nemotron 3.5 Lightning**](nemotron-3.5-lightning.md) | notes on our own port of NVIDIA's Nemotron 3.5 Lightning 30B-A3B, which Xenithium does not run: speed, graded questions, honesty tests and sixteen-agent runs beside the [vLLM recipe](../vllm/nemotron-3.5-lightning/README.md), and what the agent runs taught us. The port is not published | 258-274 t/s one stream, 786-816 across 10, on short chats |

## Choose it when

- you run Qwen4-35B-A3B or Muse Glimmer 1.5 on one B70
- your chats are long, or several long ones take turns

For any other model, use [vLLM](../vllm/README.md).

## Credits

**[Niluthon](https://github.com/Niluthon/xenithium)** wrote Xenithium. Please go star it. Our patches were written, tested and measured with **Claude**
(Anthropic), through Claude Code. The recipe page credits the model, drafter and quantization.

## License

Xenithium is Apache-2.0 and so are our patches to it. The text is MIT.
