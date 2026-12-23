# Recipe

Every command runs in this recipe's folder, `fusion/qwen4-35b-a3b/`.

## 1. Fetch Xenithium

```bash
scripts/fetch.sh
```

Clones [Xenithium](https://github.com/Niluthon/xenithium) from its author into `./xenithium`, at commit `4cf7f8687764b46035232a006ea1a905f3046f08`, and
[xgrammar](https://github.com/mlc-ai/xgrammar) v0.2.9 into it.

The commit is on Xenithium's `dev/rc` branch, from 2026-12-22. No release holds it yet. When one does, the recipe moves to that release after a rebuild
and the sanity check.

## 2. Apply the patches

```bash
scripts/apply_patches.sh
```

It stops at the first problem and leaves Xenithium as it was. What each patch does is on the [chapter page](../../README.md#who-made-what).

## 3. Build the image

```bash
scripts/build.sh
```

Uses Xenithium's own Dockerfile, which brings the compiler, oneAPI and the GPU driver's user-space part. Your machine supplies the kernel driver and Docker. The
build runs the CPU tests and fails if one fails.

It uses six compile jobs and four device-code jobs. With little memory, use fewer: `JOBS=3 LINK_JOBS=2 scripts/build.sh`.

Without Docker, follow Xenithium's README for Ubuntu 26.04 and add `-DXENITHIUM_XGRAMMAR=ON -DXENITHIUM_XGRAMMAR_SOURCE=third_party/xgrammar` to the cmake
line. We have not tested that route.

## 4. Download the model and the drafter

| what | where | version we tested | size |
|---|---|---|---|
| checkpoint | [chwar102145/Qwen4-35B-A3B-W4A16-G128-AutoRound-FP8PLE](https://huggingface.co/chwar102145/Qwen4-35B-A3B-W4A16-G128-AutoRound-FP8PLE) | `f4322b88` | 45.5 GB |
| drafter | [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | `162f0a55` | 0.8 GB |

```bash
hf download chwar102145/Qwen4-35B-A3B-W4A16-G128-AutoRound-FP8PLE --revision f4322b88fca77605e650378866362ff287e672eb --local-dir /path/to/checkpoint
hf download RadixArk/Qwen4-35B-A3B-Dflash2 --revision 162f0a55c9d0649a91eaf7d4514df15f6c5c95c8 --local-dir /path/to/drafter
```

Keep the checkpoint on a local drive: the engine reads its n-gram table from it while it answers.

## 5. Start the server

```bash
cp serve/qwen4.env.example serve/qwen4.env
MODEL=/path/to/checkpoint DRAFTER=/path/to/drafter serve/serve-qwen4.sh
```

It listens on port 8000 with an OpenAI-compatible API, for this machine only. `BIND=0.0.0.0` opens it to your network. It has no key then: anyone who can reach the port
can use it. On a two-card box, `CARD=1` picks the second card. The other options are at the top of
[the launcher](../serve/serve-qwen4.sh).

## 6. Check it before you trust it

```bash
python3 bench/sanity.py            # six checks; stop here if one fails
python3 bench/speed.py             # about 2 minutes
python3 bench/perplexity.py        # about 20 seconds: 5.243 / 8.416 / 3.150 is our build
```

Set `URL` if the server is not on `http://localhost:8000`. `long_prompt.py`, `many_chats.py` and `quoted_calls.py` are the rest of the
[results sheet](../../../docs/results-sheet.md). `OUT=some/folder` saves the raw numbers.

## 7. Swap to a drive as well (optional)

By default a chat that does not fit on the card waits in 7 GiB of RAM. To let it go on to a drive, uncomment the two `XEN_SWAP_DIR` lines in
`serve/qwen4.env` and give the launcher a folder: `SWAP_DIR=/path/on/a/spare/drive`. The files are gone when the server stops.

## Audio (optional)

Patch 3 adds audio input. It needs an adapter folder: a Qwen3-Omni audio encoder and a trained projector. Ours is not published.
[Audio input on the vLLM recipe](../../../vllm/qwen4-35b-a3b-vision/docs/EARS.md) has the training code, the data recipe and the step that builds the folder. The
setting is `XEN_AUDIO`, the adapter folder as the container sees it. It takes about 1.4 GiB of the card, and with our adapter the pool above still fits.
