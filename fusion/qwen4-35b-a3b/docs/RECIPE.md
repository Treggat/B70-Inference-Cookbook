# Recipe

> **Preview.** The scripts named here are not in the repo yet.

Every step runs in this recipe's folder.

| step | script | what it does |
|---|---|---|
| 1 | `scripts/fetch.sh` | clones Xenithium at commit `4cf7f8687764b46035232a006ea1a905f3046f08` and xgrammar v0.2.9 |
| 2 | `scripts/apply_patches.sh` | applies the seven patches in order and stops at the first problem |
| 3 | `scripts/build.sh` | builds Xenithium's own Docker image with xgrammar switched on, and runs the CPU tests |
| 4 | | download the checkpoint and the drafter (links in the [credits](../README.md#credits)) |
| 5 | `serve/serve-qwen4.sh` | starts the server with your copy of `serve/qwen4.env.example` |
| 6 | `bench/` | a sanity check first, then the tests of the [results sheet](../../../docs/results-sheet.md) |

## The pin

The commit is on Xenithium's `dev/rc` branch, from 2026-12-22. No release holds it yet. When one does, the recipe moves to that release after a rebuild
and the sanity check.

## Audio

Patch 5 adds audio input. It needs an adapter folder: a Qwen3-Omni audio encoder and a trained projector. Ours is not published.
[Audio input on the vLLM recipe](../../../vllm/qwen4-35b-a3b-vision/docs/EARS.md) has the training code, the data recipe and the step that builds the folder.
