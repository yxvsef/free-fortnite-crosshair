"""Free Fortnite Crosshair — pro gallery, designer and overlay.

Lobby-style desktop UI (tkinter, zero dependencies): deep indigo panels,
sky-blue + yellow accents, slanted buttons, rarity-colored cards and
small animations (hover lift, page slide-in, equipped toast, animated
header/sidebar). All drawn with plain shapes — no Epic Games assets,
fonts, logos or screenshots anywhere:
  * Gallery: 72 Fortnite pro-inspired + ranked/fun crosshairs,
    search, game/category filters, one-click apply, star favorites.
  * Designer: live preview on several backgrounds, shape / color /
    sliders / toggles, randomize, save your own designs.
  * My Crosshairs + Favorites: your saved library, duplicate / delete.
  * Import / Export: FF1 share codes (Valorant/CS2 codes convert too).
  * Overlay: transparent, always-on-top, click-through on Windows.
    F8 show/hide, F9 next favorite (global with optional pynput).

It only draws a crosshair on screen. It never reads game memory, uses
no player APIs, injects nothing and automates nothing. Check your
game's rules: some competitive titles ban external overlays.
"""

from __future__ import annotations

import random
import sys
import tkinter as tk
import webbrowser
from tkinter import colorchooser

from .codes import import_any, to_cs_commands, to_share_code, to_valorant_code
from .config import (PALETTE, SHAPES, CrosshairConfig, arms_for, arrow_triangles,
                     outline_points, petal_centers, pixel_center, segments_for,
                     shape_segments)
from .online import fetch_catalog
from .library import CATEGORIES, GAMES, LIBRARY, Preset, search
from .storage import AppState, load_state, save_state

# --------------------------------------------------------------------- theme
# Lobby-inspired palette (generic colors only, no game assets)
BG = "#10142e"          # deep indigo
SIDEBAR = "#171d42"
CARD = "#1e2652"
CARD_HOVER = "#3a4aa8"
BORDER = "#39448a"
TEXT = "#ffffff"
MUTED = "#a9b4e8"
ACCENT = "#00d0ff"      # sky blue
ACCENT_DARK = "#123a6e"
YELLOW = "#ffe600"      # big CTA yellow
YELLOW_HOVER = "#fff35c"
PURPLE = "#9d4dff"
PINK = "#ff4ecd"
TRANSPARENT = "#010203"
FONT = "Segoe UI"
DISPLAY = "Arial Black"  # chunky display fallback, not a game font
# Rarity-style card colors by category
RARITY = {"Pro": "#ffb800", "Neon": "#b15cff", "Tactical": "#2ea8ff",
          "Fun": "#3ddc5a", "Minimal": "#9aa3b2"}

SHAPE_LABELS = {
    "cross": "Cross", "cross_dot": "Cross + Dot", "dot": "Dot",
    "circle": "Ring + Dot", "cross_circle": "Cross + Ring",
    "x": "X", "t": "T-Style", "diamond": "Diamond", "square": "Square",
    "brackets": "Brackets", "chevron": "Chevron", "arrows": "Arrows",
    "heart": "Heart", "star": "Star", "flower": "Flower", "smiley": "Smiley",
}


def draw_crosshair(canvas: tk.Canvas, cfg: CrosshairConfig,
                   cx: float, cy: float, scale: float = 1.0) -> None:
    """Draw cfg with its mathematical center exactly at (cx, cy)."""
    cfg = cfg.validate()

    def one_pass(color: str, grow: float) -> None:
        width = max(0.25, cfg.thickness * scale + 2 * grow)
        for x1, y1, x2, y2 in arms_for(cfg, cx, cy, scale):
            canvas.create_rectangle(x1 - grow, y1 - grow, x2 + grow, y2 + grow,
                                    fill=color, outline=color)
        if cfg.shape == "x":
            for x1, y1, x2, y2 in segments_for(cfg, cx, cy, scale):
                canvas.create_line(x1, y1, x2, y2, fill=color, width=width,
                                   capstyle=tk.PROJECTING)
        for x1, y1, x2, y2 in shape_segments(cfg, cx, cy, scale):
            canvas.create_line(x1, y1, x2, y2, fill=color, width=width,
                               capstyle=tk.PROJECTING)
        if cfg.shape == "arrows":
            for pts in arrow_triangles(cfg, cx, cy, scale):
                flat = [v for point in pts for v in point]
                canvas.create_polygon(flat, fill=color, outline=color,
                                      width=max(0.25, 2 * grow))
        if cfg.shape in ("diamond", "square", "star", "heart"):
            pts = outline_points(cfg, cx, cy, scale, grow)
            flat = [v for point in pts for v in point]
            filled = cfg.shape in ("star", "heart")
            canvas.create_polygon(flat, outline=color,
                                  fill=color if filled else "", width=width)
        if cfg.shape == "flower":
            r = max(1.0, cfg.circle_radius * scale * 0.42 + grow)
            for x, y in petal_centers(cfg, cx, cy, scale):
                canvas.create_oval(x - r, y - r, x + r, y + r,
                                   outline=color, fill="", width=width)
        if cfg.has_circle and cfg.shape not in ("diamond", "square", "star", "heart", "flower"):
            r = cfg.circle_radius * scale
            canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=color,
                               width=width)
        if cfg.shape == "smiley":
            r = cfg.circle_radius * scale
            eye_r = max(1.0, cfg.dot_size * scale * 0.55 + grow)
            for ex in (cx - r * 0.38, cx + r * 0.38):
                ey = cy - r * 0.28
                canvas.create_oval(ex - eye_r, ey - eye_r, ex + eye_r, ey + eye_r,
                                   fill=color, outline=color)
            canvas.create_arc(cx - r * 0.58, cy - r * 0.42,
                              cx + r * 0.58, cy + r * 0.72,
                              start=205, extent=130, style=tk.ARC,
                              outline=color, width=width)
        if cfg.has_dot:
            r = max(0.25, cfg.dot_size * scale / 2 + grow)
            canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                               fill=color, outline=color)

    if cfg.outline and cfg.outline_thickness > 0:
        one_pass("#000000", cfg.outline_thickness * scale)
    one_pass(cfg.color, 0)


def _click_through(window: tk.Toplevel) -> None:
    if sys.platform != "win32":
        return
    try:
        import ctypes
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
        ctypes.windll.user32.SetWindowLongW(hwnd, -20, style | 0x80000 | 0x20 | 0x80)
    except Exception:
        pass


class ScrollFrame(tk.Frame):
    """Vertically scrollable frame with mouse-wheel support."""

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        bar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview,
                           bg=CARD, troughcolor=BG, activebackground=BORDER,
                           highlightthickness=0, bd=0)
        self.inner = tk.Frame(self.canvas, bg=BG)
        self._win = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")
        self.inner.bind("<Configure>", lambda _e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(
            self._win, width=e.width))
        self.canvas.bind_all("<MouseWheel>", self._wheel)
        self.canvas.bind_all("<Button-4>", self._wheel)
        self.canvas.bind_all("<Button-5>", self._wheel)

    def _wheel(self, event):
        if not self.winfo_ismapped():
            return
        delta = -1 if getattr(event, "delta", 0) > 0 or event.num == 4 else 1
        self.canvas.yview_scroll(delta, "units")

    def clear(self):
        for child in self.inner.winfo_children():
            child.destroy()
        self.canvas.yview_moveto(0)


class SlantButton(tk.Canvas):
    """Slanted lobby-style button with hover/press animation.

    Drop-in for tk.Button for the calls this app makes:
    configure(text=/bg=/fg=), pack/grid, command callback.
    """

    def __init__(self, parent, text, command, primary=False, small=False, **kw):
        self._text = text
        self._command = command
        self._primary = primary
        self._small = small
        self._bg = YELLOW if primary else "#2c3878"
        self._fg = "#1a1400" if primary else TEXT
        self._hover = 0.0      # 0..1 animation progress
        self._pressed = False
        self._anim_job = None
        height = 28 if small else 38
        width = max(64, 26 + len(text) * (7 if small else 8))
        try:
            parent_bg = parent.cget("bg")
        except Exception:
            parent_bg = BG
        super().__init__(parent, width=width, height=height, bg=parent_bg,
                         highlightthickness=0, cursor="hand2", **kw)
        self.bind("<Configure>", lambda _e: self._draw())
        self.bind("<Enter>", lambda _e: self._animate(1.0))
        self.bind("<Leave>", lambda _e: (setattr(self, "_pressed", False),
                                         self._animate(0.0)))
        self.bind("<ButtonPress-1>", lambda _e: (setattr(self, "_pressed", True),
                                                 self._draw()))
        self.bind("<ButtonRelease-1>", self._release)
        self._draw()

    def _release(self, _e):
        was = self._pressed
        self._pressed = False
        self._draw()
        if was and self._command:
            self._command()

    def _animate(self, target):
        if self._anim_job:
            self.after_cancel(self._anim_job)
        def step():
            self._hover += (target - self._hover) * 0.45
            if abs(target - self._hover) < 0.03:
                self._hover = target
            self._draw()
            if self._hover != target:
                self._anim_job = self.after(16, step)
        step()

    def _draw(self):
        w = max(self.winfo_width(), int(self.cget("width")))
        h = max(self.winfo_height(), int(self.cget("height")))
        if w <= 1 or h <= 1:
            return
        self.delete("all")
        skew = 9
        lift = 2 * self._hover - (2 if self._pressed else 0)
        bg = self._bg
        if self._hover > 0.05:
            bg = YELLOW_HOVER if self._bg == YELLOW else CARD_HOVER
        pts = [skew, 2 - lift, w - 2, 2 - lift, w - skew - 2, h - 3 - lift,
               2, h - 3 - lift]
        if self._hover > 0.05:  # glow outline
            self.create_polygon([skew - 2, 0, w, 0, w - skew, h - 1, 0, h - 1],
                                outline=ACCENT, fill="", width=2)
        self.create_polygon(pts, fill=bg, outline="")
        self.create_text(w / 2, h / 2 - lift, text=self._text.upper(),
                         fill=self._fg,
                         font=(FONT, 9 if self._small else 10, "bold italic"))

    def configure(self, cnf=None, **kw):
        changed = False
        for key in ("text", "bg", "fg"):
            if key in kw:
                setattr(self, "_" + key, kw.pop(key))
                changed = True
        for key in ("activebackground", "activeforeground"):
            kw.pop(key, None)
        if kw or cnf:
            super().configure(cnf, **kw)
        if changed:
            self._draw()
    config = configure


def btn(parent, text, command, primary=False, small=False, **kw):
    return SlantButton(parent, text, command, primary=primary, small=small, **kw)


def label(parent, text, size=10, color=TEXT, bold=False, **kw):
    return tk.Label(parent, text=text, bg=kw.pop("bg", BG), fg=color,
                    font=(FONT, size, "bold" if bold else "normal"),
                    anchor="w", **kw)


class FreeFortniteCrosshairApp:
    def __init__(self, root: tk.Tk, state: AppState | None = None):
        self.root = root
        self.state = state or load_state()
        self.cfg: CrosshairConfig = self.state.current
        self.visible = True
        self._syncing = False
        self._game_filter = "All"
        self._cat_filter = "All"
        self._preview_bg = self.state.settings.get("preview_background", "dark")

        root.title("Free Fortnite Crosshair — Pro Gallery & Designer")
        root.geometry("1180x760")
        root.minsize(1020, 640)
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.close)

        self._build_overlay()
        self._build_shell()
        self._build_gallery()
        self._build_designer()
        self._build_library_pages()
        self._build_import()
        self._build_settings()
        self._bind_keys()
        self._start_global_hotkeys()
        self.show_page("gallery")
        self.refresh_all()
        self._animate_fx()
        self.set_status(f"Applied: {self.state.current_name}  ·  F8 overlay · F9 next favorite")

    # ---------------------------------------------------------------- shell
    def _build_shell(self):
        side = tk.Frame(self.root, bg=SIDEBAR, width=212)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        logo = tk.Canvas(side, width=180, height=64, bg=SIDEBAR, highlightthickness=0)
        logo.pack(padx=16, pady=(18, 4), anchor="w")
        draw_crosshair(logo, CrosshairConfig(color=ACCENT, shape="cross_dot",
                                             length=13, thickness=3, gap=5,
                                             dot_size=4), 22, 24)
        logo.create_text(46, 16, text="FREE FORTNITE", anchor="w", fill=TEXT,
                         font=(FONT, 12, "bold"))
        logo.create_text(46, 38, text="CROSSHAIR", anchor="w", fill=YELLOW,
                         font=(DISPLAY, 13))
        logo.create_polygon([46, 54, 172, 54, 164, 60, 46, 60], fill=PINK, outline="")
        label(side, "Pro gallery · Designer · Overlay", 8, MUTED, bg=SIDEBAR).pack(
            padx=18, anchor="w", pady=(0, 18))

        self._nav: dict[str, tk.Button] = {}
        for key, text in [("gallery", "▦   Gallery"), ("designer", "✎   Designer"),
                          ("favorites", "★   Favorites"),
                          ("mine", "♥   My Crosshairs"),
                          ("import", "⇄   Import / Export"),
                          ("settings", "⚙   Overlay & Settings")]:
            b = tk.Button(side, text=text, anchor="w", cursor="hand2",
                          font=(FONT, 11, "bold italic"), bg=SIDEBAR, fg=MUTED, relief="flat",
                          bd=0, padx=18, pady=10, activebackground=CARD,
                          activeforeground=TEXT, highlightthickness=0,
                          command=lambda k=key: self.show_page(k))
            b.pack(fill="x", padx=8, pady=1)
            self._nav[key] = b

        tk.Frame(side, bg=BORDER, height=1).pack(fill="x", padx=16, pady=16)
        self.overlay_btn = btn(side, "●  Overlay ON  (F8)", self.toggle_overlay,
                               primary=True)
        self.overlay_btn.pack(fill="x", padx=16)
        label(side, "Pro styles are approximate\nrecreations. Not affiliated\nwith Epic Games, players\nor teams. No game assets.",
              8, MUTED, bg=SIDEBAR, justify="left").pack(padx=18, pady=16, anchor="w")
        self._side_fx = tk.Canvas(side, width=196, height=150, bg=SIDEBAR,
                                  highlightthickness=0)
        self._side_fx.pack(side="bottom", padx=8, pady=10)
        self._fx_tick = 0
        self._particles = [(random.uniform(4, 192), random.uniform(0, 150),
                            random.uniform(0.4, 1.4),
                            random.choice([ACCENT, PURPLE, PINK, YELLOW]))
                           for _ in range(26)]

        main = tk.Frame(self.root, bg=BG)
        main.pack(side="left", fill="both", expand=True)
        self._header_bar = tk.Canvas(main, height=7, bg=BG, highlightthickness=0)
        self._header_bar.pack(fill="x")
        self._header_bar.bind("<Configure>", lambda _e: self._draw_header())
        top = tk.Frame(main, bg=BG)
        top.pack(fill="x", padx=22, pady=(16, 6))
        self.page_title = tk.Label(top, text="GALLERY", bg=BG, fg=TEXT,
                                   font=(DISPLAY, 19), anchor="w")
        self.page_title.pack(side="left")
        self.current_label = label(top, "", 10, YELLOW, bold=True)
        self.current_label.pack(side="right")
        self.status = label(main, "", 9, MUTED)
        self.status.pack(fill="x", padx=22, pady=(0, 4))
        self.pages: dict[str, tk.Frame] = {}
        self.content = tk.Frame(main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=22, pady=(0, 16))

    def _page(self, key, title):
        frame = tk.Frame(self.content, bg=BG)
        self.pages[key] = (frame, title)
        return frame

    def show_page(self, key):
        for frame, _ in self.pages.values():
            frame.pack_forget()
        frame, title = self.pages[key]
        frame.pack(fill="both", expand=True)
        self.page_title.configure(text=title.upper())
        for name, button in self._nav.items():
            active = name == key
            button.configure(bg=YELLOW if active else SIDEBAR,
                             fg="#1a1400" if active else MUTED)
        self._slide_title()
        if key == "favorites":
            self._render_favorites()
        elif key == "mine":
            self._render_mine()
        elif key == "import":
            self._refresh_exports()

    def set_status(self, text):
        self.status.configure(text=text)
        self.current_label.configure(text=f"● {self.state.current_name}")

    # ------------------------------------------------------------ animation
    def _animations_on(self):
        return bool(self.state.settings.get("animations", True))

    def _draw_header(self):
        c = self._header_bar
        w = c.winfo_width()
        if w <= 1:
            return
        c.delete("all")
        colors = [ACCENT, PURPLE, PINK, YELLOW, ACCENT]
        shift = (self._fx_tick // 2) % 60 if self._animations_on() else 0
        seg = max(1, w // 24)
        for i in range(25):
            col = colors[(i + shift // 15) % len(colors)]
            x = i * seg - shift % seg
            c.create_polygon([x, 7, x + 10, 0, x + seg + 10, 0, x + seg, 7],
                             fill=col, outline="")

    def _animate_fx(self):
        if not self._animations_on():
            return
        self._fx_tick += 1
        self._draw_header()
        c = getattr(self, "_side_fx", None)
        if c is not None and c.winfo_ismapped():
            c.delete("all")
            # pulsing storm-style ring (generic circle, drawn here)
            r = 34 + 5 * ((self._fx_tick % 40) / 40)
            c.create_oval(98 - r, 78 - r, 98 + r, 78 + r, outline=PURPLE, width=2)
            c.create_oval(98 - r * 0.62, 78 - r * 0.62, 98 + r * 0.62,
                          78 + r * 0.62, outline=ACCENT, width=1)
            draw_crosshair(c, self.cfg, 98, 78, scale=0.9)
            moved = []
            for x, y, speed, col in self._particles:
                y -= speed
                if y < -4:
                    y, x = 154, random.uniform(4, 192)
                moved.append((x, y, speed, col))
                c.create_oval(x, y, x + 3, y + 3, fill=col, outline="")
            self._particles = moved
        self.root.after(50, self._animate_fx)

    def _slide_title(self):
        if not self._animations_on():
            return
        steps = [46, 30, 18, 9, 3, 0]
        def go(i=0):
            if i < len(steps):
                self.page_title.pack_configure(padx=(steps[i], 0))
                self.root.after(22, go, i + 1)
        go()

    def _toast(self, text):
        if not self._animations_on():
            return
        old = getattr(self, "_toast_widget", None)
        if old is not None:
            old.destroy()
        toast = tk.Label(self.root, text=text.upper(), bg=YELLOW, fg="#1a1400",
                         font=(FONT, 12, "bold italic"), padx=22, pady=9)
        self._toast_widget = toast
        def place(y):
            toast.place(relx=0.58, rely=1.0, y=y, anchor="s")
        def go(i=0):
            ys = [-6, -26, -44, -56, -62]
            if i < len(ys):
                place(ys[i])
                self.root.after(24, go, i + 1)
            else:
                self.root.after(1700, lambda: toast.destroy()
                                if toast.winfo_exists() else None)
        go()

    # -------------------------------------------------------------- gallery
    def _build_gallery(self):
        page = self._page("gallery", "Gallery — Fortnite pros, ranked & fun")
        bar = tk.Frame(page, bg=BG)
        bar.pack(fill="x", pady=(2, 8))
        self.search_var = tk.StringVar()
        entry = tk.Entry(bar, textvariable=self.search_var, bg=CARD, fg=TEXT,
                         insertbackground=TEXT, relief="flat", font=(FONT, 11),
                         highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=ACCENT)
        entry.configure(width=36)
        entry.pack(side="left", ipady=6, ipadx=8)
        entry.insert(0, "")
        label(bar, "  Search pro, game or style…", 9, MUTED).pack(side="left")
        self.search_var.trace_add("write", lambda *_: self._debounce_gallery())

        chips = tk.Frame(page, bg=BG)
        chips.pack(fill="x", pady=(0, 6))
        self._game_chips = {}
        for game in GAMES:
            b = btn(chips, game, lambda g=game: self._set_filter("game", g), small=True)
            b.pack(side="left", padx=(0, 6))
            self._game_chips[game] = b
        tk.Frame(chips, bg=BORDER, width=1).pack(side="left", fill="y", padx=6)
        self._cat_chips = {}
        for cat in CATEGORIES:
            b = btn(chips, cat, lambda c=cat: self._set_filter("cat", c), small=True)
            b.pack(side="left", padx=(0, 6))
            self._cat_chips[cat] = b
        self.gallery_count = label(chips, "", 9, MUTED)
        self.gallery_count.pack(side="right")

        self.gallery_scroll = ScrollFrame(page)
        self.gallery_scroll.pack(fill="both", expand=True)

    def _debounce_gallery(self):
        if getattr(self, "_search_job", None):
            self.root.after_cancel(self._search_job)
        self._search_job = self.root.after(220, self._render_gallery)

    def _set_filter(self, kind, value):
        if kind == "game":
            self._game_filter = value
        else:
            self._cat_filter = value
        self._render_gallery()

    def _paint_chips(self):
        for name, b in self._game_chips.items():
            on = name == self._game_filter
            b.configure(bg=YELLOW if on else CARD, fg="#1a1400" if on else TEXT)
        for name, b in self._cat_chips.items():
            on = name == self._cat_filter
            b.configure(bg=YELLOW if on else CARD, fg="#1a1400" if on else TEXT)

    def _render_gallery(self):
        self._paint_chips()
        presets = search(self.search_var.get(), self._game_filter, self._cat_filter)
        self.gallery_count.configure(text=f"{len(presets)} crosshairs")
        self._render_grid(self.gallery_scroll, [
            {"id": p.id, "name": p.name, "cfg": p.config,
             "meta": f"{p.game} · {p.category}" + (" · pro-inspired" if p.category == "Pro" else ""),
             "blurb": p.blurb} for p in presets])

    def _render_grid(self, scroll: ScrollFrame, items: list[dict], mine=False):
        scroll.clear()
        if not items:
            label(scroll.inner, "Nothing here yet. Star a crosshair in the Gallery "
                                "or save your own in the Designer.", 11, MUTED).pack(
                padx=8, pady=24, anchor="w")
            return
        cols = 4
        for i, item in enumerate(items):
            card = self._card(scroll.inner, item, mine=mine, index=i)
            card.grid(row=i // cols, column=i % cols, padx=6, pady=6, sticky="nsew")
        for c in range(cols):
            scroll.inner.columnconfigure(c, weight=1, uniform="cards")

    def _card(self, parent, item, mine=False, index=0):
        cfg: CrosshairConfig = item["cfg"]
        _parts = [x.strip() for x in item["meta"].split("·")]
        category = _parts[1] if len(_parts) > 1 else _parts[0]
        rarity = RARITY.get(category, cfg.color)
        card = tk.Frame(parent, bg=CARD, highlightthickness=2,
                        highlightbackground=BORDER)
        tk.Frame(card, bg=rarity, height=5).pack(fill="x")
        preview = tk.Canvas(card, width=197, height=105, bg="#141a3d",
                            highlightthickness=0, cursor="hand2")
        preview.pack(padx=8, pady=(8, 4))
        # subtle backdrop: dot grid + diagonal sheen (original, drawn here)
        def draw_preview(scale=1.8):
            preview.delete("all")
            for x in range(12, 197, 24):
                for y in range(12, 105, 24):
                    preview.create_oval(x, y, x + 2, y + 2, fill="#26306b", outline="")
            preview.create_line(0, 105, 120, 0, fill="#1b2350", width=18)
            _cx, _cy = pixel_center(197, 105)
            draw_crosshair(preview, cfg, _cx, _cy, scale=scale)
        draw_preview()
        preview.bind("<Button-1>", lambda _e: self.apply(item["name"], cfg))
        def hover(on):
            card.configure(highlightbackground=rarity if on else BORDER,
                           bg=CARD_HOVER if on else CARD)
            if self._animations_on():
                draw_preview(2.05 if on else 1.8)
        for widget in (card, preview):
            widget.bind("<Enter>", lambda _e: hover(True), add="+")
            widget.bind("<Leave>", lambda _e: hover(False), add="+")

        row = tk.Frame(card, bg=CARD)
        row.pack(fill="x", padx=10)
        label(row, item["name"], 11, TEXT, bold=True, bg=CARD).pack(side="left")
        fav = self.state.is_favorite(item["id"])
        star = tk.Button(row, text="★" if fav else "☆", cursor="hand2",
                         font=(FONT, 14), bg=CARD, relief="flat", bd=0,
                         fg="#ffd600" if fav else MUTED,
                         activebackground=CARD, activeforeground="#ffd600", highlightthickness=0,
                         command=lambda: self.toggle_favorite(item["id"]))
        star.pack(side="right")
        label(card, item["meta"].upper(), 8, rarity, bold=True, bg=CARD).pack(padx=10, anchor="w")
        if item.get("blurb"):
            label(card, item["blurb"], 8, MUTED, bg=CARD).pack(padx=10, anchor="w")
        actions = tk.Frame(card, bg=CARD)
        actions.pack(fill="x", padx=8, pady=8)
        btn(actions, "Apply", lambda: self.apply(item["name"], cfg),
            primary=True, small=True).pack(side="left", padx=(0, 6))
        btn(actions, "Edit", lambda: self.edit(item["name"], cfg),
            small=True).pack(side="left", padx=(0, 6))
        if mine:
            btn(actions, "Duplicate", lambda: self._duplicate(item["id"]),
                small=True).pack(side="left", padx=(0, 6))
            btn(actions, "Delete", lambda: self._delete(item["id"]),
                small=True).pack(side="left")
        return card

    # ------------------------------------------------------------- designer
    def _build_designer(self):
        page = self._page("designer", "Designer — create your own")
        left = tk.Frame(page, bg=BG)
        left.pack(side="left", fill="y", padx=(0, 18))
        self.preview = tk.Canvas(left, width=431, height=431, bg="#141a3d",
                                 highlightthickness=1, highlightbackground=BORDER)
        self.preview.pack()
        row = tk.Frame(left, bg=BG)
        row.pack(fill="x", pady=8)
        btn(row, "Background: dark", self._cycle_bg, small=True).pack(side="left")
        self._bg_btn = row.winfo_children()[-1]
        btn(row, "🎲 Randomize", self._randomize, small=True).pack(side="left", padx=6)
        btn(row, "Reset", lambda: self.edit("Custom", CrosshairConfig()),
            small=True).pack(side="left")
        btn(row, "Micro", self._micro, small=True).pack(side="left", padx=6)
        self.preview_zoom = tk.DoubleVar(value=3.0)
        label(left, "Center locked to the middle pixel · preview zoom below.", 9, MUTED).pack(
            anchor="w", pady=4)
        tk.Scale(left, from_=0.5, to=4, resolution=0.25, orient="horizontal",
                 variable=self.preview_zoom, showvalue=True, label="Preview zoom",
                 bg=BG, fg=TEXT, troughcolor=CARD, activebackground=ACCENT,
                 highlightthickness=0, bd=0, sliderrelief="flat",
                 command=lambda _v: self._draw_preview()).pack(fill="x")
        save_row = tk.Frame(left, bg=BG)
        save_row.pack(fill="x", pady=(10, 0))
        self.save_name = tk.StringVar(value="My crosshair")
        tk.Entry(save_row, textvariable=self.save_name, bg=CARD, fg=TEXT,
                 insertbackground=TEXT, relief="flat", font=(FONT, 11),
                 highlightthickness=1, highlightbackground=BORDER).pack(
            side="left", ipady=5, ipadx=6, fill="x", expand=True)
        btn(save_row, "♥ Save as mine", self._save_mine, primary=True).pack(
            side="left", padx=(8, 0))
        btn(left, "Copy share code", lambda: self._copy(
            to_share_code(self.cfg, self.state.current_name), "Share code copied"),
            small=True).pack(anchor="w", pady=8)

        right = ScrollFrame(page)
        right.pack(side="left", fill="both", expand=True)
        body = right.inner
        label(body, "SHAPE", 9, MUTED, bold=True).pack(anchor="w", pady=(2, 6))
        shapes = tk.Frame(body, bg=BG)
        shapes.pack(fill="x")
        self._shape_btns = {}
        for i, shape in enumerate(SHAPES):
            b = btn(shapes, SHAPE_LABELS[shape],
                    lambda s=shape: self._set_shape(s), small=True)
            b.grid(row=i // 4, column=i % 4, padx=3, pady=3, sticky="ew")
            self._shape_btns[shape] = b
        for c in range(4):
            shapes.columnconfigure(c, weight=1)

        label(body, "COLOR", 9, MUTED, bold=True).pack(anchor="w", pady=(14, 6))
        swatches = tk.Frame(body, bg=BG)
        swatches.pack(fill="x")
        for i, color in enumerate(PALETTE):
            b = tk.Button(swatches, bg=color, width=3, height=1, relief="flat",
                          bd=0, cursor="hand2", activebackground=color,
                          highlightthickness=1, highlightbackground=BORDER,
                          command=lambda c=color: self._set_color(c))
            b.grid(row=i//6, column=i%6, padx=2, pady=2, sticky="ew")
        self.color_btn = btn(swatches, "Custom…", self._pick_color, small=True)
        self.color_btn.grid(row=0, column=6, rowspan=2, padx=(8, 0), sticky="ns")
        for c in range(6):
            swatches.columnconfigure(c, weight=1)

        label(body, "SIZE & SPACING", 9, MUTED, bold=True).pack(anchor="w", pady=(16, 4))
        self._sliders: dict[str, tuple[tk.DoubleVar, tk.Label]] = {}
        for key, text, low, high in [
                ("length", "Arm length", 0, 48), ("thickness", "Thickness", 0.25, 10),
                ("gap", "Center gap", 0, 32), ("dot_size", "Dot size", 0.5, 16),
                ("circle_radius", "Ring / shape radius", 1, 56),
                ("outline_thickness", "Outline thickness", 0, 4)]:
            row = tk.Frame(body, bg=BG)
            row.pack(fill="x", pady=2)
            label(row, text, 10, TEXT).pack(side="left")
            value = label(row, "", 10, ACCENT, bold=True)
            value.pack(side="right")
            var = tk.DoubleVar(value=float(getattr(self.cfg, key)))
            scale = tk.Scale(body, from_=low, to=high, resolution=0.25, orient="horizontal",
                             variable=var, showvalue=False, bg="#2a364d", fg=TEXT, sliderlength=20, width=12,
                             troughcolor=CARD, activebackground=ACCENT,
                             highlightthickness=0, bd=0, sliderrelief="flat",
                             command=lambda _v, k=key: self._on_slider(k))
            scale.pack(fill="x")
            self._sliders[key] = (var, value)

        label(body, "OPTIONS", 9, MUTED, bold=True).pack(anchor="w", pady=(14, 6))
        self._toggles: dict[str, tk.BooleanVar] = {}
        for key, text in [("show_dot", "Center dot"), ("show_circle", "Ring"),
                          ("outline", "Dark outline")]:
            var = tk.BooleanVar(value=getattr(self.cfg, key))
            tk.Checkbutton(body, text=text, variable=var, bg=BG, fg=TEXT,
                           selectcolor=CARD, activebackground=BG,
                           activeforeground=TEXT, font=(FONT, 10), bd=0,
                           highlightthickness=0,
                           command=lambda k=key: self._on_toggle(k)).pack(anchor="w")
            self._toggles[key] = var
        row = tk.Frame(body, bg=BG)
        row.pack(fill="x", pady=(10, 2))
        label(row, "Opacity", 10, TEXT).pack(side="left")
        self.opacity_value = label(row, "", 10, ACCENT, bold=True)
        self.opacity_value.pack(side="right")
        self.opacity_var = tk.IntVar(value=int(self.cfg.opacity * 100))
        tk.Scale(body, from_=20, to=100, orient="horizontal",
                 variable=self.opacity_var, showvalue=False, bg="#2a364d", fg=TEXT, sliderlength=20, width=12,
                 troughcolor=CARD, activebackground=ACCENT, highlightthickness=0,
                 bd=0, sliderrelief="flat",
                 command=lambda _v: self._on_opacity()).pack(fill="x")

    def _draw_preview(self):
        c = self.preview
        c.delete("all")
        bg = {"dark": "#141a3d", "light": "#e8edf5", "map": "#2e4634",
              "checker": "#1a1f2b"}[self._preview_bg]
        c.configure(bg=bg)
        if self._preview_bg == "checker":
            for x in range(0, 431, 43):
                for y in range(0, 431, 43):
                    if (x // 43 + y // 43) % 2:
                        c.create_rectangle(x, y, x + 43, y + 43,
                                           fill="#232b3d", outline="")
        elif self._preview_bg == "map":
            for i, col in enumerate(("#3a5a42", "#27402f", "#466b4e", "#1f3527")):
                c.create_rectangle(i * 130 - 40, 300 - i * 55, i * 130 + 190, 431,
                                   fill=col, outline="")
            c.create_oval(320, 40, 400, 120, fill="#c9d6a3", outline="")
        else:
            dot = "#26306b" if self._preview_bg == "dark" else "#c3ccd9"
            for x in range(21, 431, 42):
                for y in range(21, 431, 42):
                    c.create_oval(x, y, x + 3, y + 3, fill=dot, outline="")
        cx, cy = pixel_center(431, 431)
        guide = "#5563b8" if self._preview_bg != "light" else "#aeb9ca"
        c.create_line(cx, 0, cx, 431, fill=guide, dash=(3, 5))
        c.create_line(0, cy, 431, cy, fill=guide, dash=(3, 5))
        draw_crosshair(c, self.cfg, cx, cy, scale=float(self.preview_zoom.get()))
        c.create_text(14, 415, anchor="w", fill=MUTED, font=(FONT, 9),
                      text=f"{self.state.current_name} · {self.cfg.color} · "
                           f"{SHAPE_LABELS[self.cfg.shape]}")

    def _cycle_bg(self):
        order = ["dark", "light", "map", "checker"]
        self._preview_bg = order[(order.index(self._preview_bg) + 1) % len(order)]
        self.state.settings["preview_background"] = self._preview_bg
        self._bg_btn.configure(text=f"Background: {self._preview_bg}")
        self._persist()
        self._draw_preview()

    def _sync_designer(self):
        self._syncing = True
        try:
            for key, (var, value) in self._sliders.items():
                var.set(getattr(self.cfg, key))
                value.configure(text=f"{float(getattr(self.cfg, key)):g}")
            for key, var in self._toggles.items():
                var.set(getattr(self.cfg, key))
            self.opacity_var.set(int(self.cfg.opacity * 100))
            self.opacity_value.configure(text=f"{int(self.cfg.opacity * 100)}%")
            for shape, b in self._shape_btns.items():
                on = shape == self.cfg.shape
                b.configure(bg=YELLOW if on else CARD,
                            fg="#1a1400" if on else TEXT)
            self.color_btn.configure(text=f"Custom {self.cfg.color}")
            self._bg_btn.configure(text=f"Background: {self._preview_bg}")
        finally:
            self._syncing = False
        self._draw_preview()

    def _changed(self, name=None):
        if name:
            self.state.current_name = name
        self.cfg.validate()
        self.state.current = self.cfg
        self._persist()
        self._draw_overlay()
        self._sync_designer()
        self.set_status(f"Applied: {self.state.current_name}")

    def _set_shape(self, shape):
        self.cfg.shape = shape
        if shape in ("cross_dot", "dot", "circle", "diamond", "square", "brackets", "chevron", "arrows", "flower"):
            self.cfg.show_dot = True
        if shape in ("circle", "cross_circle"):
            self.cfg.show_circle = True
        self._changed("Custom")

    def _set_color(self, color):
        self.cfg.color = color
        self._changed("Custom")

    def _pick_color(self):
        _rgb, hex_color = colorchooser.askcolor(color=self.cfg.color,
                                                title="Crosshair color",
                                                parent=self.root)
        if hex_color:
            self._set_color(hex_color)

    def _on_slider(self, key):
        if self._syncing:
            return
        setattr(self.cfg, key, float(self._sliders[key][0].get()))
        self._changed("Custom")

    def _on_toggle(self, key):
        if self._syncing:
            return
        setattr(self.cfg, key, bool(self._toggles[key].get()))
        self._changed("Custom")

    def _on_opacity(self):
        if self._syncing:
            return
        self.cfg.opacity = self.opacity_var.get() / 100
        self._changed("Custom")

    def _randomize(self):
        self.cfg = CrosshairConfig(
            color=random.choice(PALETTE), shape=random.choice(SHAPES),
            length=random.choice([0, 2, 4, 6, 8, 10, 14, 18, 22]),
            thickness=random.choice([0.5, 1, 1.5, 2, 3, 4]),
            gap=random.choice([0, 1, 2, 4, 6, 9, 12]),
            dot_size=random.choice([1, 2, 3, 4, 6]),
            circle_radius=random.randint(6, 30),
            show_dot=random.random() < 0.6, show_circle=random.random() < 0.3,
            outline=True).validate()
        self._changed("Random")

    def _micro(self):
        self.cfg = self.cfg.copy(length=2, thickness=0.5, gap=1, dot_size=1,
                                 circle_radius=4, outline=False)
        self._changed("Micro")

    def _save_mine(self):
        item = self.state.add_custom(self.save_name.get(), self.cfg)
        self.state.current_name = item.name
        self._persist()
        self.set_status(f"Saved to My Crosshairs: {item.name}")
        self._render_mine()

    # ------------------------------------------------------- library pages
    def _build_library_pages(self):
        page = self._page("favorites", "Favorites")
        self.fav_scroll = ScrollFrame(page)
        self.fav_scroll.pack(fill="both", expand=True)
        page = self._page("mine", "My Crosshairs")
        label(page, "Designs you saved in the Designer. Edit, duplicate or delete them here.",
              10, MUTED).pack(anchor="w", pady=(0, 8))
        self.mine_scroll = ScrollFrame(page)
        self.mine_scroll.pack(fill="both", expand=True)

    def _render_favorites(self):
        items = [{"id": p.id, "name": p.name, "cfg": p.config,
                  "meta": f"{p.game} · {p.category}", "blurb": p.blurb}
                 for p in LIBRARY if self.state.is_favorite(p.id)]
        items += [{"id": c.id, "name": c.name, "cfg": c.config,
                   "meta": "My design", "blurb": ""}
                  for c in self.state.customs if self.state.is_favorite(c.id)]
        self._render_grid(self.fav_scroll, items)

    def _render_mine(self):
        self._render_grid(self.mine_scroll, [
            {"id": c.id, "name": c.name, "cfg": c.config,
             "meta": "My design", "blurb": ""} for c in self.state.customs],
            mine=True)

    def _duplicate(self, item_id):
        item = self.state.duplicate_custom(item_id)
        self._persist()
        self._render_mine()
        if item:
            self.set_status(f"Duplicated: {item.name}")

    def _delete(self, item_id):
        self.state.delete_custom(item_id)
        self._persist()
        self._render_mine()
        self.set_status("Deleted from My Crosshairs")

    # --------------------------------------------------------------- import
    def _build_import(self):
        page = self._page("import", "Import / Export codes")
        label(page, "Paste an FF1 share code (Valorant / CS2 codes convert too), "
                    "or a JSON catalog code. We detect the format.",
              10, MUTED).pack(anchor="w", pady=(0, 8))
        self.import_text = tk.Text(page, height=5, bg=CARD, fg=TEXT,
                                   insertbackground=TEXT, relief="flat",
                                   font=("Consolas", 10), highlightthickness=1,
                                   highlightbackground=BORDER, wrap="word")
        self.import_text.pack(fill="x")
        row = tk.Frame(page, bg=BG)
        row.pack(fill="x", pady=8)
        btn(row, "Import & apply", self._do_import, primary=True).pack(side="left")
        btn(row, "Import & edit in Designer", lambda: self._do_import(edit=True)).pack(
            side="left", padx=8)
        self.import_result = label(page, "", 10, ACCENT)
        self.import_result.pack(anchor="w", pady=(0, 10))
        label(page, "ONLINE CATALOG / API (HTTPS JSON)", 9, MUTED, bold=True).pack(anchor="w")
        label(page, "No documented public API exists for the big crosshair databases, "
                    "so we do not scrape them. Paste a provider JSON catalog URL, "
                    "or open a database and copy a code above.", 9, MUTED).pack(anchor="w", pady=4)
        self.catalog_url = tk.StringVar()
        row = tk.Frame(page, bg=BG); row.pack(fill="x", pady=4)
        tk.Entry(row, textvariable=self.catalog_url, bg=CARD, fg=TEXT,
                 insertbackground=TEXT, relief="flat", font=(FONT, 10),
                 highlightthickness=1, highlightbackground=BORDER).pack(
                     side="left", fill="x", expand=True, ipady=5, ipadx=6)
        btn(row, "Load catalog", self._load_catalog, small=True).pack(side="left", padx=(8, 0))
        row = tk.Frame(page, bg=BG); row.pack(fill="x", pady=(2, 14))
        btn(row, "Valorant fun codes ↗", lambda: webbrowser.open(
            "https://www.valorantcrosshairdb.com/crosshairs/fun/"), small=True).pack(side="left")
        btn(row, "Valorant pro crosshairs ↗", lambda: webbrowser.open(
            "https://www.valorantcrosshairdb.com/crosshairs/professional/"), small=True).pack(side="left", padx=8)
        btn(row, "crosshair-rs ↗", lambda: webbrowser.open(
            "https://github.com/ohne-b/crosshair-rs"), small=True).pack(side="left")

        label(page, "EXPORT CURRENT CROSSHAIR", 9, MUTED, bold=True).pack(anchor="w")
        self._exports: dict[str, tk.Entry] = {}
        for key, text in [("share", "FF1 share code (share with friends)"),
                          ("valorant", "Convert to Valorant profile code"),
                          ("cs", "Convert to CS2 console commands")]:
            label(page, text, 10, TEXT).pack(anchor="w", pady=(10, 3))
            row = tk.Frame(page, bg=BG)
            row.pack(fill="x")
            entry = tk.Entry(row, bg=CARD, fg=TEXT, relief="flat",
                             font=("Consolas", 9), highlightthickness=1,
                             highlightbackground=BORDER, readonlybackground=CARD)
            entry.pack(side="left", fill="x", expand=True, ipady=5, ipadx=6)
            btn(row, "Copy", lambda k=key: self._copy(self._exports[k].get(),
                                                      "Copied to clipboard"),
                small=True).pack(side="left", padx=(8, 0))
            self._exports[key] = entry
        label(page, "Conversions between games are approximations (different units) — "
                    "fine-tune in the Designer after importing.", 9, MUTED).pack(
            anchor="w", pady=14)

    def _refresh_exports(self):
        values = {"share": to_share_code(self.cfg, self.state.current_name),
                  "valorant": to_valorant_code(self.cfg),
                  "cs": to_cs_commands(self.cfg)}
        for key, entry in self._exports.items():
            entry.configure(state="normal")
            entry.delete(0, "end")
            entry.insert(0, values[key])
            entry.configure(state="readonly")

    def _do_import(self, edit=False):
        try:
            name, cfg, fmt = import_any(self.import_text.get("1.0", "end"))
        except Exception as exc:
            self.import_result.configure(text=f"⚠ {exc}", fg="#ff8a80")
            return
        self.import_result.configure(text=f"✓ Imported {fmt}: {name}", fg=ACCENT)
        if edit:
            self.edit(name, cfg)
        else:
            self.apply(name, cfg)

    def _load_catalog(self):
        try:
            items = fetch_catalog(self.catalog_url.get())
        except Exception as exc:
            self.import_result.configure(text=f"⚠ {exc}", fg="#ff8a80")
            return
        for name, cfg in items:
            self.state.add_custom(name, cfg)
        self._persist(); self._render_mine()
        self.import_result.configure(
            text=f"✓ Loaded {len(items)} crosshairs into My Crosshairs", fg=ACCENT)

    def _copy(self, text, message):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.set_status(message)

    # ------------------------------------------------------------- settings
    def _build_settings(self):
        page = self._page("settings", "Overlay & Settings")
        label(page, "OVERLAY", 9, MUTED, bold=True).pack(anchor="w", pady=(2, 8))
        btn(page, "Show / hide overlay (F8)", self.toggle_overlay).pack(anchor="w")
        label(page, "F8 show/hide · F9 next favorite. Global hotkeys need the "
                    "optional pynput package (pip install pynput); without it, "
                    "hotkeys work while this window is focused.", 9, MUTED).pack(
            anchor="w", pady=8)
        self._setting_sliders = {}
        for key, text, low, high in [
                ("overlay_size", "Overlay size (px)", 160, 640),
                ("offset_x", "Position offset X", -400, 400),
                ("offset_y", "Position offset Y", -400, 400)]:
            row = tk.Frame(page, bg=BG)
            row.pack(fill="x", pady=(10, 2))
            label(row, text, 10, TEXT).pack(side="left")
            value = label(row, "", 10, ACCENT, bold=True)
            value.pack(side="right")
            var = tk.IntVar(value=int(self.state.settings.get(key, 0)))
            tk.Scale(page, from_=low, to=high, orient="horizontal", variable=var,
                     showvalue=False, bg=BG, fg=TEXT, troughcolor=CARD,
                     activebackground=ACCENT, highlightthickness=0, bd=0,
                     sliderrelief="flat",
                     command=lambda _v, k=key: self._on_setting(k)).pack(fill="x")
            self._setting_sliders[key] = (var, value)
            value.configure(text=str(var.get()))
        btn(page, "Center overlay", self._center_overlay, small=True).pack(
            anchor="w", pady=12)
        self._anim_var = tk.BooleanVar(value=self._animations_on())
        tk.Checkbutton(page, text="UI animations (hover, toast, particles)",
                       variable=self._anim_var, bg=BG, fg=TEXT, selectcolor=CARD,
                       activebackground=BG, activeforeground=TEXT,
                       font=(FONT, 10), bd=0, highlightthickness=0,
                       command=self._toggle_animations).pack(anchor="w", pady=6)
        label(page, "FAIR PLAY", 9, MUTED, bold=True).pack(anchor="w", pady=(16, 6))
        label(page, "This app only draws a crosshair on your screen — like a dot on "
                    "the monitor.\nNo memory reading, no player APIs, no injection, "
                    "no automation.\nSome competitive games still ban external "
                    "overlays: check the rules of your game first.",
              10, MUTED, justify="left").pack(anchor="w")

    def _on_setting(self, key):
        var, value = self._setting_sliders[key]
        self.state.settings[key] = int(var.get())
        value.configure(text=str(var.get()))
        self._persist()
        self._place_overlay()
        self._draw_overlay()

    def _toggle_animations(self):
        self.state.settings["animations"] = bool(self._anim_var.get())
        self._persist()
        if self._animations_on():
            self._animate_fx()

    def _center_overlay(self):
        self.state.settings["offset_x"] = 0
        self.state.settings["offset_y"] = 0
        for key in ("offset_x", "offset_y"):
            var, value = self._setting_sliders[key]
            var.set(0)
            value.configure(text="0")
        self._persist()
        self._place_overlay()

    # -------------------------------------------------------------- overlay
    def _build_overlay(self):
        overlay = tk.Toplevel(self.root)
        overlay.overrideredirect(True)
        overlay.attributes("-topmost", True)
        overlay.configure(bg=TRANSPARENT)
        try:
            overlay.attributes("-transparentcolor", TRANSPARENT)
        except tk.TclError:
            try:
                overlay.attributes("-alpha", 0.95)
            except tk.TclError:
                pass
        self.overlay = overlay
        self.overlay_canvas = tk.Canvas(overlay, bg=TRANSPARENT,
                                        highlightthickness=0)
        self.overlay_canvas.pack(fill="both", expand=True)
        self._place_overlay()
        overlay.update_idletasks()
        _click_through(overlay)

    def _place_overlay(self):
        size = int(self.state.settings.get("overlay_size", 320))
        x = (self.overlay.winfo_screenwidth() - size) // 2 + \
            int(self.state.settings.get("offset_x", 0))
        y = (self.overlay.winfo_screenheight() - size) // 2 + \
            int(self.state.settings.get("offset_y", 0))
        self.overlay.geometry(f"{size}x{size}+{x}+{y}")
        self.overlay_canvas.configure(width=size, height=size)

    def _draw_overlay(self):
        size = int(self.state.settings.get("overlay_size", 320))
        self.overlay_canvas.delete("all")
        _cx, _cy = pixel_center(size, size)
        draw_crosshair(self.overlay_canvas, self.cfg, _cx, _cy)
        try:
            self.overlay.attributes("-alpha", self.cfg.opacity)
        except tk.TclError:
            pass
        if self.visible:
            self.overlay.attributes("-topmost", True)

    def toggle_overlay(self):
        self.visible = not self.visible
        if self.visible:
            self.overlay.deiconify()
            self.overlay.attributes("-topmost", True)
            _click_through(self.overlay)
        else:
            self.overlay.withdraw()
        self.overlay_btn.configure(
            text="●  Overlay ON  (F8)" if self.visible else "○  Overlay OFF  (F8)",
            bg=YELLOW if self.visible else CARD,
            fg="#1a1400" if self.visible else TEXT)
        self.set_status("Overlay shown" if self.visible else "Overlay hidden")

    # -------------------------------------------------------------- actions
    def apply(self, name, cfg: CrosshairConfig, toast=True):
        self.cfg = cfg.copy()
        self.state.current_name = name
        self._changed(name)
        if toast:
            self._toast(f"★ Equipped: {name}")

    def edit(self, name, cfg: CrosshairConfig):
        self.apply(name, cfg, toast=False)
        self.save_name.set(name if name != "Custom" else "My crosshair")
        self.show_page("designer")

    def toggle_favorite(self, item_id):
        now = self.state.toggle_favorite(item_id)
        self._persist()
        self._render_gallery()
        self._render_favorites()
        self._render_mine()
        self.set_status("★ Added to favorites" if now else "Removed from favorites")

    def next_favorite(self):
        pool = [p for p in LIBRARY if self.state.is_favorite(p.id)] or list(LIBRARY)
        names = [p.name for p in pool]
        idx = names.index(self.state.current_name) if \
            self.state.current_name in names else -1
        preset = pool[(idx + 1) % len(pool)]
        self.apply(preset.name, preset.config)

    def refresh_all(self):
        self._render_gallery()
        self._render_favorites()
        self._render_mine()
        self._sync_designer()
        self._draw_overlay()
        self._refresh_exports()

    def _persist(self):
        self.state.current = self.cfg
        try:
            save_state(self.state)
        except OSError:
            pass

    def _bind_keys(self):
        self.root.bind_all("<F8>", lambda _e: self.toggle_overlay())
        self.root.bind_all("<F9>", lambda _e: self.next_favorite())

    def _start_global_hotkeys(self):
        try:
            from pynput import keyboard
        except ImportError:
            return

        def on_press(key):
            if key == keyboard.Key.f8:
                self.root.after(0, self.toggle_overlay)
            elif key == keyboard.Key.f9:
                self.root.after(0, self.next_favorite)

        self._listener = keyboard.Listener(on_press=on_press, daemon=True)
        self._listener.start()

    def close(self):
        self._persist()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    FreeFortniteCrosshairApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
