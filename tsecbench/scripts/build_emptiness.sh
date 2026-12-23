#!/usr/bin/env bash
# Rebuild Emptiness Linux binaries (x86_64 + aarch64) using Emptiness's own
# scripts/build-linux.sh, then copy them into ./bin.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${EMPTINESS_SRC:-$ROOT/.build/Emptiness}"

if [ ! -d "$SRC/.git" ]; then
    mkdir -p "$(dirname "$SRC")"
    git clone --depth 1 https://github.com/AntinomyLabs/Emptiness.git "$SRC"
fi

(cd "$SRC" && ./scripts/build-linux.sh)
cp "$SRC/target/linux/emptiness-x86_64" "$ROOT/bin/emptiness-x86_64"
cp "$SRC/target/linux/emptiness-aarch64" "$ROOT/bin/emptiness-aarch64"
chmod 755 "$ROOT/bin/emptiness-x86_64" "$ROOT/bin/emptiness-aarch64"
echo "Built binaries copied to $ROOT/bin"
