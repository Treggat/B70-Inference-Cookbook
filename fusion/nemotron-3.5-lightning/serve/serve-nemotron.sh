#!/usr/bin/env bash
# Starts the server in the foreground; Ctrl-C stops it. Needs MODEL and DRAFTER, the folders of the two downloads:
#   MODEL=~/models/nemotron-3.5-lightning-w4a16 DRAFTER=~/models/nemotron-3.5-lightning-mtp-w4a16 serve/serve-nemotron.sh
# Optional: BIND (127.0.0.1 = this machine only; 0.0.0.0 = your whole network, with no key), PORT (8000), CARD (0), IMAGE (fusion-nemotron:latest), ENV_FILE (serve/nemotron.env), CACHE (~/.cache/fusion),
#           SWAP_DIR (a folder on a drive you can afford to wear out), NAME (fusion-nemotron)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
: "${MODEL:?set MODEL to the checkpoint folder}" "${DRAFTER:?set DRAFTER to the drafter folder}"
ENV_FILE=${ENV_FILE:-$HERE/nemotron.env}
CACHE=${CACHE:-$HOME/.cache/fusion}
[ -f "$ENV_FILE" ] || { echo "no $ENV_FILE: copy serve/nemotron.env.example" >&2; exit 1; }
for d in "$MODEL" "$DRAFTER"; do [ -f "$d/config.json" ] || { echo "no config.json in $d" >&2; exit 1; }; done
mkdir -p "$CACHE"
groups=()
for gid in $(stat -c %g /dev/dri/renderD* /dev/dri/card* | sort -u); do groups+=(--group-add "$gid"); done
swap=()
if [ -n "${SWAP_DIR:-}" ]; then mkdir -p "$SWAP_DIR"; swap=(-v "$(realpath "$SWAP_DIR"):/swap"); fi
# the server reads its settings from the file; a few are read from the environment, so it gets both
tty=(); [ -t 0 ] && tty=(-it)
exec docker run --rm "${tty[@]}" --name "${NAME:-fusion-nemotron}" --init \
  --device /dev/dri "${groups[@]}" --user "$(id -u):$(id -g)" --ulimit memlock=-1 \
  -p "${BIND:-127.0.0.1}:${PORT:-8000}:8000" --env-file "$ENV_FILE" -e ZE_AFFINITY_MASK="${CARD:-0}" \
  -e HOME=/cache -e XDG_CACHE_HOME=/cache -e XDG_STATE_HOME=/cache/state \
  -v "$(realpath "$MODEL"):/models/model:ro" -v "$(realpath "$DRAFTER"):/models/drafter:ro" -v "$(realpath "$CACHE"):/cache" \
  -v "$(realpath "$ENV_FILE"):/config/nemotron.env:ro" "${swap[@]}" \
  "${IMAGE:-fusion-nemotron:latest}" xenithium-server --settings /config/nemotron.env --model /models/model --drafter-model /models/drafter --host 0.0.0.0 --port 8000 "$@"
