#!/usr/bin/env bash
# Downloads Xenithium from its author at the pinned commit, and xgrammar into it. Usage: scripts/fetch.sh [folder]  (default ./xenithium)
set -euo pipefail
PIN=f1cdf124075cbb6155af716e026d50ff846cdd8b   # Niluthon/xenithium, dev/rc, 2026-12-22: the commit of the Glimmer recipe
XGRAMMAR=8f9a1279fdbed47739bd75b4099d1d059a1ce3e0   # mlc-ai/xgrammar v0.2.9
DIR=${1:-xenithium}
[ ! -e "$DIR" ] || { echo "$DIR exists already: remove it or name another folder" >&2; exit 1; }
# unchanged line endings, or the patches do not apply
git -c core.autocrlf=false -c core.eol=lf clone --no-checkout https://github.com/Niluthon/xenithium.git "$DIR"
git -C "$DIR" config core.autocrlf false
git -C "$DIR" config core.eol lf
git -C "$DIR" fetch origin "$PIN"   # by name: the branch it was on may move
git -C "$DIR" -c advice.detachedHead=false checkout "$PIN"
git -c advice.detachedHead=false clone --depth 1 --branch v0.2.9 https://github.com/mlc-ai/xgrammar.git "$DIR/third_party/xgrammar"
[ "$(git -C "$DIR/third_party/xgrammar" rev-parse HEAD)" = "$XGRAMMAR" ] || { echo "xgrammar v0.2.9 is not the commit we tested" >&2; exit 1; }
git -C "$DIR/third_party/xgrammar" submodule update --init --depth 1 3rdparty/dlpack 3rdparty/picojson
echo "Fetched Xenithium ${PIN:0:7} into $DIR"
