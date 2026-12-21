"""Configuration and presets for Free Fortnite Crosshair.

This module does not depend on the GUI, so it can be tested with
plain unit tests without opening any window.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

SHAPES = ("cross", "dot", "circle", "cross_dot", "x", "t")

_HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


def _clamp(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(maximum, int(value)))


@dataclass
class CrosshairConfig:
    """Visual crosshair settings. It only draws: it never touches the game."""

    color: str = "#00ff41"
    shape: str = "cross_dot"
    length: int = 14      # length of each arm, in pixels
    thickness: int = 3    # line thickness
    gap: int = 5          # center gap between arms
    dot_size: int = 4     # center dot size
    circle_radius: int = 18
    outline: bool = True  # dark outline so it stays visible on bright scenes
    opacity: float = 1.0

    def validate(self) -> "CrosshairConfig":
        if not _HEX_COLOR.match(self.color):
            self.color = "#00ff41"
        if self.shape not in SHAPES:
            self.shape = "cross_dot"
        self.length = _clamp(self.length, 2, 80)
        self.thickness = _clamp(self.thickness, 1, 12)
        self.gap = _clamp(self.gap, 0, 40)
        self.dot_size = _clamp(self.dot_size, 1, 20)
        self.circle_radius = _clamp(self.circle_radius, 4, 80)
        self.opacity = max(0.1, min(1.0, float(self.opacity)))
        return self

    def to_dict(self) -> dict:
        return asdict(self.validate())

    @classmethod
    def from_dict(cls, data: dict) -> "CrosshairConfig":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        clean = {k: v for k, v in (data or {}).items() if k in known}
        return cls(**clean).validate()


PRESETS: dict[str, CrosshairConfig] = {
    "Classic Green": CrosshairConfig(
        color="#00ff41", shape="cross_dot", length=14, thickness=3, gap=5, dot_size=4
    ),
    "Neon Cyan": CrosshairConfig(
        color="#00e5ff", shape="cross", length=18, thickness=2, gap=7, dot_size=3
    ),
    "Sniper Red": CrosshairConfig(
        color="#ff1744", shape="circle", length=10, thickness=2, gap=4,
        dot_size=3, circle_radius=22,
    ),
    "Minimal White": CrosshairConfig(
        color="#ffffff", shape="dot", length=8, thickness=2, gap=3, dot_size=5
    ),
    "Streamer Pink": CrosshairConfig(
        color="#ff4fd8", shape="x", length=13, thickness=3, gap=6, dot_size=4
    ),
    "Tactical T": CrosshairConfig(
        color="#ffd600", shape="t", length=15, thickness=3, gap=5, dot_size=3
    ),
}


def default_config_path() -> Path:
    return Path.home() / ".free-fortnite-crosshair.json"


def load_config(path: Path | None = None) -> CrosshairConfig:
    path = path or default_config_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return CrosshairConfig()
    return CrosshairConfig.from_dict(data)


def save_config(config: CrosshairConfig, path: Path | None = None) -> Path:
    path = path or default_config_path()
    path.write_text(
        json.dumps(config.to_dict(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return path


def segments_for(config: CrosshairConfig, center_x: int, center_y: int) -> list[tuple[int, int, int, int]]:
    """Return the lines (x1, y1, x2, y2) of the crosshair centered on a point.

    Pure function: used both for drawing and for testing the geometry.
    """
    cfg = config.validate()
    cx, cy, gap, length = center_x, center_y, cfg.gap, cfg.length
    lines: list[tuple[int, int, int, int]] = []

    if cfg.shape in ("cross", "cross_dot"):
        lines += [
            (cx - gap - length, cy, cx - gap, cy),   # left
            (cx + gap, cy, cx + gap + length, cy),   # right
            (cx, cy - gap - length, cx, cy - gap),   # top
            (cx, cy + gap, cx, cy + gap + length),   # bottom
        ]
    elif cfg.shape == "x":
        d = gap
        e = gap + length
        lines += [
            (cx - e, cy - e, cx - d, cy - d),
            (cx + d, cy - d, cx + e, cy - e),
            (cx - e, cy + e, cx - d, cy + d),
            (cx + d, cy + d, cx + e, cy + e),
        ]
    elif cfg.shape == "t":
        # No top arm: keeps the target's head visible.
        lines += [
            (cx - gap - length, cy, cx - gap, cy),
            (cx + gap, cy, cx + gap + length, cy),
            (cx, cy + gap, cx, cy + gap + length),
        ]
    return lines
