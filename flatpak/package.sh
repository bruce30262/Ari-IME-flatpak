#!/usr/bin/env bash
# Run inside flatpak build with only the staged sources mounted.
set -euo pipefail
test -r /usr/lib/sdk/rust-stable/enable.sh || { echo "Missing rust-stable SDK extension" >&2; exit 1; }
source /usr/lib/sdk/rust-stable/enable.sh
prefix=/app/addons/AriIME
work=$(mktemp -d)
cp -R "$1/." "$work/"
cd "$work"
export CARGO_HOME=$work/cargo CARGO_NET_OFFLINE=true CARGO_BUILD_JOBS=$JOBS
export RUSTFLAGS="--remap-path-prefix=$work=/build"
export CMAKE_PREFIX_PATH=/app
appstreamcli validate --no-net flatpak/*.metainfo.xml
patch -d libchewing --batch --fuzz=0 -p1 < patches/private-library.patch
patch -d ari --batch --fuzz=0 -p1 < patches/dictionary.patch
patch -d ari --batch --fuzz=0 -p1 < patches/tray-icon.patch
install -m644 patches/tray_icon.h ari/src/
cd libchewing
cargo metadata --frozen --format-version 1 >/dev/null
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$work/dep" \
    -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_INSTALL_DATADIR="$prefix/share/fcitx5/ari-ime" \
    -DBUILD_DOC=OFF -DBUILD_TESTING=OFF -DBUILD_SHARED_LIBS=ON -DWITH_SQLITE3=ON \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DFETCHCONTENT_SOURCE_DIR_CORROSION="$work/corrosion"
cmake --build build --target libchewing dict_chewing misc -j "$JOBS"
cmake --install build --strip
cd "$work"
export PKG_CONFIG_PATH="$work/dep/lib/pkgconfig:${PKG_CONFIG_PATH:-}"
pkg-config --exact-version=0.13.1 chewing
cmake -S ari -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$prefix" \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DCMAKE_CXX_FLAGS="-ffile-prefix-map=$work=/build" -DBUILD_TESTING=OFF
cmake --build build -j "$JOBS"
cmake --install build --strip
mkdir -p "$prefix/lib/ari-ime"
install -m755 dep/lib/libari-chewing.so.3 "$prefix/lib/ari-ime/"
# Profile changes and data deletion are not part of the extension.
rm "$prefix/bin/ari-ime-enable" "$prefix/bin/ari-ime-reset-data"
for binary in "$prefix/lib/fcitx5/ari-ime.so" "$prefix/bin/ari-ime-dict"; do
    ldd "$binary" > deps
    if grep 'not found' deps; then exit 1; fi
    resolved=$(awk '$1=="libari-chewing.so.3" {print $3}' deps)
    test "$(realpath "$resolved")" = "$prefix/lib/ari-ime/libari-chewing.so.3"
done
export ARI_IME_USER_DATA_DIR="$work/profile" XDG_DATA_DIRS="$prefix/share:/app/share:/usr/share"
mkdir "$ARI_IME_USER_DATA_DIR"
"$prefix/bin/ari-ime-dict" candidates su3cl3 > result
grep -Fx $'preedit\t你好' result

doc="$prefix/share/licenses/fcitx5-ari-ime"
install -m644 flatpak/{dependencies.lock,CHANGES} patches/{*.patch,tray_icon.h} "$doc/"
cd libchewing
mkdir -p "$doc/libchewing" "$doc/crates"
install -m644 COPYING AUTHORS "$doc/libchewing/"
for csv in data/dict/chewing/{word,tsi,mini,alt}.csv; do
    grep '^# dc:' "$csv" > "$doc/libchewing/$(basename "$csv" .csv).txt"
done
cargo tree --frozen -p chewing_capi --features sqlite -e normal --prefix none \
    --format '{p}' | awk 'NF==2 {print $1 "-" substr($2,2)}' | sort -u > crates
test "$(wc -l < crates)" -eq 20 || { echo "Review Rust dependency notices" >&2; exit 1; }
while read -r crate; do
    mkdir "$doc/crates/$crate"
    install -m644 vendor/"$crate"/LICENSE* "$doc/crates/$crate/"
done < crates
