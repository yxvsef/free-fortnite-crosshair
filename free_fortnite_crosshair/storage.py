"""Persistent state: current crosshair, favorites, your own designs, settings.

Stored as one JSON file (~/.free-fortnite-crosshair.json). A v1 config file
(~/.crosshair-libre.json) is migrated automatically on first load.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import CrosshairConfig, default_data_path, _legacy_path


@dataclass
class CustomCrosshair:
    id: str
    name: str
    config: CrosshairConfig
    created: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name,
                "config": self.config.to_dict(), "created": self.created}

    @classmethod
    def from_dict(cls, data: dict) -> "CustomCrosshair":
        return cls(id=str(data.get("id") or _slug(data.get("name", "mine"))),
                   name=str(data.get("name") or "My crosshair")[:60],
                   config=CrosshairConfig.from_dict(data.get("config")),
                   created=float(data.get("created") or time.time()))


def _slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "mine"
    return f"custom-{slug}-{int(time.time() * 1000) % 100000}"


@dataclass
class AppState:
    current: CrosshairConfig = field(default_factory=CrosshairConfig)
    current_name: str = "Matrix"
    favorites: list[str] = field(default_factory=list)   # preset/custom ids
    customs: list[CustomCrosshair] = field(default_factory=list)
    settings: dict = field(default_factory=lambda: {
        "overlay_size": 320, "offset_x": 0, "offset_y": 0,
        "always_on_top": True, "preview_background": "dark",
    })

    # ---------------------------------------------------------- favorites
    def is_favorite(self, item_id: str) -> bool:
        return item_id in self.favorites

    def toggle_favorite(self, item_id: str) -> bool:
        if item_id in self.favorites:
            self.favorites.remove(item_id)
            return False
        self.favorites.append(item_id)
        return True

    # ------------------------------------------------------------ customs
    def add_custom(self, name: str, cfg: CrosshairConfig) -> CustomCrosshair:
        item = CustomCrosshair(id=_slug(name), name=name.strip()[:60] or "My crosshair",
                               config=cfg.copy())
        self.customs.insert(0, item)
        return item

    def delete_custom(self, item_id: str) -> bool:
        before = len(self.customs)
        self.customs = [c for c in self.customs if c.id != item_id]
        self.favorites = [f for f in self.favorites if f != item_id]
        return len(self.customs) != before

    def duplicate_custom(self, item_id: str) -> CustomCrosshair | None:
        for item in self.customs:
            if item.id == item_id:
                return self.add_custom(item.name + " copy", item.config)
        return None

    def to_dict(self) -> dict:
        return {
            "version": 2,
            "current": self.current.to_dict(),
            "current_name": self.current_name,
            "favorites": list(self.favorites),
            "customs": [c.to_dict() for c in self.customs],
            "settings": dict(self.settings),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AppState":
        state = cls()
        if not isinstance(data, dict):
            return state
        if "current" in data:                       # v2
            state.current = CrosshairConfig.from_dict(data.get("current"))
            state.current_name = str(data.get("current_name") or "Custom")[:60]
            state.favorites = [str(f) for f in data.get("favorites", [])]
            state.customs = [CustomCrosshair.from_dict(c)
                             for c in data.get("customs", []) if isinstance(c, dict)]
            if isinstance(data.get("settings"), dict):
                state.settings.update(data["settings"])
        elif "shape" in data or "color" in data:    # v1 single config
            state.current = CrosshairConfig.from_dict(data)
            state.current_name = "Imported from v1"
        return state


def load_state(path: Path | None = None) -> AppState:
    path = path or default_data_path()
    for candidate in (path, _legacy_path()):
        try:
            return AppState.from_dict(json.loads(candidate.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return AppState()


def save_state(state: AppState, path: Path | None = None) -> Path:
    path = path or default_data_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state.to_dict(), indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)
    return path
