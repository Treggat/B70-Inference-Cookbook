# Pitfalls

- **Without patch 2, JSON replies come back empty.** With thinking on, a request for a JSON format or a forced tool put its answer into the thinking. The patch starts the
  format where the answer starts.
- **Without patch 2, a file about tool calls is cut short.** The reply was cut at the first end tag the file quotes: 0 of 24 such files arrived whole, 24 of 24 with it.
- **Without patch 3, a reply cut at its token limit can write a short file.** If the file had already quoted a whole tool call, the cut reply came back as a
  finished call whose file ended inside the quote. With the patch a cut tool message gives no call, and `finish_reason` says `length`: raise `max_tokens`.
- **Give it more slots than you think you need.** On this model a chat is remembered only while it holds a slot. One chat more than slots, and somebody's next message reads
  the whole chat again: 67 to 257 seconds for 128k tokens.
- **Leave room for the thinking.** At the default level it can spend 4,000 tokens and more before it answers. With a low `max_tokens` the reply is empty.
- **Do not judge code speed on the first run after a load.** We saw 162 t/s first and 180 later, on the same prompt.
- **`XEN_LM_HEAD=int4-rescore` does not load** for this model.
- **To see what a settings file does before loading anything,** add `--explain` or `--plan idle` to the launcher.
