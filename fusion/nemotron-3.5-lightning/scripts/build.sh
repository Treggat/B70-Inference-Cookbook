#!/usr/bin/env bash
# Builds the Docker image and runs the CPU tests in it. Usage: scripts/build.sh [folder] [image]  (default ./xenithium fusion-nemotron:latest)
# JOBS / LINK_JOBS: compile jobs and device-code jobs at once (6 and 4). Fewer need less memory.
set -euo pipefail
DIR=${1:-xenithium}
IMAGE=${2:-fusion-nemotron:latest}
[ -d "$DIR/third_party/xgrammar/include" ] || { echo "no xgrammar in $DIR: run scripts/fetch.sh" >&2; exit 1; }
[ -e "$DIR/src/text/header_gate.cpp" ] || { echo "$DIR is not patched: run scripts/apply_patches.sh" >&2; exit 1; }
docker build -f "$DIR/docker/Dockerfile" --target runtime -t "$IMAGE" \
  --build-arg XEN_BUILD_REV="fusion-$(git -C "$DIR" rev-parse --short HEAD)" \
  --build-arg XEN_BUILD_JOBS="${JOBS:-6}" --build-arg XEN_LINK_JOBS="${LINK_JOBS:-4}" "$DIR"
echo "Built $IMAGE"
