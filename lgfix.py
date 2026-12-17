#!/usr/bin/env python3
"""Make the LG primary, on the right, at 200% in 4K or 100% in 1080p."""
from gi.repository import Gio, GLib

LG, SIDE = "DisplayPort-2", "HDMI-A-0"
NAME = "org.cinnamon.Muffin.DisplayConfig"

proxy = Gio.DBusProxy.new_for_bus_sync(
    Gio.BusType.SESSION, Gio.DBusProxyFlags.NONE, None,
    NAME, "/org/cinnamon/Muffin/DisplayConfig", NAME, None)

serial, monitors, _, props = proxy.call_sync(
    "GetCurrentState", None, Gio.DBusCallFlags.NONE, -1, None).unpack()

current = {}
for spec, modes, _ in monitors:
    for mode in modes:
        if mode[6].get("is-current"):
            current[spec[0]] = mode

lg, side = current[LG], current[SIDE]
is_4k = lg[1] == 3840
lg_scale = min(lg[5], key=lambda s: abs(s - (2.0 if is_4k else 1.0)))
side_scale = 1.0

logical = props.get("layout-mode", 1) == 1
side_width = side[1] * (2 if is_4k else 1)
side_y = 429 if is_4k else 164

layout = [
    (0, side_y, side_scale, 0, False, [(SIDE, side[0], {})]),
    (side_width, 0, lg_scale, 0, True, [(LG, lg[0], {})]),
]

# 1 = apply now without saving
proxy.call_sync(
    "ApplyMonitorsConfig",
    GLib.Variant("(uua(iiduba(ssa{sv}))a{sv})", (serial, 1, layout, {})),
    Gio.DBusCallFlags.NONE, -1, None)
print("Applied:", "4K at 200%" if is_4k else "1080p at 100%")
