"""Built-in Fortnite crosshair library: pro-inspired, ranked and fun styles.

Every entry is an original recreation drawn by this app from plain numbers
(color, length, gap...). No game assets, logos or screenshots are used.
Pro entries are *approximate, pro-inspired* styles: Fortnite's own reticle
is dynamic and players change settings often. This project is not
affiliated with Epic Games, any player or any team. The overlay gives you
a fixed center reference for hipfire, edit reticle practice and streaming.
"""

from __future__ import annotations

from dataclasses import dataclass

from .config import CrosshairConfig


@dataclass(frozen=True)
class Preset:
    id: str
    name: str
    game: str            # "Fortnite Pro" | "Ranked" | "Fun"
    author: str          # pro name (pro-inspired) or style author
    category: str        # "Pro" | "Minimal" | "Neon" | "Tactical" | "Fun"
    config: CrosshairConfig
    blurb: str = ""

    @property
    def search_text(self) -> str:
        return f"{self.name} {self.game} {self.author} {self.category} fortnite".lower()


def _p(pid, name, game, author, category, blurb="", **kw):
    kw.setdefault("show_dot", kw.get("shape", "cross_dot") in
                  ("cross_dot", "dot", "circle", "diamond"))
    kw.setdefault("show_circle", kw.get("shape") in ("circle", "cross_circle"))
    return Preset(pid, name, game, author, category,
                  CrosshairConfig(**kw).validate(), blurb)


GREEN, CYAN, WHITE = "#00ff41", "#00e5ff", "#ffffff"
PINK, YELLOW, VIOLET = "#ff4fd8", "#ffd600", "#9d4dff"

LIBRARY: tuple[Preset, ...] = (
    # ------------------------------------------------- Fortnite pro-inspired
    _p("fn-bugha", "Bugha", "Fortnite Pro", "Bugha", "Pro", "World Cup calm: small cyan cross.", color=CYAN, shape="cross_dot", length=7, thickness=1, gap=3, dot_size=2),
    _p("fn-clix", "Clix", "Fortnite Pro", "Clix", "Pro", "Aggressive green, edit-ready.", color=GREEN, shape="cross", length=9, thickness=2, gap=4, show_dot=False),
    _p("fn-peterbot", "Peterbot", "Fortnite Pro", "Peterbot", "Pro", "Tiny white dot-cross, pure aim.", color=WHITE, shape="cross_dot", length=5, thickness=1, gap=2, dot_size=2),
    _p("fn-pollo", "Pollo", "Fortnite Pro", "Pollo", "Pro", "Cyan micro cross for piece control.", color=CYAN, shape="cross", length=6, thickness=1, gap=3, show_dot=False),
    _p("fn-mongraal", "Mongraal", "Fortnite Pro", "Mongraal", "Pro", "Classic green, fast edits.", color=GREEN, shape="cross_dot", length=8, thickness=1, gap=4, dot_size=2),
    _p("fn-queasy", "Queasy", "Fortnite Pro", "Queasy", "Pro", "Patient cyan, endgame steady.", color=CYAN, shape="cross", length=8, thickness=1, gap=4, show_dot=False),
    _p("fn-veno", "Veno", "Fortnite Pro", "Veno", "Pro", "White, slightly open gap.", color=WHITE, shape="cross", length=9, thickness=1, gap=5, show_dot=False),
    _p("fn-mrsavage", "MrSavage", "Fortnite Pro", "MrSavage", "Pro", "Green dot hybrid, OG feel.", color=GREEN, shape="cross_dot", length=7, thickness=2, gap=3, dot_size=2),
    _p("fn-benjyfishy", "Benjyfishy", "Fortnite Pro", "Benjyfishy", "Pro", "Small cyan, zero-build friendly.", color=CYAN, shape="cross_dot", length=6, thickness=1, gap=3, dot_size=3),
    _p("fn-mitr0", "Mitr0", "Fortnite Pro", "Mitr0", "Pro", "Bold green entry cross.", color=GREEN, shape="cross", length=11, thickness=2, gap=4, show_dot=False),
    _p("fn-setty", "Setty", "Fortnite Pro", "Setty", "Pro", "White minimal, clutch calm.", color=WHITE, shape="cross", length=7, thickness=1, gap=4, show_dot=False),
    _p("fn-kami", "Kami", "Fortnite Pro", "Kami", "Pro", "Cyan T, head line clear.", color=CYAN, shape="t", length=9, thickness=1, gap=4, show_dot=False),
    _p("fn-tayson", "TaySon", "Fortnite Pro", "TaySon", "Pro", "Green, shotgun hipfire size.", color=GREEN, shape="cross_dot", length=10, thickness=2, gap=5, dot_size=3),
    _p("fn-acorn", "Acorn", "Fortnite Pro", "Acorn", "Pro", "Cyan balanced cross.", color=CYAN, shape="cross", length=10, thickness=1, gap=5, show_dot=False),
    _p("fn-cold", "Cold", "Fortnite Pro", "Cold", "Pro", "Ice-white micro dot.", color="#e0f7fa", shape="cross_dot", length=5, thickness=1, gap=3, dot_size=2),
    _p("fn-khanada", "Khanada", "Fortnite Pro", "Khanada", "Pro", "Green, thick enough to track.", color=GREEN, shape="cross", length=9, thickness=3, gap=4, show_dot=False),
    _p("fn-ritual", "Ritual", "Fortnite Pro", "Ritual", "Pro", "Violet pro style.", color=VIOLET, shape="cross_dot", length=8, thickness=2, gap=4, dot_size=2),
    _p("fn-dukez", "Dukez", "Fortnite Pro", "Dukez", "Pro", "Yellow IGL-style cross.", color=YELLOW, shape="cross", length=10, thickness=2, gap=5, show_dot=False),
    _p("fn-japko", "Japko", "Fortnite Pro", "Japko", "Pro", "Pink lurker cross.", color=PINK, shape="cross", length=8, thickness=2, gap=3, show_dot=False),
    _p("fn-caspers", "Caspers", "Fortnite Pro", "Caspers", "Pro", "Cyan, disciplined and small.", color=CYAN, shape="cross", length=7, thickness=2, gap=4, show_dot=False),
    _p("fn-phzin", "Phzin", "Fortnite Pro", "Phzin", "Pro", "Green duelist cross.", color=GREEN, shape="cross", length=12, thickness=2, gap=5, show_dot=False),
    _p("fn-flickzy", "Flickzy", "Fortnite Pro", "Flickzy", "Pro", "White flick-shot dot.", color=WHITE, shape="dot", length=0, thickness=1, gap=0, dot_size=4),
    _p("fn-reet", "Reet", "Fortnite Pro", "Reet", "Pro", "Cyan ring for box fights.", color=CYAN, shape="circle", length=6, thickness=1, gap=3, dot_size=2, circle_radius=12),
    _p("fn-epikwhale", "EpikWhale", "Fortnite Pro", "EpikWhale", "Pro", "Wide green, old-school.", color=GREEN, shape="cross", length=13, thickness=1, gap=6, show_dot=False),
    # ------------------------------------------------------------ ranked
    _p("rk-pixel-dot", "Pixel Dot", "Ranked", "Free Fortnite Crosshair", "Minimal", "One tiny center dot.", color=GREEN, shape="dot", length=0, thickness=0.5, gap=0, dot_size=1, outline=False),
    _p("rk-micro", "Micro Cross", "Ranked", "Free Fortnite Crosshair", "Minimal", "Mega-small ranked cross.", color=CYAN, shape="cross", length=3, thickness=1, gap=2, show_dot=False),
    _p("rk-ultra-tiny", "Ultra Tiny", "Ranked", "Free Fortnite Crosshair", "Minimal", "Smallest useful cross.", color=GREEN, shape="cross_dot", length=2, thickness=0.5, gap=1, dot_size=1, outline=False),
    _p("rk-hairline", "Hairline", "Ranked", "Free Fortnite Crosshair", "Minimal", "Quarter-pixel thin arms.", color=WHITE, shape="cross", length=9, thickness=0.5, gap=3, show_dot=False, outline=False),
    _p("rk-ghost-dot", "Ghost Dot", "Ranked", "Free Fortnite Crosshair", "Minimal", "Barely visible dot.", color=WHITE, shape="dot", length=0, thickness=0.5, gap=0, dot_size=2, opacity=0.65, outline=False),
    _p("rk-edit-dot", "Edit Dot", "Ranked", "Free Fortnite Crosshair", "Tactical", "Center dot for edit practice.", color=CYAN, shape="dot", length=0, thickness=1, gap=0, dot_size=3),
    _p("rk-hipfire", "Hipfire Ring", "Ranked", "Free Fortnite Crosshair", "Tactical", "Ring shows shotgun center.", color=GREEN, shape="circle", length=5, thickness=2, gap=3, dot_size=2, circle_radius=16),
    _p("rk-boxfight", "Boxfight X", "Ranked", "Free Fortnite Crosshair", "Tactical", "Diagonal for close fights.", color=CYAN, shape="x", length=10, thickness=2, gap=5, show_dot=True, dot_size=2),
    _p("rk-brackets", "Brackets", "Ranked", "Free Fortnite Crosshair", "Tactical", "Corner brackets frame heads.", color=CYAN, shape="brackets", length=10, thickness=2, gap=8, show_dot=True, dot_size=2),
    _p("rk-corner", "Corner Frame", "Ranked", "Free Fortnite Crosshair", "Minimal", "Wide quiet frame.", color=WHITE, shape="brackets", length=14, thickness=1, gap=12, show_dot=False),
    _p("rk-chevron", "Chevron Pro", "Ranked", "Free Fortnite Crosshair", "Tactical", "Tight inward chevrons.", color=GREEN, shape="chevron", length=7, thickness=2, gap=4, show_dot=False),
    _p("rk-needle", "Needle", "Ranked", "Free Fortnite Crosshair", "Tactical", "Long, thin, exact.", color=GREEN, shape="cross_dot", length=18, thickness=0.5, gap=5, dot_size=1, outline=False),
    _p("rk-sniper", "Sniper Ring", "Ranked", "Free Fortnite Crosshair", "Tactical", "Red ring, scoped feel.", color="#ff1744", shape="circle", length=8, thickness=2, gap=4, dot_size=3, circle_radius=24),
    _p("rk-mono", "Mono Dot", "Ranked", "Free Fortnite Crosshair", "Minimal", "One white pixel army.", color=WHITE, shape="dot", length=6, thickness=2, gap=3, dot_size=5),
    _p("rk-ghost", "Ghost", "Ranked", "Free Fortnite Crosshair", "Minimal", "Barely-there white.", color=WHITE, shape="cross", length=14, thickness=1, gap=8, show_dot=False, opacity=0.75),
    _p("rk-matrix", "Matrix", "Ranked", "Free Fortnite Crosshair", "Tactical", "Terminal green classic.", color=GREEN, shape="cross_dot", length=14, thickness=2, gap=5, dot_size=3),
    _p("rk-solar-t", "Solar T", "Ranked", "Free Fortnite Crosshair", "Tactical", "Yellow T, head visible.", color=YELLOW, shape="t", length=15, thickness=3, gap=5, show_dot=False),
    _p("rk-mini-ring", "Mini Ring", "Ranked", "Free Fortnite Crosshair", "Minimal", "Tiny ring, clear center.", color=CYAN, shape="circle", length=4, thickness=1, gap=2, dot_size=1, circle_radius=7),
    _p("rk-square", "Rounded Square", "Ranked", "Free Fortnite Crosshair", "Minimal", "Clean square frame.", color=WHITE, shape="square", length=5, thickness=2, gap=3, dot_size=2, circle_radius=13),
    _p("rk-diamond", "Tiny Diamond", "Ranked", "Free Fortnite Crosshair", "Minimal", "Small diamond frame.", color=CYAN, shape="diamond", length=4, thickness=2, gap=2, dot_size=2, circle_radius=9),
    _p("rk-zero-build", "Zero Build", "Ranked", "Free Fortnite Crosshair", "Tactical", "Open gap, movement aim.", color=GREEN, shape="cross_dot", length=11, thickness=2, gap=7, dot_size=2),
    _p("rk-reload", "Reload Dot", "Ranked", "Free Fortnite Crosshair", "Minimal", "Dot only, reload mode.", color=YELLOW, shape="dot", length=0, thickness=1, gap=0, dot_size=3),
    _p("rk-endgame", "Endgame", "Ranked", "Free Fortnite Crosshair", "Tactical", "Calm cyan for moving zones.", color=CYAN, shape="cross_dot", length=9, thickness=1, gap=6, dot_size=2),
    _p("rk-streamer", "Streamer Pink", "Ranked", "Free Fortnite Crosshair", "Neon", "Visible on stream, still small.", color=PINK, shape="cross_dot", length=8, thickness=2, gap=4, dot_size=3),
    # ---------------------------------------------------------------- fun
    _p("fun-neon", "Neon Pulse", "Fun", "Free Fortnite Crosshair", "Neon", "Streamer pink X.", color=PINK, shape="x", length=13, thickness=3, gap=6, show_dot=False),
    _p("fun-sakura", "Sakura", "Fun", "Free Fortnite Crosshair", "Fun", "Soft pink ring + dot.", color="#ff8fab", shape="circle", length=8, thickness=2, gap=4, dot_size=3, circle_radius=15),
    _p("fun-void", "Void Ring", "Fun", "Free Fortnite Crosshair", "Neon", "Purple ring, no arms.", color="#7c4dff", shape="circle", length=8, thickness=2, gap=4, dot_size=2, circle_radius=20),
    _p("fun-ice", "Ice Shard", "Fun", "Free Fortnite Crosshair", "Neon", "Frozen cyan diamond.", color="#18ffff", shape="diamond", length=8, thickness=2, gap=4, dot_size=3, circle_radius=16),
    _p("fun-toxic", "Toxic", "Fun", "Free Fortnite Crosshair", "Neon", "Acid green, big and bold.", color="#76ff03", shape="cross_dot", length=16, thickness=3, gap=6, dot_size=4),
    _p("fun-royal", "Royal", "Fun", "Free Fortnite Crosshair", "Fun", "Violet cross + ring.", color="#b388ff", shape="cross_circle", length=12, thickness=2, gap=7, dot_size=3, circle_radius=18, show_dot=True),
    _p("fun-ember", "Ember X", "Fun", "Free Fortnite Crosshair", "Fun", "Orange diagonal.", color="#ff9100", shape="x", length=12, thickness=3, gap=5, show_dot=False),
    _p("fun-windmill", "Windmill", "Fun", "Free Fortnite Crosshair", "Fun", "Diagonal spinner feel.", color=YELLOW, shape="x", length=14, thickness=3, gap=7, show_dot=True, dot_size=3),
    _p("fun-star", "Starlight", "Fun", "Free Fortnite Crosshair", "Fun", "Filled star reticle.", color=YELLOW, shape="star", length=6, thickness=2, gap=2, show_dot=False, circle_radius=15),
    _p("fun-flower", "Flower", "Fun", "Free Fortnite Crosshair", "Fun", "Six soft petals.", color="#ff8fab", shape="flower", length=6, thickness=2, gap=2, dot_size=3, circle_radius=17),
    _p("fun-arrows", "Arrow Frame", "Fun", "Free Fortnite Crosshair", "Fun", "Four arrows point home.", color=GREEN, shape="arrows", length=9, thickness=3, gap=6, show_dot=True, dot_size=2),
    _p("fun-snow", "Snowflake", "Fun", "Free Fortnite Crosshair", "Fun", "Ice-blue diagonal crystal.", color="#b3e5fc", shape="x", length=16, thickness=2, gap=4, show_dot=True, dot_size=3),
    _p("fun-heart", "Heart", "Fun", "Free Fortnite Crosshair", "Fun", "Pink heart, casual queues.", color=PINK, shape="heart", length=6, thickness=2, gap=2, show_dot=False, circle_radius=16),
    _p("fun-orbit", "Orbit Wheel", "Fun", "Free Fortnite Crosshair", "Fun", "Ring with orbiting arms.", color="#7c4dff", shape="cross_circle", length=7, thickness=2, gap=13, dot_size=2, circle_radius=15, show_dot=True),
    _p("fun-exclaim", "Exclamation", "Fun", "Free Fortnite Crosshair", "Fun", "T shape with a loud dot.", color="#ff9100", shape="t", length=13, thickness=4, gap=5, show_dot=True, dot_size=5),
    _p("fun-smiley", "Smiley", "Fun", "Free Fortnite Crosshair", "Fun", "Friendly face reticle.", color=YELLOW, shape="smiley", length=6, thickness=2, gap=2, show_dot=False, circle_radius=17),
    _p("fun-plus", "Plus Block", "Fun", "Free Fortnite Crosshair", "Fun", "Chunky plus sign.", color="#ff1744", shape="cross", length=7, thickness=6, gap=0, show_dot=False),
    _p("fun-halo", "Square Halo", "Fun", "Free Fortnite Crosshair", "Neon", "Violet square halo.", color="#b388ff", shape="square", length=5, thickness=2, gap=3, dot_size=3, circle_radius=18),
    _p("fun-llama", "Loot Llama", "Fun", "Free Fortnite Crosshair", "Fun", "Violet loot vibes.", color=VIOLET, shape="diamond", length=9, thickness=3, gap=4, dot_size=3, circle_radius=17),
    _p("fun-victory", "Victory Crown", "Fun", "Free Fortnite Crosshair", "Fun", "Gold crown energy.", color="#ffc400", shape="chevron", length=11, thickness=3, gap=6, show_dot=True, dot_size=3),
    _p("fun-storm", "Storm Eye", "Fun", "Free Fortnite Crosshair", "Neon", "Purple storm ring.", color=VIOLET, shape="circle", length=7, thickness=3, gap=4, dot_size=3, circle_radius=19),
    _p("fun-banana", "Banana", "Fun", "Free Fortnite Crosshair", "Fun", "Yellow and proud.", color="#ffee58", shape="cross_dot", length=10, thickness=4, gap=4, dot_size=4),
    _p("fun-galaxy", "Galaxy", "Fun", "Free Fortnite Crosshair", "Neon", "Deep violet orbit.", color="#651fff", shape="cross_circle", length=9, thickness=2, gap=10, dot_size=3, circle_radius=21, show_dot=True),
    _p("fun-bubble", "Bubble", "Fun", "Free Fortnite Crosshair", "Fun", "Soft cyan bubble ring.", color="#84ffff", shape="circle", length=6, thickness=3, gap=3, dot_size=2, circle_radius=14),
)

BY_ID = {p.id: p for p in LIBRARY}
GAMES = ("All", "Fortnite Pro", "Ranked", "Fun")
CATEGORIES = ("All", "Pro", "Minimal", "Neon", "Tactical", "Fun")


def search(query: str = "", game: str = "All", category: str = "All",
           favorites: set[str] | None = None,
           only_favorites: bool = False) -> list[Preset]:
    q = query.strip().lower()
    out = []
    for preset in LIBRARY:
        if game != "All" and preset.game != game:
            continue
        if category != "All" and preset.category != category:
            continue
        if only_favorites and preset.id not in (favorites or set()):
            continue
        if q and q not in preset.search_text:
            continue
        out.append(preset)
    return out
