# Laguna XS 2.1 on llama.cpp

[Back to the llama.cpp chapter](README.md)

**Did not work: garbage on SYCL.** Added and removed the same day.

**These are notes, not a recipe.** We ran this on stock upstream builds, without our patches, and did not rerun it on `b11095`. The numbers come from our notes of the time: single runs, no raw result files. What the earlier models taught us together is in [the findings](EARLIER-MODELS.md).

## What we ran

| | |
|---|---|
| weights | GGUF, quant not recorded |
| build | b10143, stock upstream SYCL |

## Measured

| what | speed | date, build |
|---|---|---|
| decode | not measured | |
| prefill | not measured | |

One stream on one B70, `-ngl 99 -fa on`.

## What we learned

- **The architecture was a week old upstream** and its model card said to use a pull-request branch. That is the likely cause.
- **The GGUF's tokenizer was also wrong.** The model declares two end-of-sequence ids; the converter kept one, and it collided with the begin-of-sequence id. llama.cpp says so at load (`special_eos_id is not in special_eog_ids`). The model then runs with one stop token instead of two. `--override-kv` cannot fix it; it needs a new conversion.
- We found that only by reading the load log, after the model had already reached an agent. See [the checks](EARLIER-MODELS.md#check-the-text-not-the-speed).
- Our notes say b10200 cleared the garbage output. We did not measure it.

## Credits

- **[Poolside](https://huggingface.co/poolside)**: Laguna XS 2.1.
- **[llama.cpp](https://github.com/ggml-org/llama.cpp)** (ggml-org and its contributors).
