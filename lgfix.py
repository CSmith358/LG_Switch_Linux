#!/usr/bin/env python3
"""Save and restore a monitor layout for each resolution of a dual-mode monitor.

  lgfix.py --list          show active outputs
  lgfix.py --save OUTPUT   save the current layout as OUTPUT's profile for its current resolution
  lgfix.py                 apply the profile for the current resolution
"""
import argparse, json, os, sys
from pathlib import Path
from gi.repository import Gio, GLib

CONFIG = Path.home() / ".config/lgwatch/config.json"
NAME = "org.cinnamon.Muffin.DisplayConfig"


def get_proxy():
    return Gio.DBusProxy.new_for_bus_sync(
        Gio.BusType.SESSION, Gio.DBusProxyFlags.NONE, None,
        NAME, "/org/cinnamon/Muffin/DisplayConfig", NAME, None)


def get_state(proxy):
    serial, monitors, logical, _ = proxy.call_sync(
        "GetCurrentState", None, Gio.DBusCallFlags.NONE, -1, None).unpack()
    current = {}
    for spec, modes, _ in monitors:
        for mode in modes:
            if mode[6].get("is-current"):
                current[spec[0]] = mode
    return serial, current, logical


def resolution(mode):
    return f"{mode[1]}x{mode[2]}"


def load_config():
    if not CONFIG.exists():
        return None
    return json.loads(CONFIG.read_text())


def save(output, current, logical):
    if output not in current:
        sys.exit(f"{output} is not an active output. Active: {', '.join(current)}")
    config = load_config() or {"watch": output, "profiles": {}}
    if config["watch"] != output:
        sys.exit(f"Config is already set up for {config['watch']}. Delete {CONFIG} to start over.")
    layout = [
        {"outputs": [m[0] for m in mons], "x": x, "y": y, "scale": scale,
         "transform": transform, "primary": primary}
        for x, y, scale, transform, primary, mons, *_ in logical
    ]
    key = resolution(current[output])
    config["profiles"][key] = layout
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG.with_suffix(".tmp")
    tmp.write_text(json.dumps(config, indent=2) + "\n")
    os.replace(tmp, CONFIG)
    print(f"Saved {key} profile to {CONFIG}")


def apply(proxy, serial, current):
    config = load_config()
    if not config:
        sys.exit("No config yet. Run: lgfix.py --save OUTPUT")
    watch = config["watch"]
    if watch not in current:
        sys.exit(f"{watch} is off. Nothing changed.")
    key = resolution(current[watch])
    profile = config["profiles"].get(key)
    if not profile:
        sys.exit(f"No profile for {key}. Nothing changed.")
    expected = {o for item in profile for o in item["outputs"]}
    if expected != set(current):
        sys.exit(f"Profile expects {sorted(expected)} but {sorted(current)} are on. Nothing changed.")
    layout = []
    for item in profile:
        modes = [current[o] for o in item["outputs"]]
        scale = min(modes[0][5], key=lambda s: abs(s - item["scale"]))
        layout.append((item["x"], item["y"], scale, item["transform"], item["primary"],
                       [(o, m[0], {}) for o, m in zip(item["outputs"], modes)]))
    # 1 = apply now without saving
    proxy.call_sync(
        "ApplyMonitorsConfig",
        GLib.Variant("(uua(iiduba(ssa{sv}))a{sv})", (serial, 1, layout, {})),
        Gio.DBusCallFlags.NONE, -1, None)
    print(f"Applied {key} profile")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--list", action="store_true")
    group.add_argument("--save", metavar="OUTPUT")
    args = parser.parse_args()
    proxy = get_proxy()
    serial, current, logical = get_state(proxy)
    if args.list:
        for name, mode in current.items():
            print(name, resolution(mode))
    elif args.save:
        save(args.save, current, logical)
    else:
        apply(proxy, serial, current)
