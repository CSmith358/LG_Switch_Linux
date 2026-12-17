#!/usr/bin/env python3
import os, subprocess
from gi.repository import Gio, GLib

NAME = "org.cinnamon.Muffin.DisplayConfig"
proxy = Gio.DBusProxy.new_for_bus_sync(
    Gio.BusType.SESSION, Gio.DBusProxyFlags.NONE, None,
    NAME, "/org/cinnamon/Muffin/DisplayConfig", NAME, None)
last = None
pending = 0

def check():
    global last, pending
    pending = 0
    state = proxy.call_sync("GetCurrentState", None, Gio.DBusCallFlags.NONE, -1, None).unpack()
    width = None
    for spec, modes, _ in state[1]:
        if spec[0] == "DisplayPort-2":
            width = next((m[1] for m in modes if m[6].get("is-current")), None)
    if width and width != last:
        subprocess.run([os.path.expanduser("~/.local/bin/lgfix.py")])
    last = width
    return False

def changed(_proxy, _sender, signal, _params):
    global pending
    if signal == "MonitorsChanged":
        if pending:
            GLib.source_remove(pending)
        pending = GLib.timeout_add_seconds(3, check)

proxy.connect("g-signal", changed)
check()
GLib.MainLoop().run()
