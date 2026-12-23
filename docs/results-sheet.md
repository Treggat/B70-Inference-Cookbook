# The results sheet

One sheet, the same tests for every recipe, so that a model can be compared across engines. It starts with
[Qwen4-35B-A3B on the Fusion Engine](../fusion/qwen4-35b-a3b/README.md). Recipes written before 2026-12-22 keep the tables they have.

A cell with no measurement says "not measured". Nothing is estimated.

## The tests

| test | what it answers | reported as |
|---|---|---|
| **Speed** | how fast one person gets an answer: prose behind about 28.6k of context, code, a whole-file edit | t/s after the first token |
| **Many long chats** | whether six chats of 128k share four slots without being read again | seconds until all are answered; codes found |
| **Chats at once** | how it holds up with two, three and four people | total t/s |
| **Long prompt** | how long a fresh long prompt takes, and whether planted codes are found | seconds; found / planted |
| **Tool calls** | whether calls arrive whole, also when a file quotes a tool call | whole / runs |
| **Graded questions** | whether it is right: the same 700 questions as the [vLLM recipes](../vllm/qwen4-35b-a3b-vision/docs/RESULTS.md) | right of 700 |
| **Time per right answer** | what a correct result costs you in waiting | request seconds / right answers |
| **Tokens per right answer** | how much it writes to get there | tokens written / right answers |
| **Perplexity** | how much the engine or the number format changed the model itself | perplexity for prose, docs and code |

## Time and tokens per right answer

Speed alone misleads: a fast model that rambles, or is wrong, wastes your time. We add up the seconds of all 700 requests, the wrong and blank ones too, and
divide by the number of right answers. The same with tokens. Lower is better. The time depends on how many questions run at once, so compare only runs with the
same number: we use six.
[`answer_cost.py`](../vllm/qwen4-35b-a3b-heavy-deckard/bench/answer_cost.py) computes both from a graded result file.

The questions are asked by [`grade_eval.py`](../vllm/gpt-oss-20b/bench/grade_eval.py) (`--workers 6`), which needs the `datasets` package and a clone of Liquid AI's
[Antidoom](https://github.com/Liquid4All/antidoom); the top of the script and of `measure_loops.py` beside it say how to point them at your server.

## Perplexity

Perplexity says how surprised a model is by a text. It is a sensitive way to see whether a quantization or an engine changed the model: the graded questions
need a large change to move, perplexity moves with a small one.

- **The text:** 16 windows of 1,024 tokens each from prose (*The Hound of the Baskervilles*, Project Gutenberg), technical docs and code (both from this book), 48 in
  all. The windows are stored as tokens, so every engine reads
  exactly the same input.
- **The number:** `exp` of the average surprise per token. Lower means the model found the text more likely.
- **Compare only like with like:** the same model on another engine or in another format, on the same windows. We give the paired difference in percent with its
  error. Two different models cannot be compared this way: they split text into different tokens.
- **It is not a quality score.** Read it beside the graded questions.
