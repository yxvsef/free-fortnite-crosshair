# Free Fortnite Crosshair 🎯

**Fortnite pro crosshair gallery, designer and overlay — 100% free, no account, no ads.**

![Free Fortnite Crosshair gallery](preview.png)

Fortnite's reticle moves and blooms. This gives you a fixed, exact-center
reference on top of your screen: pick a pro-inspired style, star your
favorites, design your own down to mega-small, import a code — done.

## Features

- **▦ Pro gallery** — 72 built-in crosshairs: 24 Fortnite pro-inspired
  styles (Bugha, Clix, Peterbot, Pollo, Mongraal, Queasy, Veno…),
  24 ranked/minimal styles (micro dot, edit dot, hipfire ring, zero
  build…) and 24 fun styles (heart, star, smiley, loot llama…).
  Search, filter by collection (Fortnite Pro / Ranked / Fun) and
  category (Pro / Minimal / Neon / Tactical / Fun), one-click **Apply**.
- **★ Favorites** — star any crosshair; `F9` cycles your favorites in game.
- **✎ Designer** — create your own: 16 shapes (cross, dot, ring, X,
  T-style, diamond, square, brackets, chevron, arrows, heart, star,
  flower, smiley…), color palette + custom color, and quarter-pixel
  sliders down to mega-small sizes (0 length, 0.25 thickness, 0.5 dot)
  with a **Micro** button. The preview is locked to the exact middle
  pixel, with center guides and zoom, on dark / light / map / checker
  backgrounds — the crosshair never drifts off-center while you edit.
- **♥ My Crosshairs** — save your designs with a name, edit, duplicate
  and delete them. Everything persists between sessions.
- **⇄ Import / Export codes** — share your crosshair with an **FF1
  share code**; Valorant profile codes and CS2 console commands also
  import (auto-detected) and your design converts back to those
  formats. You can also load an HTTPS JSON catalog/API
  (`[{"name": "...", "code": "..."}]`). The big crosshair databases
  publish no documented public API, so the app links to them for manual
  code copying instead of scraping them.
- **Lobby-style UI** — deep indigo panels, sky-blue/yellow accents,
  slanted animated buttons, rarity-colored cards (gold pro, purple
  neon, blue tactical, green fun), hover lift, page slide-in,
  "Equipped" toast and animated header/sidebar. All drawn with plain
  shapes: no Epic Games assets, fonts, logos or screenshots. Animations
  can be turned off in Overlay & Settings.
- **Overlay** — transparent, always-on-top, exact screen center,
  click-through on Windows, adjustable size and position offset.
  `F8` show/hide. Global hotkeys with the optional `pynput` package.

> Pro styles are **approximate recreations** drawn from plain numbers
> (color, length, gap…). Fortnite's own reticle is dynamic and players
> change their settings often. This project is not affiliated with
> Epic Games, any player or any team. No game assets are used anywhere.

## Quick start

Requires Python 3.10+. No mandatory dependencies (uses `tkinter`, which
ships with Python).

```bash
git clone https://github.com/yxvsef/free-fortnite-crosshair.git
cd free-fortnite-crosshair
python main.py
```

Or as a module: `python -m free_fortnite_crosshair`

Optional global hotkeys (F8/F9 while in game):

```bash
pip install pynput
```

## Fair play

This only **draws** a crosshair on your screen — the equivalent of a dot
stuck on your monitor:

- ❌ No game-memory reading, no player APIs
- ❌ No aim assist, no automation, no injection

⚠️ Check Fortnite's rules before using any overlay in competitive
play, and use it where allowed (practice, creative, streaming, casual
modes). When in doubt, keep it for training and content.

## Project structure

```
free-fortnite-crosshair/
├── main.py                        # quick entry point: python main.py
├── preview.png                    # gallery screenshot
├── free_fortnite_crosshair/
│   ├── app.py                     # dark pro UI: gallery, designer, overlay
│   ├── library.py                 # 72 Fortnite pro/ranked/fun presets
│   ├── config.py                  # crosshair model + geometry (pure logic)
│   ├── codes.py                   # FF1 / Valorant / CS2 import-export
│   ├── online.py                  # optional HTTPS JSON catalog import
│   └── storage.py                 # favorites + your designs (JSON)
└── tests/
    └── test_config.py             # tests, no GUI needed
```

## Tests

```bash
python -m unittest discover -s tests   # or: pytest
```

## License

[MIT](LICENSE) — use it, copy it, improve it, share it for free.
