#!/usr/bin/env python3
"""Watch for a resolution change on the configured output and run lgfix.py."""
import json, os, subprocess
from pathlib import Path
from gi.repository import Gio, GLib

CONFIG = Path.home() / ".config/lgwatch/config.json"
NAME = "org.cinnamon.Muffin.DisplayConfig"
proxy = Gio.DBusProxy.new_for_bus_sync(
    Gio.BusType.SESSION, Gio.DBusProxyFlags.NONE, None,
    NAME, "/org/cinnamon/Muffin/DisplayConfig", NAME, None)
last = None
pending = 0


def check():
    global last, pending
    pending = 0
    try:
        watch = json.loads(CONFIG.read_text())["watch"]
    except (OSError, ValueError, KeyError):
        return False  # not set up yet
    state = proxy.call_sync("GetCurrentState", None, Gio.DBusCallFlags.NONE, -1, None).unpack()
    size = None
    for spec, modes, _ in state[1]:
        if spec[0] == watch:
            size = next(((m[1], m[2]) for m in modes if m[6].get("is-current")), None)
    if size is None:
        last = None
    elif size != last:
        result = subprocess.run([os.path.expanduser("~/.local/bin/lgfix.py")])
        if result.returncode == 0:
            last = size  # on failure, retry at the next display change
    return False


def changed(_proxy, _sender, signal, _params):
    global pending
    if signal == "MonitorsChanged":
        if pending:
            GLib.source_remove(pending)
        pending = GLib.timeout_add_seconds(3, check)


if __name__ == "__main__":
    proxy.connect("g-signal", changed)
    check()
    GLib.MainLoop().run()
