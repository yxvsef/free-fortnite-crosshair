# Free Fortnite Crosshair — Free Fortnite Crosshair Overlay in Python

A **free, customizable Fortnite crosshair overlay** built with **Python**
for FPS and battle-royale players. Center a clean crosshair on your screen
and adjust its color, size, thickness, gap, dot and opacity to match your
play style. No account, no paywall, no watermark.

## Features

- **Free crosshair overlay for Fortnite** — no account, no paywall
- **Customizable** — color, length, thickness, center gap, dot, circle
  radius, dark outline and opacity
- **6 presets** — Classic Green, Neon Cyan, Sniper Red, Minimal White,
  Streamer Pink and Tactical T
- **Shapes** — cross, dot, circle + dot, cross + dot, X and T
- **Hotkeys** — `F8` show/hide, `F9` next preset
- **Lightweight** — pure Python + tkinter, zero mandatory dependencies
- **Settings saved automatically** to `~/.free-fortnite-crosshair.json`

## How to use

Requirements: Python 3.10 or newer. No required dependencies
(`tkinter` ships with Python).

```
git clone https://github.com/yxvsef/free-fortnite-crosshair.git
cd free-fortnite-crosshair
python main.py
```

For **global hotkeys inside the game** (F8/F9 while playing), install the
optional listener and restart the app:

```
pip install pynput
python main.py
```

Without `pynput`, F8/F9 work while the control panel has focus.

## Project structure

```
free-fortnite-crosshair/
├── main.py                        # entry point
├── free_fortnite_crosshair/
│   ├── app.py                     # overlay + control panel (tkinter)
│   └── config.py                  # settings, presets and geometry
├── tests/test_config.py
├── pyproject.toml
└── LICENSE                        # MIT
```

## Tests

```
pip install pytest
pytest
```

## Keywords

fortnite crosshair, free fortnite crosshair, crosshair overlay, python
crosshair, fps crosshair, customizable crosshair overlay, fortnite overlay

## Related project

Looking for a crosshair overlay for Valorant, CS2 and other FPS games?
See [free-crosshair](https://github.com/yxvsef/free-crosshair).
More free streamer tools: [free-key-visualizer](https://github.com/yxvsef/free-key-visualizer).

## Disclaimer

This is a visual overlay only: it draws a crosshair on your screen and
never reads, modifies or automates the game. It is not affiliated with
Epic Games. Game rules can change — check the current rules and use it at
your own discretion.

## Contributing

Issues and pull requests are welcome: new presets, import/export of
crosshair codes, second-monitor support, an `.exe` build for players
without Python, and translations.

## License

MIT — use it, copy it, improve it and share it for free.
