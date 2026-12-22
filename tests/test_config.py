"""Config, geometry, library, codes and storage tests (no GUI needed).

Runnable with pytest or plain unittest:
    python -m unittest discover -s tests
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from free_fortnite_crosshair.codes import (  # noqa: E402
    from_cs_commands, from_share_code, from_valorant_code, import_any,
    to_cs_commands, to_share_code, to_valorant_code,
)
from free_fortnite_crosshair.config import (  # noqa: E402
    SHAPES, CrosshairConfig, arms_for, outline_points, pixel_center,
    segments_for, shape_segments,
)
from free_fortnite_crosshair.online import parse_catalog  # noqa: E402
from free_fortnite_crosshair.library import LIBRARY, search  # noqa: E402
from free_fortnite_crosshair.storage import AppState, load_state, save_state  # noqa: E402


class ConfigTests(unittest.TestCase):
    def test_invalid_values_are_corrected(self):
        cfg = CrosshairConfig(color="red", shape="unknown", length=9999, thickness=0)
        cfg.validate()
        self.assertEqual(cfg.color, "#00ff41")
        self.assertEqual(cfg.shape, "cross_dot")
        self.assertEqual(cfg.length, 80)
        self.assertEqual(cfg.thickness, 0.25)

    def test_legacy_spanish_shapes_migrate(self):
        self.assertEqual(CrosshairConfig.from_dict({"shape": "cruz"}).shape, "cross")
        self.assertEqual(CrosshairConfig.from_dict({"shape": "aspa"}).shape, "x")
        cfg = CrosshairConfig.from_dict({"shape": "circulo", "color": "#ff0000"})
        self.assertEqual(cfg.shape, "circle")
        self.assertTrue(cfg.has_circle and cfg.has_dot)

    def test_cross_arms_are_centered_with_gap(self):
        cfg = CrosshairConfig(shape="cross", length=10, thickness=2, gap=5,
                              show_dot=False)
        arms = arms_for(cfg, 100, 100)
        self.assertEqual(len(arms), 4)
        self.assertIn((85, 99.0, 95, 101.0), arms)
        for x1, y1, x2, y2 in arms:  # no arm covers the exact center
            self.assertFalse(x1 < 100 < x2 and y1 < 100 < y2)
        self.assertEqual(len(segments_for(cfg, 100, 100)), 4)

    def test_t_shape_has_no_top_arm(self):
        cfg = CrosshairConfig(shape="t", length=10, gap=5)
        self.assertEqual(len(arms_for(cfg, 50, 50)), 3)

    def test_dot_and_circle_have_no_arms(self):
        self.assertEqual(arms_for(CrosshairConfig(shape="dot"), 50, 50), [])
        self.assertEqual(segments_for(CrosshairConfig(shape="circle"), 50, 50), [])

    def test_mega_small_and_exact_pixel_center(self):
        cfg = CrosshairConfig(length=0, thickness=0.25, gap=0, dot_size=0.5,
                              circle_radius=1).validate()
        self.assertEqual((cfg.length, cfg.thickness, cfg.gap, cfg.dot_size),
                         (0, 0.25, 0, 0.5))
        self.assertEqual(pixel_center(431, 431), (215.5, 215.5))
        arms = arms_for(CrosshairConfig(shape="cross", length=2.25,
                                        thickness=0.5, gap=1),
                        215.5, 215.5)
        xs = [x for arm in arms for x in (arm[0], arm[2])]
        ys = [y for arm in arms for y in (arm[1], arm[3])]
        self.assertAlmostEqual((min(xs) + max(xs)) / 2, 215.5)
        self.assertAlmostEqual((min(ys) + max(ys)) / 2, 215.5)

    def test_new_shapes_are_bbox_centered(self):
        for shape in ("diamond", "square", "star", "heart"):
            pts = outline_points(CrosshairConfig(shape=shape, circle_radius=15),
                                 100.5, 80.5)
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            self.assertAlmostEqual((min(xs) + max(xs)) / 2, 100.5, places=6)
            self.assertAlmostEqual((min(ys) + max(ys)) / 2, 80.5, places=6)
        for shape in ("brackets", "chevron"):
            segs = shape_segments(CrosshairConfig(shape=shape), 50.5, 50.5)
            xs = [v for seg in segs for v in (seg[0], seg[2])]
            ys = [v for seg in segs for v in (seg[1], seg[3])]
            self.assertAlmostEqual((min(xs) + max(xs)) / 2, 50.5)
            self.assertAlmostEqual((min(ys) + max(ys)) / 2, 50.5)


class LibraryTests(unittest.TestCase):
    def test_library_is_big_and_balanced(self):
        self.assertGreaterEqual(len(LIBRARY), 72)
        games = {p.game for p in LIBRARY}
        self.assertEqual(games, {"Fortnite Pro", "Ranked", "Fun"})
        for game in games:
            self.assertGreaterEqual(
                len([p for p in LIBRARY if p.game == game]), 24)
        ids = [p.id for p in LIBRARY]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_preset_is_valid_and_distinct(self):
        seen = set()
        for preset in LIBRARY:
            cfg = CrosshairConfig.from_dict(preset.config.to_dict())
            self.assertIn(cfg.shape, SHAPES)
            key = (cfg.color, cfg.shape, cfg.length, cfg.thickness, cfg.gap)
            self.assertNotIn(key, seen, preset.id)
            seen.add(key)

    def test_search_and_filters(self):
        self.assertTrue(all(p.game == "Fortnite Pro" for p in search(game="Fortnite Pro")))
        self.assertEqual([p.name for p in search("bugha")], ["Bugha"])
        self.assertTrue(search("pro", category="Pro"))
        favs = search(only_favorites=True, favorites={"fn-bugha"})
        self.assertEqual([p.id for p in favs], ["fn-bugha"])
        self.assertEqual(search("no-such-pro-xyz"), [])


class CodeTests(unittest.TestCase):
    def setUp(self):
        self.cfg = CrosshairConfig(color="#00e5ff", shape="cross_dot",
                                   length=10, thickness=2, gap=4, dot_size=3)

    def test_share_code_roundtrip(self):
        name, cfg = from_share_code(to_share_code(self.cfg, "Mine"))
        self.assertEqual(name, "Mine")
        self.assertEqual(cfg.to_dict(), self.cfg.to_dict())

    def test_share_code_prefix_and_legacy(self):
        code = to_share_code(self.cfg, "Mine")
        self.assertTrue(code.startswith("FF1."))
        name, cfg = from_share_code("FC1." + code.split(".", 1)[1])
        self.assertEqual((name, cfg.to_dict()), ("Mine", self.cfg.to_dict()))

    def test_valorant_export_import_roundtrip(self):
        code = to_valorant_code(self.cfg)
        self.assertIn("0;P;c;8;u;00E5FFFF", code)
        back = from_valorant_code(code)
        self.assertEqual(back.color, "#00e5ff")
        self.assertTrue(back.has_dot)
        self.assertAlmostEqual(back.length, self.cfg.length, delta=3)

    def test_valorant_preset_color_code(self):
        cfg = from_valorant_code("0;P;c;5;h;0;0l;4;0o;2;0a;1;0f;0;1b;0")
        self.assertEqual(cfg.color, "#ffffff")
        self.assertFalse(cfg.outline)
        self.assertEqual(cfg.length, 10)

    def test_cs_commands_roundtrip(self):
        cmds = to_cs_commands(self.cfg)
        self.assertIn("cl_crosshaircolor 5", cmds)
        self.assertIn("cl_crosshaircolor_g 229", cmds)
        back = from_cs_commands(cmds)
        self.assertEqual(back.color, "#00e5ff")
        self.assertTrue(back.has_dot)

    def test_import_any_detects_format(self):
        self.assertEqual(import_any(to_share_code(self.cfg))[2],
                         "Free Fortnite Crosshair share code")
        self.assertEqual(import_any("0;P;c;4;0l;4;0o;2")[2],
                         "Valorant profile code")
        self.assertEqual(import_any("cl_crosshairsize 2; cl_crosshairgap -3")[2],
                         "CS2 console commands")
        with self.assertRaises(ValueError):
            import_any("hello there")

    def test_online_catalog_json(self):
        items = parse_catalog(
            '[{"name":"Tiny","code":"0;P;c;5;0l;1;0o;0;0t;0.5;1b;0"},'
            '{"name":"Cfg","config":{"shape":"heart","length":0}}]')
        self.assertEqual([name for name, _cfg in items], ["Tiny", "Cfg"])
        self.assertEqual(items[0][1].thickness, 0.5)
        self.assertEqual(items[1][1].shape, "heart")


class StorageTests(unittest.TestCase):
    def test_favorites_and_customs_persist(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            state = AppState()
            self.assertTrue(state.toggle_favorite("fn-bugha"))
            item = state.add_custom("My Beast", CrosshairConfig(color="#ff4fd8"))
            state.current = item.config
            state.current_name = item.name
            save_state(state, path)
            loaded = load_state(path)
            self.assertTrue(loaded.is_favorite("fn-bugha"))
            self.assertEqual(loaded.customs[0].name, "My Beast")
            self.assertEqual(loaded.current.color, "#ff4fd8")
            self.assertFalse(loaded.toggle_favorite("fn-bugha"))
            dup = loaded.duplicate_custom(item.id)
            self.assertIsNotNone(dup)
            self.assertTrue(loaded.delete_custom(item.id))
            self.assertEqual(len(loaded.customs), 1)

    def test_v1_file_migrates(self):
        state = AppState.from_dict({"color": "#ff0000", "shape": "cruz_punto",
                                    "length": 14})
        self.assertEqual(state.current.shape, "cross_dot")
        self.assertEqual(state.current.color, "#ff0000")


if __name__ == "__main__":
    unittest.main()
