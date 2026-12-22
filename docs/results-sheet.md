# The results sheet

One sheet, the same tests for every recipe, so that a model can be compared across engines. It starts with
[Qwen4-35B-A3B on the Fusion Engine](../fusion/qwen4-35b-a3b/README.md). Recipes written before 2026-12-22 keep the tables they have.

A cell with no measurement says "not measured". Nothing is estimated.

## The tests

| test | what it answers | reported as |
|---|---|---|
| **Speed** | how fast one person gets an answer: prose behind 24k of context, code, a whole-file edit | t/s after the first token |
| **Chats at once** | how it holds up with two, three and four people | total t/s |
| **Long prompt** | how long a fresh long prompt takes, and whether planted codes are found | seconds; found / planted |
| **Tool calls** | whether calls arrive whole, also when a file quotes a tool call | whole / runs |
| **Graded questions** | whether it is right: the same 700 questions as the [vLLM recipes](../vllm/qwen4-35b-a3b-vision/docs/RESULTS.md) | right of 700 |
| **Time per right answer** | what a correct result costs you in waiting | request seconds / right answers |
| **Tokens per right answer** | how much it writes to get there | tokens written / right answers |
| **Perplexity** | how much the engine or the number format changed the model itself | perplexity for prose, docs and code |

## Time and tokens per right answer

Speed alone misleads: a fast model that rambles, or is wrong, wastes your time. We add up the seconds of all 700 requests, the wrong and blank ones too, and
divide by the number of right answers. The same with tokens. Lower is better.
[`answer_cost.py`](../vllm/qwen4-35b-a3b-heavy-deckard/bench/answer_cost.py) computes both from a graded result file.

## Perplexity

Perplexity says how surprised a model is by a text. It is a sensitive way to see whether a quantization or an engine changed the model: the graded questions
need a large change to move, perplexity moves with a small one.

- **The text:** 16 windows of 1,024 tokens each from prose, technical docs and code, 48 in all. The windows are stored as tokens, so every engine reads
  exactly the same input.
- **The number:** `exp` of the average surprise per token. Lower means the model found the text more likely.
- **Compare only like with like:** the same model on another engine or in another format, on the same windows. We give the paired difference in percent with its
  error. Two different models cannot be compared this way: they split text into different tokens.
- **It is not a quality score.** Read it beside the graded questions.
