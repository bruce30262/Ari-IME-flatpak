#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=$PWD/out
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
src=$tmp/src
python3 scripts/prepare-dependencies.py "$src" "$@"
cp -a flatpak patches "$src/"
cp scripts/build-prepared.sh "$src/"
cp docs/REBUILD.md "$src/"
version=$(python3 "$src/flatpak/metadata.py" "$tmp/share")
base=fcitx5-ari-ime_${version}
archive=${base}_source.tar.zst
# Ship the build inputs, excluding unused MOE data and local Python caches.
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@0 \
    --exclude=__pycache__ --exclude='libchewing/data/dict/moe/sources' \
    --exclude='libchewing/data/dict/moe/*.csv' \
    -C "$tmp" --transform="s,^src,$base," --zstd -cf "$tmp/$archive" src
mkdir "$tmp/out"
tar --zstd -xf "$tmp/$archive" -C "$tmp/out"
cd "$tmp/out"
bash "$base/build-prepared.sh"
name=${base}_x86_64.flatpak
mv "$tmp/$archive" .
sha256sum "$name" "$archive" | tee SHA256SUMS
mkdir -p "$out"
mv "$name" "$archive" SHA256SUMS "$out/"
