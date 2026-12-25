# Pitfalls

- **Keep the `XEN_MODEL` line in the settings file.** The server picks its presets by it. Without it, it assumes another model and stops on a missing
  folder, or plans for two cards.
- **To see what a settings file does before loading anything,** add `--explain` (every value and where it comes from) or `--plan idle` (memory, without
  touching the card) to the launcher. The plan is 4-5% under what the load takes, never over.
- **A user message in the middle of an agent's run can make the whole chat be read again.** The model's chat template drops the thinking of every turn before
  the last user message, so the prompt changes from the brief on. `XEN_KEEP_THINKING=1` in the settings file keeps it; a request can do the same with
  `truncate_history_thinking: false` in the template's arguments. At 117k tokens a step took 0.4 s with it and 26.7 s without. The vLLM recipe renders the
  same template, so it pays the same unless the client sends the switch.
- **Do not turn the faster prompt attention back on.** It read a 142k prompt 9% faster and was as close on short texts. Behind a 326k prompt, 11 of 40
  thinking replies found every planted code and then doubted the last one until the token limit; with exact attention 1 of 40 did.
- **Give an answer room for the thinking.** The budget counts thinking tokens only. With a limit of the budget plus 3,000 tokens, 8 to 23 of 700 graded
  answers were still cut off; asked again with 32,000, about half of those were right.
- **Send timed runs straight to the server.** A router in front that lets fewer requests through than you send adds its queue to every request time.
- **A chat that must leave RAM before its file is written is dropped and read again.** With RAM for only one chat (1 GiB) that happened to most of six
  164k-token chats. Give the store room for several.
- **Swapped chats do not outlive the server.** The vLLM recipe's offload to a drive does.
- **`XEN_DEC_ATTN_ROWS=-1` does nothing for this model.** Its kernel refuses this head width; before patch 10 the load ended on it.
- **A file that quotes tool calls is often cut.** Asked to write a guide to its own tool call format, the model got 5 of 24 files through whole; 10 calls
  arrived without their content and 9 without their last line. Ordinary tool calls were whole: none broken in 117. The Qwen4 patch that tells a real call from
  a quoted one is not done for this model.
- **Swapping to a drive writes a lot.** Use a drive you can afford to wear out, not the one that holds your data.
