"""Crosshair model and geometry for Free Fortnite Crosshair.

Pure logic only: no GUI imports, so everything here is unit-testable.
The overlay only *draws* a crosshair; it never touches any game.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

SHAPES = (
    "cross",        # four arms
    "cross_dot",    # four arms + center dot
    "dot",          # center dot only
    "circle",       # ring + center dot
    "cross_circle", # four arms + ring
    "x",            # diagonal arms
    "t",            # no top arm (see the head)
    "diamond",      # rotated square outline + dot
    "square",       # square frame + dot
    "brackets",     # four corner brackets
    "chevron",      # four inward chevrons
    "arrows",       # four inward triangles
    "heart",        # filled heart
    "star",         # filled star
    "flower",       # six-petal flower
    "smiley",       # ring, eyes and smile
)

# Backwards compatibility with v1 (Spanish shape names).
_LEGACY_SHAPES = {
    "cruz": "cross", "cruz_punto": "cross_dot", "punto": "dot",
    "circulo": "circle", "aspa": "x", "te": "t",
}

_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")

PALETTE = (
    "#00ff41", "#00e5ff", "#ffffff", "#ffd600", "#ff1744", "#ff4fd8",
    "#7c4dff", "#00b0ff", "#76ff03", "#ff9100", "#18ffff", "#f50057",
)


def _clamp(value, low, high):
    try:
        value = float(value)
    except (TypeError, ValueError):
        value = float(low)
    return max(float(low), min(float(high), value))


@dataclass
class CrosshairConfig:
    color: str = "#00ff41"
    shape: str = "cross_dot"
    length: float = 12          # arm length, px
    thickness: float = 2        # arm thickness, px
    gap: float = 4              # center gap, px
    dot_size: float = 3         # center dot diameter, px
    circle_radius: float = 16
    show_dot: bool = True
    show_circle: bool = False
    outline: bool = True
    outline_thickness: float = 1
    opacity: float = 1.0

    def validate(self) -> "CrosshairConfig":
        if not _HEX.match(str(self.color)):
            self.color = "#00ff41"
        self.color = self.color.lower()
        self.shape = _LEGACY_SHAPES.get(self.shape, self.shape)
        if self.shape not in SHAPES:
            self.shape = "cross_dot"
        self.length = _clamp(self.length, 0, 80)
        self.thickness = _clamp(self.thickness, 0.25, 14)
        self.gap = _clamp(self.gap, 0, 48)
        self.dot_size = _clamp(self.dot_size, 0.5, 24)
        self.circle_radius = _clamp(self.circle_radius, 1, 90)
        self.outline_thickness = _clamp(self.outline_thickness, 0, 4)
        self.opacity = max(0.1, min(1.0, float(self.opacity)))
        # Shape implies dot / ring visibility unless explicitly overridden
        # by the designer toggles (kept in sync by the UI).
        return self

    @property
    def has_dot(self) -> bool:
        return self.show_dot

    @property
    def has_circle(self) -> bool:
        return self.show_circle or self.shape in ("circle", "cross_circle", "smiley")

    def to_dict(self) -> dict:
        return asdict(self.validate())

    @classmethod
    def from_dict(cls, data: dict | None) -> "CrosshairConfig":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        clean = {k: v for k, v in (data or {}).items() if k in known}
        cfg = cls(**clean).validate()
        # v1 files had no show_dot/show_circle: infer from shape.
        if data and "show_dot" not in data:
            cfg.show_dot = cfg.shape in ("cross_dot", "dot", "circle")
        if data and "show_circle" not in data:
            cfg.show_circle = cfg.shape in ("circle", "cross_circle")
        return cfg

    def copy(self, **changes) -> "CrosshairConfig":
        data = self.to_dict()
        data.update(changes)
        return CrosshairConfig.from_dict(data)

    def rgb(self) -> tuple[int, int, int]:
        c = self.validate().color
        return int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)


def arms_for(cfg: CrosshairConfig, cx: float, cy: float,
             scale: float = 1.0) -> list[tuple[float, float, float, float]]:
    """Arm rectangles (x1, y1, x2, y2) centered on (cx, cy). Pure geometry."""
    cfg = cfg.validate()
    length, thick, gap = cfg.length * scale, cfg.thickness * scale, cfg.gap * scale
    half = thick / 2
    rects: list[tuple[float, float, float, float]] = []
    if cfg.shape in ("cross", "cross_dot", "cross_circle"):
        rects += [
            (cx - gap - length, cy - half, cx - gap, cy + half),
            (cx + gap, cy - half, cx + gap + length, cy + half),
            (cx - half, cy - gap - length, cx + half, cy - gap),
            (cx - half, cy + gap, cx + half, cy + gap + length),
        ]
    elif cfg.shape == "t":
        rects += [
            (cx - gap - length, cy - half, cx - gap, cy + half),
            (cx + gap, cy - half, cx + gap + length, cy + half),
            (cx - half, cy + gap, cx + half, cy + gap + length),
        ]
    elif cfg.shape == "x":
        # Diagonal arms as thin rotated bars approximated by segments;
        # returned as bounding rects is wrong, so use segments_for instead.
        return []
    return rects


def segments_for(cfg: CrosshairConfig, cx: float, cy: float,
                 scale: float = 1.0) -> list[tuple[float, float, float, float]]:
    """Center-line segments for every arm (used for the X shape and tests)."""
    cfg = cfg.validate()
    length, gap = cfg.length * scale, cfg.gap * scale
    if cfg.shape in ("cross", "cross_dot", "cross_circle"):
        return [
            (cx - gap - length, cy, cx - gap, cy),
            (cx + gap, cy, cx + gap + length, cy),
            (cx, cy - gap - length, cx, cy - gap),
            (cx, cy + gap, cx, cy + gap + length),
        ]
    if cfg.shape == "t":
        return [
            (cx - gap - length, cy, cx - gap, cy),
            (cx + gap, cy, cx + gap + length, cy),
            (cx, cy + gap, cx, cy + gap + length),
        ]
    if cfg.shape == "x":
        d = gap / math.sqrt(2)
        e = (gap + length) / math.sqrt(2)
        return [
            (cx - e, cy - e, cx - d, cy - d),
            (cx + d, cy - d, cx + e, cy - e),
            (cx - e, cy + e, cx - d, cy + d),
            (cx + d, cy + d, cx + e, cy + e),
        ]
    return []


def diamond_points(cfg: CrosshairConfig, cx: float, cy: float,
                   scale: float = 1.0) -> list[tuple[float, float]]:
    r = cfg.circle_radius * scale
    return [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]


def pixel_center(width: float, height: float) -> tuple[float, float]:
    """Center of the middle pixel (exact for odd-sized canvases)."""
    return (int(width) // 2 + 0.5, int(height) // 2 + 0.5)


def _normalize(points, cx, cy, radius):
    xs=[p[0] for p in points]; ys=[p[1] for p in points]
    span=max(max(xs)-min(xs), max(ys)-min(ys)) or 1
    scale=(2*radius)/span
    mx=(min(xs)+max(xs))/2; my=(min(ys)+max(ys))/2
    return [(cx+(x-mx)*scale, cy+(y-my)*scale) for x,y in points]


def outline_points(cfg, cx, cy, scale=1.0, grow=0.0):
    """Exactly bbox-centered points for diamond/square/star/heart."""
    r=max(0.25, cfg.circle_radius*scale+grow)
    if cfg.shape == "diamond":
        pts=[(0,-1),(1,0),(0,1),(-1,0)]
    elif cfg.shape == "square":
        pts=[(-1,-1),(1,-1),(1,1),(-1,1)]
    elif cfg.shape == "star":
        pts=[]
        for i in range(10):
            rad=1 if i%2==0 else 0.45
            ang=-math.pi/2+i*math.pi/5
            pts.append((rad*math.cos(ang),rad*math.sin(ang)))
    elif cfg.shape == "heart":
        pts=[]
        for i in range(48):
            t=2*math.pi*i/48
            x=16*math.sin(t)**3
            y=-(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))
            pts.append((x,y))
    else:
        return []
    return _normalize(pts,cx,cy,r)


def shape_segments(cfg, cx, cy, scale=1.0):
    """Centered segments for brackets and chevrons."""
    r=(cfg.gap+cfg.length)*scale
    arm=max(1.0,cfg.length*scale*0.65)
    if cfg.shape == "brackets":
        out=[]
        for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)):
            x,y=cx+sx*r,cy+sy*r
            out += [(x,y,x-sx*arm,y),(x,y,x,y-sy*arm)]
        return out
    if cfg.shape == "chevron":
        inner=max(0.0,cfg.gap*scale); wing=max(2.0,cfg.length*scale)
        return [
            (cx-wing,cy-r,cx,cy-inner),(cx,cy-inner,cx+wing,cy-r),
            (cx-wing,cy+r,cx,cy+inner),(cx,cy+inner,cx+wing,cy+r),
            (cx-r,cy-wing,cx-inner,cy),(cx-inner,cy,cx-r,cy+wing),
            (cx+r,cy-wing,cx+inner,cy),(cx+inner,cy,cx+r,cy+wing)]
    return []


def arrow_triangles(cfg, cx, cy, scale=1.0):
    gap=cfg.gap*scale; length=max(1.0,cfg.length*scale); half=max(1.0,cfg.thickness*scale*1.8)
    return [
        [(cx-gap,cy),(cx-gap-length,cy-half),(cx-gap-length,cy+half)],
        [(cx+gap,cy),(cx+gap+length,cy-half),(cx+gap+length,cy+half)],
        [(cx,cy-gap),(cx-half,cy-gap-length),(cx+half,cy-gap-length)],
        [(cx,cy+gap),(cx-half,cy+gap+length),(cx+half,cy+gap+length)]]


def petal_centers(cfg, cx, cy, scale=1.0):
    r=cfg.circle_radius*scale*0.58
    return [(cx+r*math.cos(-math.pi/2+i*math.pi/3),
             cy+r*math.sin(-math.pi/2+i*math.pi/3)) for i in range(6)]


# --------------------------------------------------------------------- paths
def default_data_path() -> Path:
    return Path.home() / ".free-fortnite-crosshair.json"


def _legacy_path() -> Path:
    return Path.home() / ".crosshair-libre.json"


def load_config(path: Path | None = None) -> CrosshairConfig:
    """Load just the current crosshair (v2 file, with v1 fallback)."""
    from .storage import load_state
    return load_state(path).current


def save_config(cfg: CrosshairConfig, path: Path | None = None) -> Path:
    from .storage import load_state, save_state
    state = load_state(path)
    state.current = cfg
    return save_state(state, path)
