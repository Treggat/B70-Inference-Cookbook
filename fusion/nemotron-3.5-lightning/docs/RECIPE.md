# Recipe

Every command runs in this recipe's folder, `fusion/nemotron-3.5-lightning/`.

## 1. Fetch Xenithium

```bash
scripts/fetch.sh
```

Clones [Xenithium](https://github.com/Niluthon/xenithium) from its author into `./xenithium`, at commit `f1cdf124075cbb6155af716e026d50ff846cdd8b`, and
[xgrammar](https://github.com/mlc-ai/xgrammar) v0.2.9 into it. The commit is on the `dev/rc` branch, from 2026-12-22, and is the one the
[Glimmer recipe](../../muse-glimmer-1.5-30b/README.md) uses. The patches differ, so keep the two folders apart.

## 2. Apply the patches

```bash
scripts/apply_patches.sh
```

It stops at the first problem and leaves Xenithium as it was. Thirteen patches:

| patch | what it adds |
|---|---|
| 1, 2 | the Glimmer recipe's memory plan and format fixes, unchanged (patches 12 and 13 are its other two) |
| 3 | the [Qwen4 recipe](../../qwen4-35b-a3b/README.md)'s seven patches, carried to this commit as one. Nemotron uses its store for chats that do not fit the card |
| 4 | the model in parts: its config, 4-bit weights in groups of 64, the Mamba-2 block, the ReLU expert block, tokenizer and chat format |
| 5 | the whole model on Xenithium's runtime, without a drafter |
| 6 | faster sampling, prompt reading on all of the card, expert rows read as blocks |
| 7 | the MTP drafter |
| 8 | thinking budgets |
| 9 | whole chats move to RAM, then to a drive, and come back without being read again |
| 10 | what sixteen agents found: exact prompt attention, no starving of long reads, swap memory reserved at load, earlier thinking kept |
| 11 | tool calls are read by their tokens, so a file that quotes tool calls arrives whole |
| 12 | Glimmer's parser: a tool message cut at the token limit is not completed from quoted closing tags. It does not touch Nemotron's replies |
| 13 | the Docker image builds with xgrammar, and the number of build jobs is a setting |

The message at the top of each patch file says what it changes and what was measured. Numbers in those messages are from the build of that step and have
no raw file here unless [the results](RESULTS.md) name one. Patches 1 to 3 are there because our build has them: the numbers on
these pages come from that build, and one image then serves all three models.

## 3. Build the image

```bash
scripts/build.sh
```

Builds `fusion-nemotron:latest` with Xenithium's own Dockerfile, which brings the compiler, oneAPI and the GPU driver's user-space part. Your machine supplies
the kernel driver and Docker. The build runs the CPU tests and fails if one fails. With little memory, use fewer jobs: `JOBS=3 LINK_JOBS=2 scripts/build.sh`.

We have not built this image ourselves: we build the same sources without Docker, with oneAPI 2026.2.

## 4. Download the model and build the drafter

| what | where | size |
|---|---|---|
| weights | [useful-quants/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-W4A16](https://huggingface.co/useful-quants/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-W4A16), revision `cc977f00` | 17.8 GB |
| the MTP layer | one file of [nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16), revision `a9904d24` | 2.7 GB |

Set `MODEL` and `DRAFTER` to two folders of your choice first; the commands below and step 5 use them:

```bash
export MODEL=/path/to/nemotron-w4a16 DRAFTER=/path/to/nemotron-mtp-w4a16
hf download useful-quants/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-W4A16 --revision cc977f002c7a396da87dc34c7bb4e5cdba710e24 --local-dir "$MODEL"
(cd "$MODEL" && sha256sum -c SHA256SUMS)
```

All 25 files must say OK.

The 4-bit weights come without NVIDIA's MTP layer, which is what the drafter runs. The [vLLM recipe](../../../vllm/nemotron-3.5-lightning/docs/RECIPE.md#the-mtp-draft-head)
takes it from NVIDIA's own checkpoint and makes it 4-bit, with two scripts. This recipe uses the same scripts and the same folder. With `SRC` and `BF16` set to
two more folders, and a Python that has `torch`, `safetensors` and `compressed-tensors` (we used 2.15.0, 0.8.0 and 0.20.1; `quant_mtp_rtn.py` imports a helper
from inside `compressed-tensors`, so another version may not have it):

```bash
hf download nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16 --revision a9904d24bcc1d289a1950fa9d2b978c47cf903b9 \
  config.json model.safetensors.index.json model-00014-of-00014.safetensors --local-dir "$SRC"
(cd "$SRC" && echo "64577b275ca4e7e5266eae0903674f7f46ec2a8cbf4f4f1a3207f80d503cd1d0  model-00014-of-00014.safetensors" | sha256sum -c)
python3 ../../vllm/nemotron-3.5-lightning/scripts/extract_mtp_head.py "$SRC" "$MODEL" "$BF16"
python3 ../../vllm/nemotron-3.5-lightning/scripts/quant_mtp_rtn.py "$BF16" "$DRAFTER"
```

`$DRAFTER` is 0.68 GiB. After that you can delete `$SRC` and `$BF16`.

## 5. Start the server

```bash
cp serve/nemotron.env.example serve/nemotron.env
MODEL="$MODEL" DRAFTER="$DRAFTER" serve/serve-nemotron.sh
```

It listens on port 8000 with an OpenAI-compatible API, for this machine only. `BIND=0.0.0.0` opens it to your network. It has no key then: anyone who can reach
the port can use it. On a two-card box, `CARD=1` picks the second card. The other options are at the top of [the launcher](../serve/serve-nemotron.sh).

The thinking level is `reasoning_effort`: `none`, `minimal`, `low`, `medium` or `high`, a budget of 0, 512, 2,048, 4,096 or 8,192 thinking tokens. Without it
the budget is 8,192. A request's `thinking_token_budget` wins over the level. Send `reasoning_effort` as a field of the request itself: `none`
inside `chat_template_kwargs` does not turn thinking off.

## 6. Check it before you trust it

```bash
python3 bench/sanity.py            # five checks; stop here if one fails
python3 bench/speed.py             # about 3 minutes
python3 bench/perplexity.py        # 8.472 / 16.633 / 5.234 is our build
```

Set `URL` if the server is not on `http://localhost:8000`. `long_prompt.py`, `many_chats.py` and `quoted_calls.py` are the other tests in
`bench/`. The graded questions and the cost per right answer of the [results sheet](../../../docs/results-sheet.md) use the scripts that page names. `OUT=some/folder` saves the raw numbers, `EFFORT` sets the thinking level (default `none`).

The long prompts and the chats have fewer lines than in the other recipes: this model's tokenizer makes more tokens of the same text, and its longest chat is
400,000 tokens.

## 7. Swap to a drive as well (optional)

By default a chat that does not fit on the card waits in 6 GiB of RAM. To let it go on to a drive, uncomment `XEN_SWAP_DIR` and `XEN_SWAP_DISK_GIB`, the last two lines of
`serve/nemotron.env`, and give the launcher a folder: `SWAP_DIR=/path/on/a/spare/drive`. The files are gone when the server stops. Give every server its own folder: at its start a
server removes swap files it takes for leftovers. We run it with 16 GiB on a
SATA SSD.
