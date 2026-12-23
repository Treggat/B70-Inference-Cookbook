# Recipe

Every command runs in this recipe's folder, `fusion/muse-glimmer-1.5-30b/`.

## 1. Fetch Xenithium

```bash
scripts/fetch.sh
```

Clones [Xenithium](https://github.com/Niluthon/xenithium) from its author into `./xenithium`, at commit `f1cdf124075cbb6155af716e026d50ff846cdd8b`, and
[xgrammar](https://github.com/mlc-ai/xgrammar) v0.2.9 into it. The commit is on the `dev/rc` branch, from 2026-12-22: the first day Glimmer was in it. It is newer than
the one the Qwen4 recipe uses, so keep the two folders apart.

## 2. Apply the patches

```bash
scripts/apply_patches.sh
```

It stops at the first problem and leaves Xenithium as it was. What each patch does is on the [chapter page](../../README.md#who-made-what).

## 3. Build the image

```bash
scripts/build.sh
```

Builds `fusion-glimmer:latest` with Xenithium's own Dockerfile, which brings the compiler, oneAPI and the GPU driver's user-space part. Your machine supplies the
kernel driver and Docker. The build runs the CPU tests and fails if one fails. With little memory, use fewer jobs: `JOBS=3 LINK_JOBS=2 scripts/build.sh`.

## 4. Download the model and the drafter, and rearrange the weights

| what | where | version we tested | size |
|---|---|---|---|
| weights | [diyarcelik/Muse-Glimmer-1.5-30B-GPTQ-Int4](https://huggingface.co/diyarcelik/Muse-Glimmer-1.5-30B-GPTQ-Int4) | `839757e5` | 22.2 GB |
| drafter | [meta-models/Muse-Glimmer-1.5-30B-assistant](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-assistant) | `f8417c12` | 5.5 GB |

```bash
hf download diyarcelik/Muse-Glimmer-1.5-30B-GPTQ-Int4 --revision 839757e57e5904cc076294346d61993b6ad1d006 --local-dir "$RAW"
hf download meta-models/Muse-Glimmer-1.5-30B-assistant --revision f8417c127ef82fd30337acd210ea2a89c9f9f65c --local-dir "$DRAFTER"
python3 scripts/relay_weights.py "$RAW" "$MODEL"
```

Xenithium reads Glimmer in another file layout (GPTQ) than the one these weights are stored in (compressed-tensors). `relay_weights.py` puts the same numbers in the
other order, then reads its file back and compares every tensor with the download. It must end with `VERIFIED OK`. After that you can delete `$RAW`.

[muni501's weights](https://huggingface.co/muni501/Muse-Glimmer-1.5-30B-GPTQ-Int4-G128) load without this step. They are made from an uncensored variant of the model, and
we have not run them.

## 5. Start the server

```bash
cp serve/glimmer.env.example serve/glimmer.env
MODEL="$MODEL" DRAFTER="$DRAFTER" serve/serve-glimmer.sh
```

It listens on port 8000 with an OpenAI-compatible API, for this machine only. `BIND=0.0.0.0` opens it to your network. It has no key then: anyone who can reach the port
can use it. On a two-card box, `CARD=1` picks the second card. Loading takes about 40 seconds.

The thinking level is `reasoning_effort`: `low`, `medium`, `high` or `xhigh`. Without it the model uses `xhigh`.

## 6. Check it before you trust it

```bash
python3 bench/sanity.py            # six checks; stop here if one fails
python3 bench/formats.py           # 48 requests for JSON and tools, with thinking on
python3 bench/speed.py             # about 6 minutes
python3 bench/perplexity.py        # about a minute: 8.051 / 8.406 / 3.038 is our build
```

Set `URL` if the server is not on `http://localhost:8000`. `long_prompt.py`, `many_chats.py` and `quoted_calls.py` are the rest of the
[results sheet](../../../docs/results-sheet.md); the first two take about 9 minutes each. `OUT=some/folder` saves the raw numbers, `EFFORT` sets the thinking level.
