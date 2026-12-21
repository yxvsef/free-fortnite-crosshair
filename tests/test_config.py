"""Configuration and geometry tests (no windows opened)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from free_fortnite_crosshair.config import (  # noqa: E402
    PRESETS,
    CrosshairConfig,
    load_config,
    save_config,
    segments_for,
)


def test_presets_are_valid():
    assert len(PRESETS) >= 5
    for preset in PRESETS.values():
        cfg = CrosshairConfig.from_dict(preset.to_dict())
        assert cfg.color.startswith("#")
        assert cfg.length >= 2


def test_invalid_values_are_corrected():
    cfg = CrosshairConfig(color="red", shape="star", length=9999, thickness=0)
    cfg.validate()
    assert cfg.color == "#00ff41"
    assert cfg.shape == "cross_dot"
    assert cfg.length == 80
    assert cfg.thickness == 1


def test_cross_segments_are_centered():
    cfg = CrosshairConfig(shape="cross", length=10, gap=5)
    lines = segments_for(cfg, 100, 100)
    assert len(lines) == 4
    # No arm touches the center: the gap stays clear.
    for x1, y1, x2, y2 in lines:
        assert not (min(x1, x2) <= 100 <= max(x1, x2) and min(y1, y2) <= 100 <= max(y1, y2)
                    and x1 != x2 and y1 != y2)
    assert (85, 100, 95, 100) in lines
    assert (105, 100, 115, 100) in lines


def test_dot_and_circle_have_no_lines():
    assert segments_for(CrosshairConfig(shape="dot"), 50, 50) == []
    assert segments_for(CrosshairConfig(shape="circle"), 50, 50) == []


def test_save_and_load_roundtrip(tmp_path):
    path = tmp_path / "config.json"
    original = CrosshairConfig(color="#ff4fd8", shape="x", length=20)
    save_config(original, path)
    loaded = load_config(path)
    assert loaded.color == "#ff4fd8"
    assert loaded.shape == "x"
    assert loaded.length == 20
