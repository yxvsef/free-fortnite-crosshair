"""Import / export crosshair codes.

Three formats, auto-detected on import:
  * Free Fortnite Crosshair share code  ``FF1.<base64url json> (legacy FC1 also accepted)``
  * Valorant profile code      ``0;P;c;5;h;0;0l;4;0o;2;0a;1;0f;0;1b;0``
  * CS2 console commands       ``cl_crosshairsize 2; cl_crosshairgap -3; ...``

Conversions between games are approximations (different units), which is
exactly why the designer lets you fine-tune after importing.
"""

from __future__ import annotations

import base64
import json
import re

from .config import CrosshairConfig

# ---------------------------------------------------------------- share code
def to_share_code(cfg: CrosshairConfig, name: str = "") -> str:
    payload = {"name": name, "config": cfg.to_dict()}
    raw = json.dumps(payload, separators=(",", ":")).encode()
    return "FF1." + base64.urlsafe_b64encode(raw).decode().rstrip("=")


def from_share_code(code: str) -> tuple[str, CrosshairConfig]:
    body = code.strip()[4:]
    body += "=" * (-len(body) % 4)
    payload = json.loads(base64.urlsafe_b64decode(body.encode()))
    return str(payload.get("name") or "Imported"), \
        CrosshairConfig.from_dict(payload.get("config"))


# ------------------------------------------------------------------ Valorant
# Valorant color presets: c;<index>, or c;8;u;<RRGGBBAA> for custom.
_VAL_COLORS = {
    0: "#00ff00", 1: "#00ffcc", 2: "#ccff00", 3: "#ffff00",
    4: "#00ffff", 5: "#ffffff", 6: "#ff0000", 7: "#ff66cc",
}


def to_valorant_code(cfg: CrosshairConfig) -> str:
    cfg = cfg.validate()
    r, g, b = cfg.rgb()
    parts = ["0", "P", "c", "8", "u", f"{r:02X}{g:02X}{b:02X}FF",
             "h", "1" if cfg.outline else "0",
             "t", f"{max(0, cfg.outline_thickness):g}",
             "o", "1",
             "d", "1" if cfg.has_dot else "0",
             "z", f"{max(0.5, cfg.dot_size):g}",
             "0b", "1",
             "0l", f"{max(0, cfg.length / 2.5):g}",
             "0o", f"{max(0, cfg.gap / 2):g}",
             "0a", f"{cfg.opacity:.2f}".rstrip("0").rstrip("."),
             "0t", f"{max(0.25, cfg.thickness):g}",
             "0f", "0", "1b", "0"]
    return ";".join(parts)


def from_valorant_code(code: str) -> CrosshairConfig:
    tokens = [t.strip() for t in code.strip().split(";") if t.strip() != ""]
    known = {"c", "u", "h", "t", "o", "d", "z", "s", "a", "f", "m",
             "0b", "0l", "0o", "0a", "0t", "0f",
             "1b", "1l", "1o", "1a", "1t", "1f"}
    fields: dict[str, str] = {}
    i = 0
    while i < len(tokens) - 1:
        if tokens[i] in known:
            fields[tokens[i]] = tokens[i + 1]
            i += 2
        else:  # profile markers like 0 / P / S / A
            i += 1
    color = "#00ff41"
    if fields.get("c") == "8" and "u" in fields and len(fields["u"]) >= 6:
        color = "#" + fields["u"][:6].lower()
    elif fields.get("c", "").isdigit():
        color = _VAL_COLORS.get(int(fields["c"]), color)

    def num(key, default, cast=float):
        try:
            return cast(fields[key])
        except (KeyError, ValueError):
            return default

    length = max(0, num("0l", 4) * 2.5)
    gap = max(0, num("0o", 2) * 2)
    dot = fields.get("d") == "1"
    shape = "cross_dot" if dot else "cross"
    if num("0l", 4) == 0 and dot:
        shape = "dot"
    return CrosshairConfig(
        color=color, shape=shape, length=length,
        thickness=max(0.25, num("0t", 2)), gap=gap,
        dot_size=max(0.5, num("z", 2)), show_dot=dot,
        outline=fields.get("h", "1") == "1",
        outline_thickness=max(0, num("t", 1)),
        opacity=num("0a", 1.0),
    ).validate()


# ----------------------------------------------------------------------- CS2
def to_cs_commands(cfg: CrosshairConfig) -> str:
    cfg = cfg.validate()
    r, g, b = cfg.rgb()
    size = round(cfg.length / 4, 2)
    gap = round(cfg.gap / 2 - 4, 2)
    cmds = [
        "cl_crosshaircolor 5",
        f"cl_crosshaircolor_r {r}", f"cl_crosshaircolor_g {g}",
        f"cl_crosshaircolor_b {b}",
        f"cl_crosshairsize {size:g}",
        f"cl_crosshairthickness {cfg.thickness / 2:g}",
        f"cl_crosshairgap {gap:g}",
        f"cl_crosshairdot {1 if cfg.has_dot else 0}",
        f"cl_crosshair_drawoutline {1 if cfg.outline else 0}",
        f"cl_crosshair_outlinethickness {max(0.5, cfg.outline_thickness / 2):g}",
        "cl_crosshairalpha 255",
        f"cl_crosshair_t {1 if cfg.shape == 't' else 0}",
        "cl_crosshairstyle 4",
    ]
    return "; ".join(cmds)


def from_cs_commands(text: str) -> CrosshairConfig:
    vals: dict[str, float] = {}
    for name, value in re.findall(r"(cl_crosshair\w*)\s+(-?\d+(?:\.\d+)?)", text):
        vals[name] = float(value)
    if not vals:
        raise ValueError("No cl_crosshair commands found")
    presets = {1: "#00ff00", 2: "#ffff00", 3: "#0000ff", 4: "#00ffff"}
    if int(vals.get("cl_crosshaircolor", 5)) == 5:
        color = "#%02x%02x%02x" % (
            int(vals.get("cl_crosshaircolor_r", 0)),
            int(vals.get("cl_crosshaircolor_g", 255)),
            int(vals.get("cl_crosshaircolor_b", 65)))
    else:
        color = presets.get(int(vals.get("cl_crosshaircolor", 1)), "#00ff41")
    dot = vals.get("cl_crosshairdot", 0) >= 1
    shape = "t" if vals.get("cl_crosshair_t", 0) >= 1 else \
        ("cross_dot" if dot else "cross")
    return CrosshairConfig(
        color=color, shape=shape,
        length=max(0, vals.get("cl_crosshairsize", 2.5) * 4),
        thickness=max(0.25, vals.get("cl_crosshairthickness", 1) * 2),
        gap=max(0, (vals.get("cl_crosshairgap", -2) + 4) * 2),
        dot_size=3, show_dot=dot,
        outline=vals.get("cl_crosshair_drawoutline", 1) >= 1,
        outline_thickness=max(0, vals.get("cl_crosshair_outlinethickness", 0.5) * 2),
        opacity=min(1.0, vals.get("cl_crosshairalpha", 255) / 255),
    ).validate()


# --------------------------------------------------------------- auto-detect
def import_any(text: str) -> tuple[str, CrosshairConfig, str]:
    """Return (name, config, format_label) for any supported code."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Paste a code first")
    if cleaned.startswith(("FF1.", "FC1.")):
        name, cfg = from_share_code(cleaned)
        return name, cfg, "Free Fortnite Crosshair share code"
    if "cl_crosshair" in cleaned:
        return "CS2 import", from_cs_commands(cleaned), "CS2 console commands"
    if ";" in cleaned and re.search(r"(^|;)P(;|$)", cleaned):
        return "Valorant import", from_valorant_code(cleaned), "Valorant profile code"
    raise ValueError("Unrecognized code. Paste an FF1 share code, a Valorant "
                     "profile code, or CS2 cl_crosshair commands.")
