# LG Switch Linux

Automatically fixes display layout and scaling on Linux Mint Cinnamon when an LG dual-mode monitor switches between 4K and 1080p.

## Problem
Toggling dual mode changes the primary display and resets scaling.

## How it works
- `lgwatch.py` listens for Muffin's `MonitorsChanged` D-Bus signal and waits 3 seconds for the displays to settle
- If the LG's resolution changed, it runs `lgfix.py`
- `lgfix.py` makes the LG primary, on the right, at 200% in 4K or 100% in 1080p

## Requirements
- Linux Mint Cinnamon
- Python 3 with PyGObject (`sudo apt install python3-gi`)

## Install
```bash
mkdir -p ~/.local/bin ~/.config/autostart
install -m 755 lgwatch.py lgfix.py ~/.local/bin/
cp autostart/lgwatch.desktop ~/.config/autostart/
```

Log out and back in.

Optional: to delay startup by 60 seconds
```bash
echo 'X-GNOME-Autostart-Delay=60' >> ~/.config/autostart/lgwatch.desktop
```

## Configuration
Output names and positions are for my setup. To find yours, run:
```bash
xrandr | grep " connected"
```

Example output:
```
 xrandr | grep " connected"
DisplayPort-2 connected primary 1920x1080+1920+0 (normal left inverted right x axis y axis) 697mm x 392mm
HDMI-A-0 connected 1920x1080+0+164 (normal left inverted right x axis y axis) 531mm x 299mm

```

Then edit:

|       Value       |     File     |           What to put              |      Mine       |
|-------------------|--------------|------------------------------------|-----------------|
| `LG`              | `lgfix.py`   | Output name of the LG              | `DisplayPort-2` |
| `SIDE`            | `lgfix.py`   | Output name of the other monitor   | `HDMI-A-0`      |
| `"DisplayPort-2"` | `lgwatch.py` | Same as `LG`                       | `DisplayPort-2` |
| `side_y`          | `lgfix.py`   | The Y in the side monitor's `+X+Y` | `429` in 4K, `164` in 1080p |

For `side_y`, arrange the monitors how you like in Display settings, and run the command once in 4k and once in 1080p. You may need to adjust slightly with scaling on.

## Notes
- Built with AI assitance
- Assumes a two-monitor layout. Other displays may be turned off when the fix runs.
- Both monitors must be on and connected to work
- Only tested on my hardware (Linux Mint 22.3, Cinnamon 6.6.9)

