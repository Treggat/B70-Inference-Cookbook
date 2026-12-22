#!/usr/bin/env bash
# Applies this recipe's patches to a fresh Xenithium, in order. Usage: scripts/apply_patches.sh [folder]  (default ./xenithium)
set -euo pipefail
PIN=4cf7f8687764b46035232a006ea1a905f3046f08
DIR=${1:-xenithium}
PATCHES=$(cd "$(dirname "$0")/../patches" && pwd)
[ "$(git -C "$DIR" rev-parse HEAD)" = "$PIN" ] || { echo "$DIR is not at the pinned commit (patched already?): run scripts/fetch.sh again" >&2; exit 1; }
if ! git -C "$DIR" -c user.name=cookbook -c user.email=cookbook@localhost am "$PATCHES"/*.patch; then
  git -C "$DIR" am --abort
  echo "A patch did not apply; $DIR is back at the pinned commit" >&2
  exit 1
fi
echo "Applied $(ls "$PATCHES"/*.patch | wc -l) patches"
