"""Type into an isolated GTK3 entry using the active Flatpak input service."""
import ctypes as c
import os
from pathlib import Path
import subprocess
import sys
import time

os.environ["GTK_IM_MODULE"] = "fcitx"
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

owner = subprocess.check_output([
    "busctl", "--user", "call", "org.freedesktop.DBus", "/org/freedesktop/DBus",
    "org.freedesktop.DBus", "GetConnectionUnixProcessID", "s", "org.fcitx.Fcitx5",
], text=True).split()[1]
proc = Path("/proc") / owner
runtime = f"runtime=runtime/org.kde.Platform/x86_64/{os.environ['KDE_BRANCH']}"
if (os.readlink(proc / "exe") != "/app/bin/fcitx5-bin"
        or runtime not in (proc / "root/.flatpak-info").read_text().splitlines()):
    raise RuntimeError("Wrong Fcitx5 process or runtime")
print(runtime)

x11 = c.CDLL("libX11.so.6")
xtest = c.CDLL("libXtst.so.6")
x11.XOpenDisplay.restype = c.c_void_p
display = c.c_void_p(x11.XOpenDisplay(None))
if not display:
    raise RuntimeError("Missing X11 display")


def wait(seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        time.sleep(0.005)


def select(name):
    subprocess.run(["fcitx5-remote", "-s", name], check=True)
    wait(0.6)
    active = subprocess.check_output(["fcitx5-remote", "-n"], text=True).strip()
    if active != name:
        raise RuntimeError(f"Expected {name}, got {active}")
    print(name)


def check(keys, expected):
    entry.set_text("")
    for key in keys.split():
        code = x11.XKeysymToKeycode(display, x11.XStringToKeysym(key.encode()))
        for pressed in (1, 0):
            if not window.is_active() or not entry.is_focus():
                raise RuntimeError("Test entry lost focus")
            if not code or not xtest.XTestFakeKeyEvent(display, code, pressed, 0):
                raise RuntimeError(key)
            x11.XFlush(display)
            wait(0.06)
    wait(0.5)
    if entry.get_text() != expected:
        raise RuntimeError(f"{keys}: expected {expected!r}, got {entry.get_text()!r}")
    print(keys, expected)


window = Gtk.Window(title="Ari IME test")
entry = Gtk.Entry()
window.add(entry)
window.show_all()
window.present()
window.get_window().focus(0)
entry.grab_focus()
try:
    wait(1)
    select("ari-ime")
    maps = (proc / "maps").read_text()
    for library in ("fcitx5/ari-ime.so", "ari-ime/libari-chewing.so.3"):
        if f"/app/addons/AriIME/lib/{library}" not in maps:
            raise RuntimeError(f"Missing extension library {library}")
    if sys.argv[1] == "first":
        check("s u 3 Return", "你")
        check("s u 3 Down 2 Return", "妳")
    else:
        check("s u 3 Return", "妳")
        check("v i m Return", "vim")
        check("a c e r u slash 6 a j 4 Return", "acer螢幕")
        check("c p 3 t semicolon 6 t j space v u 0 4 Return", "很常出現")
        select("mcbopomofo")
        check("s u 3 c l 3 Return", "你好")
        select("keyboard-us")
        check("a b c", "abc")
finally:
    window.destroy()
