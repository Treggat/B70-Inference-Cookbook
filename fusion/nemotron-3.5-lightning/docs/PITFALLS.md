# Pitfalls

- **Keep the `XEN_MODEL` line in the settings file.** The server picks its presets by it. Without it, it assumes another model and stops on a missing
  folder, or plans for two cards.
- **To see what a settings file does before loading anything,** add `--explain` (every value and where it comes from) or `--plan idle` (memory, without
  touching the card) to the launcher. In our loads the plan came out 4-5% under what the load took (no raw file).
- **A user message in the middle of an agent's run can make the whole chat be read again.** The model's chat template drops the thinking of every turn before
  the last user message, so the prompt changes from the brief on. `XEN_KEEP_THINKING=1` in the settings file keeps it; a request can do the same with
  `truncate_history_thinking: false` in the template's arguments. At 117k tokens a step took 0.4 s with it and 26.7 s without (no raw file). The vLLM recipe renders the
  same template, so it pays the same unless the client sends the switch.
- **Do not turn the faster prompt attention back on.** It read a 142k prompt 9% faster and was as close on short texts. Behind a 326k prompt, 11 of 40
  thinking replies found every planted code and then doubted the last one until the token limit; with exact attention 1 of 40 did (no raw file).
- **Give an answer room for the thinking.** The budget counts thinking tokens only. With a limit of the budget plus 3,000 tokens, 8 to 23 of 700 graded
  answers were still cut off; asked again with 32,000, about half of those were right.
- **Send timed runs straight to the server.** A router in front that lets fewer requests through than you send adds its queue to every request time.
- **A chat that must leave RAM before its file is written is dropped and read again.** With 2 GiB of RAM it happened to 5 chats in a test of six 164k-token
  chats taking turns ([results](RESULTS.md#chats-that-do-not-fit-the-pool-swapjson)). Give the store room for several.
- **Swapped chats do not outlive the server.** The vLLM recipe's offload to a drive does.
- **`XEN_DEC_ATTN_ROWS=-1` does nothing for this model.** Its kernel refuses this head width; before patch 9 the load ended on it.
- **Without patch 11, a file that quotes tool calls is cut.** The model's tokenizer lists its think and tool call tags as tokens that are not special, and
  the engine then read replies as plain text: 5 of 24 files arrived whole. With the patch 21 do. The model can still break one itself: in one reply it wrote
  the real end-of-call token inside its quote, and the file ended there.
- **Swapping to a drive writes a lot.** Use a drive you can afford to wear out, not the one that holds your data.
