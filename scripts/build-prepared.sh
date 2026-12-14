#!/usr/bin/env bash
# This script ships at the root of the extracted source bundle.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
out=$PWD
app=org.fcitx.Fcitx5
id=$app.Addon.AriIME
sdk=$(flatpak info --show-sdk "$app//stable")
runtime=$(flatpak info --show-runtime "$app//stable")
[[ $runtime == org.kde.Platform/x86_64/* && $sdk == "org.kde.Sdk/x86_64/${runtime##*/}" ]]
if [[ -n ${KDE_BRANCH:-} && ${runtime##*/} != "$KDE_BRANCH" ]]; then
    echo "Expected KDE $KDE_BRANCH, found $runtime. Review the runtime before upgrading." >&2
    exit 1
fi
flatpak info "$sdk" >/dev/null
echo "Building $id with $sdk and $(flatpak info --show-commit "$app//stable")"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
flatpak build-init --type=extension "$tmp/build" "$id" "$sdk" "$app" stable
grep -Fxq "runtime=$runtime" "$tmp/build/metadata"
flatpak build --unshare=network --filesystem="$src:ro" --env=JOBS="${JOBS:-6}" \
    "$tmp/build" bash "$src/flatpak/package.sh" "$src"
files=$tmp/build/files
data=$files/share/fcitx5/ari-ime
cmp "$src/ari/data/context-model.bin" "$data/context-model.bin"
cmp "$src/ari/data/ari-ime.svg" "$files/share/icons/hicolor/scalable/apps/ari-ime.svg"
for file in alt mini tsi word swkb symbols; do
    test -s "$data/libchewing/$file.dat"
done
test "$(find "$files" -name '*.dat' | wc -l)" -eq 6
version=$(python3 "$src/flatpak/metadata.py" "$files/share")
flatpak build-export --runtime --files=files "$tmp/repo" "$tmp/build" stable
name="fcitx5-ari-ime_${version}_x86_64.flatpak"
flatpak build-bundle --runtime "$tmp/repo" "$tmp/$name" "$id" stable
mv "$tmp/$name" "$out/$name"
