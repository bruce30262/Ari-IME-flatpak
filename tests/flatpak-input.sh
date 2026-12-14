#!/usr/bin/env bash
# Run in a dedicated X11 display and D-Bus session only.
set -euo pipefail
cd "$(dirname "$0")"
: "${DISPLAY:?missing test display}" "${DBUS_SESSION_BUS_ADDRESS:?missing test bus}" "${KDE_BRANCH:?}"
app=org.fcitx.Fcitx5
dir=$(mktemp -d "$HOME/.ari-test.XXXXXXXX")
cleanup() {
    if [[ -n ${pid:-} ]]; then
        kill "$pid" 2>/dev/null || true
        wait "$pid" || true
        tail -40 "$dir/fcitx.log"
    fi
    rm -r -- "$dir"
}
trap cleanup EXIT
mkdir -p "$dir/config/fcitx5" "$dir/data" "$dir/cache"
cat > "$dir/config/fcitx5/profile" <<'PROFILE'
[Groups/0]
Name=Default
Default Layout=us
DefaultIM=ari-ime

[Groups/0/Items/0]
Name=keyboard-us

[Groups/0/Items/1]
Name=ari-ime

[Groups/0/Items/2]
Name=mcbopomofo

[GroupOrder]
0=Default
PROFILE

# Set XDG paths inside the sandbox after Flatpak's own environment setup.
for pass in first restart; do
    flatpak run --unshare=network --filesystem="$dir" --command=env "$app" \
        XDG_CONFIG_HOME="$dir/config" XDG_DATA_HOME="$dir/data" XDG_CACHE_HOME="$dir/cache" \
        /app/bin/fcitx5 -D > "$dir/fcitx.log" 2>&1 &
    pid=$!
    for attempt in {1..60}; do
        kill -0 "$pid"
        if grep -q 'Loaded addon ari-ime' "$dir/fcitx.log"; then break; fi
        sleep .5
    done
    /usr/bin/python3 test-gtk.py "$pass"
    fcitx5-remote -e
    wait "$pid"
    unset pid
done
