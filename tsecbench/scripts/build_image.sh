#!/usr/bin/env bash
# Build the hosted-evaluation image and export a tar.gz suitable for upload.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="${IMAGE:-emptiness-tsec:0.1.0}"
PLATFORM="${PLATFORM:-linux/amd64}"
export DOCKER_CONFIG="${DOCKER_CONFIG:-$ROOT/.docker}"
mkdir -p "$DOCKER_CONFIG"

if [ ! -f "$ROOT/bin/emptiness-x86_64" ]; then
    "$ROOT/scripts/build_emptiness.sh"
fi

docker build --platform "$PLATFORM" -t "$IMAGE" "$ROOT"
docker run --rm --entrypoint emptiness "$IMAGE" --version
docker run --rm --entrypoint python3 "$IMAGE" -c "import sys; print(sys.version.split()[0])"

STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="${OUT:-$ROOT/dist/emptiness-tsec-${STAMP}.tar.gz}"
mkdir -p "$(dirname "$OUT")"
docker save "$IMAGE" | gzip -1 > "$OUT"
ls -lh "$OUT"
echo "Upload this file as the hosted Agent image: $OUT"
