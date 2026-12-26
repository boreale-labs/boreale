#!/usr/bin/env python3
"""Boréale's brand kit: writes every project's icon, wordmarks, README banner
and social preview from its mark, all from one set of templates.

    python3 tools/brand.py            # writes branding/<project>/*.svg
    python3 tools/brand.py --check    # fails if one of them is not up to date

The hand-drawn sources are each project's mark (branding/<project>/mark.svg)
and, below, the place its icon stands in; everything else is written here, so that a
rule of branding/README.md changes in one place. node tools/export-branding.mjs
renders the PNGs, python3 tools/sync_branding.py copies them into the projects.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRANDING = ROOT / "branding"
# The projects with a site: the picture of a shared link to it is the site's own, drawn from its home page in each
# language (boreale-site's tools/share_images.py), and their repository's social preview is that picture too.
SITED = ("boreale", "playguard", "pulka", "aurore", "ha", "atlas", "lantern", "sdk", "bridge", "bivouac")

# The colours (branding/README.md, "The colours").
ABYSS, NIGHT, SNOW, MIST = "#0B1424", "#0E1A33", "#E8EEF7", "#A9B6CC"
AURORA, ICE, VIOLET = "#00FFCC", "#33BBFF", "#8A5CFF"

# The frames, in the marks' 256 units.
SQUARE = "M58 40 L 198 40 Q 214 40 214 56 L 214 200 Q 214 216 198 216 L 58 216 Q 42 216 42 200 L 42 56 Q 42 40 58 40 Z"
SHIELD = "M128 42 C 154 54, 180 60, 204 60 L 204 126 C 204 172, 174 200, 128 218 C 82 200, 52 172, 52 126 L 52 60 C 76 60, 102 54, 128 42 Z"
HOUSE = "M128 42 L 212 110 L 212 198 Q 212 214 196 214 L 60 214 Q 44 214 44 198 L 44 110 Z"

# Pulka's drawing: two game cases, the first with the play sign cut out of it,
# the second leaning on it, over a sled with its nose turned up.
PULKA_CASE = (
    "M77 76 L 113 76 Q 122 76 122 85 L 122 143 Q 122 152 113 152 L 77 152 Q 68 152 68 143 L 68 85 Q 68 76 77 76 Z "
    "M84.6 102.5 Q 84.6 97.5 89 100 L 109.5 111.6 Q 113.5 114 109.5 116.4 L 89 128 Q 84.6 130.5 84.6 125.5 Z"
)
PULKA_SLED = "M64 168 L 148 168 C 178 168, 190 150, 190 120"


def pulka(ink: str, sled: str, t: int = 0) -> str:
    """Pulka's drawing: the cases in one ink, the sled in another, t the weight added to the sled."""
    return (f'<path d="{PULKA_CASE}" fill="{ink}" fill-rule="evenodd"/>'
            f'<rect x="130" y="92" width="24" height="60" rx="6" transform="rotate(-14 130 152) translate(5 -1)" fill="{ink}"/>'
            f'<path d="{PULKA_SLED}" fill="none" stroke="{sled}" stroke-width="{15 + t}" stroke-linecap="round"/>')


# Bivouac's drawing: a tent, its pole and its open door, pitched on the ground,
# a star over it.
BIVOUAC_TENT = "M122 88 Q 135 138 177 166 L 143 166 Q 128 147 122 117 Q 116 147 101 166 L 67 166 Q 109 138 122 88 Z"
BIVOUAC_STAR = "M172 72 L 176.5 85.5 L 190 90 L 176.5 94.5 L 172 108 L 167.5 94.5 L 154 90 L 167.5 85.5 Z"


def bivouac(ink: str) -> str:
    """Bivouac's drawing in one ink."""
    return (f'<path d="{BIVOUAC_TENT}" fill="{ink}" stroke="{ink}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M122 92 L 122 74" stroke="{ink}" stroke-width="8" stroke-linecap="round"/>'
            f'<rect x="64" y="178" width="128" height="12" rx="6" fill="{ink}"/>'
            f'<path d="{BIVOUAC_STAR}" fill="{ink}"/>')


# Each project: its name, its wordmark, what it does (the banner's line, the
# social preview's), what it has (the social preview's last line, for
# a project without a site), and its
# A tool (tool=True) is a part of the products, not a brand of its own: a
# mark, a banner and a social preview with "part of Boréale", no icon nor
# wordmark files. A Switch homebrew (console=True) also gets icon-console.svg,
# its HOME menu icon with its name.
PROJECTS: dict[str, dict] = {
    "boreale": dict(
        name="Boréale",
        tagline="Homebrew for the long nights",
    ),
    "playguard": dict(
        name="PlayGuard", console=True,
        tagline="Nintendo Switch parental controls, right on the console",
    ),
    "pulka": dict(
        name="Pulka", console=True,
        tagline="Your game library, on the console",
    ),
    "sillage": dict(
        name="Sillage", console=True,
        tagline="Tidy your Switch SD card",
        features="Scan · Preview · Quarantine · Undo",
    ),
    "aurore": dict(
        name="Aurore",
        tagline="A Switch-like interface for your app, on every screen",
    ),
    "ha": dict(
        name="Boréale for HA",
        tagline="Your Switch homebrews, at home",
    ),
    "atlas": dict(
        name="Atlas",
        tagline="A map of every game, on every platform",
    ),
    "lantern": dict(
        name="Lantern",
        tagline="One protocol between your homebrews and your own server",
    ),
    "sdk": dict(
        name="Lantern SDK",
        tagline="Speak Lantern from your homebrew, in six languages",
    ),
    "bridge": dict(
        name="Lantern Bridge",
        tagline="Your Ownfoil, AeroFoil or Tinfoil library, spoken in Lantern",
    ),
    "bivouac": dict(
        name="Bivouac",
        tagline="Up-to-date homebrew for your console",
    ),
    "probe": dict(
        name="Probe", tool=True, console=True,
        tagline="What a console lets a homebrew do, tried and written down",
        features="A homebrew of its own · Switch and Switch 2 · Services tried one by one · A report on the SD card",
    ),
    "kit": dict(
        name="boreale-kit", tool=True,
        tagline="The C++23 library the Boréale apps share",
        features="Inside PlayGuard and Pulka · Network · Updates · Logs · Diagnostics · Shared screens",
    ),
    "link": dict(
        name="boreale-link", tool=True,
        tagline="The remote link the Boréale homebrews share",
        features="Inside PlayGuard and Pulka · MQTT 5.0 · TLS · JSON · C, no allocation",
    ),
}

GRADIENT = (f'<stop offset="0" stop-color="{AURORA}"/><stop offset="0.6" stop-color="{ICE}"/>'
            f'<stop offset="1" stop-color="{VIOLET}"/>')
DIAGONAL = (f'<stop offset="0" stop-color="{AURORA}"/><stop offset="0.65" stop-color="{ICE}"/>'
            f'<stop offset="1" stop-color="{VIOLET}"/>')


# The icons are small flat landscapes, as the apps' Horizon theme and the sites
# draw them (boreale-site's docs/design.md): a sky at one hour of the night,
# the aurora, two grounds behind a near one, and the project's own place. The
# mark stands in the sky, the same size and at the same height for all.

# The hours: the sky (top, middle, horizon), the far, middle and near grounds,
# the lake, how strong the aurora is, and whether the horizon is warm.
HOURS = {
    "night": dict(sky=("#070E26", "#0F2550", "#1C4A6E"), far="#27477A", mid="#172C52", near="#0A1328", lake="#143258", aurora=0.95),
    "blue": dict(sky=("#0A1440", "#1B3878", "#3B6BA8"), far="#3D639C", mid="#1F3869", near="#0B1630", lake="#24497F", aurora=0.7),
    "dusk": dict(sky=("#110E33", "#2C2468", "#62459A"), far="#51408F", mid="#2B255C", near="#100E2C", lake="#352C73", aurora=0.75),
    "predawn": dict(sky=("#0A1230", "#1D3462", "#566392"), far="#40548A", mid="#1E2E58", near="#0B142C", lake="#2A3F70", aurora=0.6,
                    warm=True),
}
AMBER = "#FFC46B"  # what is lit: a window, a fire, a lamp
SNOWFIELD, SNOWFIELD_FAR, SNOW_PINE = "#A9BCDD", "#8197C2", "#1B2F60"

# The grounds: the far ridge, the middle one, the near one ("" under a lake).
GROUNDS = {
    "peaks": (
        "M0 176 L 22 150 L 40 164 L 70 122 L 92 150 L 112 136 L 140 166 L 168 118 L 196 152 L 214 140 L 256 172 L 256 256 L 0 256 Z",
        "M0 196 L 30 172 L 54 186 L 86 160 L 118 190 L 150 168 L 182 192 L 214 166 L 256 192 L 256 256 L 0 256 Z",
        "M0 212 C 50 196, 96 206, 138 202 S 220 190, 256 204 L 256 256 L 0 256 Z",
    ),
    "hills": (
        "M0 170 C 40 140, 78 150, 112 166 S 186 128, 256 156 L 256 256 L 0 256 Z",
        "M0 192 C 46 178, 84 186, 128 180 S 208 160, 256 186 L 256 256 L 0 256 Z",
        "M0 210 C 60 196, 120 214, 176 204 S 236 196, 256 200 L 256 256 L 0 256 Z",
    ),
    "slope": (
        "M0 178 L 34 156 L 58 170 L 96 138 L 128 166 L 160 150 L 200 174 L 256 160 L 256 256 L 0 256 Z",
        "M0 196 C 70 186, 150 176, 256 150 L 256 256 L 0 256 Z",
        "M0 214 C 80 208, 170 196, 256 172 L 256 256 L 0 256 Z",
    ),
    "shore": (
        "M0 172 L 28 152 L 52 164 L 84 134 L 110 158 L 136 148 L 166 164 L 198 136 L 226 158 L 256 148 L 256 256 L 0 256 Z",
        "M0 180 C 40 172, 70 178, 110 176 S 200 170, 256 178 L 256 256 L 0 256 Z",
        "",
    ),
}
PEAKS_LIT = "M70 122 L 92 150 L 80 152 L 74 140 Z M168 118 L 196 152 L 184 150 L 176 136 Z M22 150 L 40 164 L 30 164 Z"
WAVE = "M0 116 C 50 78, 104 128, 162 90 S 232 60, 256 72"
WAVE_HIGH = "M0 74 C 60 52, 120 86, 176 58 S 236 40, 256 46"


def n(v: float) -> str:
    """A coordinate, without a float's noise."""
    return f"{v:.1f}".rstrip("0").rstrip(".")


def dice(word: str):
    """The same numbers for the same word, on any Python: where a sky's stars are."""
    state = sum((i + 1) * ord(c) for i, c in enumerate(word)) or 1
    while True:
        state = (state * 1103515245 + 12345) % 2147483648
        yield state >> 8


def pine(x: float, y: float, h: float, fill: str) -> str:
    w = h * 0.42
    return (f'<path d="M{n(x)} {n(y - h)} L {n(x + w * 0.55)} {n(y - h * 0.52)} L {n(x + w * 0.3)} {n(y - h * 0.52)} '
            f'L {n(x + w * 0.8)} {n(y - h * 0.14)} L {n(x - w * 0.8)} {n(y - h * 0.14)} L {n(x - w * 0.3)} {n(y - h * 0.52)} '
            f'L {n(x - w * 0.55)} {n(y - h * 0.52)} Z M{n(x - w * 0.12)} {n(y - h * 0.14)} h{n(w * 0.24)} v{n(h * 0.14)} h-{n(w * 0.24)} Z" '
            f'fill="{fill}"/>')


def cabin(x: float, y: float, k: float, fill: str) -> str:
    """The house of the Horizon theme, its windows lit."""
    return (f'<g transform="translate({x} {y}) scale({k})"><path d="M-22 0 L -22 -16 L 0 -34 L 22 -16 L 22 0 Z M10 -30 h6 v10 h-6 Z" fill="{fill}"/>'
            f'<path d="M-6 0 L -6 -13 L 0 -19 L 6 -13 L 6 0 Z" fill="{AMBER}"/><rect x="11" y="-11" width="6" height="6" fill="{AMBER}"/></g>')


def constellation() -> str:
    stars = [(182, 34), (204, 48), (226, 40), (214, 70), (236, 82)]
    return ('<path d="M182 34 L 204 48 L 226 40 M204 48 L 214 70 L 236 82" fill="none" '
            f'stroke="{SNOW}" stroke-opacity="0.45" stroke-width="1.6"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{SNOW}"/>' for x, y in stars))


def fire(x: float, y: float) -> str:
    return (f'<path d="M{x} {y - 22} C {x + 10} {y - 10}, {x + 8} {y}, {x} {y} C {x - 8} {y}, {x - 10} {y - 10}, {x} {y - 22} Z" '
            f'fill="{AMBER}"/>')


def lamp(x: float, y: float, fill: str) -> str:
    """A lamp on a jetty, mirrored in the lake."""
    return (f'<path d="M{x - 26} {y} h40 M{x} {y} v-14" stroke="{fill}" stroke-width="4" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y - 18}" r="11" fill="{AMBER}" opacity="0.18"/><circle cx="{x}" cy="{y - 18}" r="4.5" fill="{AMBER}"/>'
            f'<path d="M{x} {y + 8} v20" stroke="{AMBER}" stroke-width="4" stroke-linecap="round" opacity="0.5" stroke-dasharray="6 5"/>')


def span(fill: str) -> str:
    """A bridge far across the lake."""
    return (f'<path d="M40 190 Q 128 154 216 190" fill="none" stroke="{fill}" stroke-width="4"/>'
            f'<path d="M16 192 h224" stroke="{fill}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M76 178 v14 M102 170 v22 M128 167 v25 M154 170 v22 M180 178 v14" stroke="{fill}" stroke-width="2.5"/>')


def wake() -> str:
    """What a boat leaves on the lake."""
    return (f'<path d="M150 196 L 96 240 M150 196 L 214 236" stroke="{SNOW}" stroke-opacity="0.5" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M150 190 l7 8 h-14 Z" fill="{SNOW}" opacity="0.8"/>')


# Each project's place: its hour, its ground, and what stands there (given the
# near ground's colour). snowy: the grounds are under snow, and the name on the
# console is written in night. free: drawn only where no name takes the room.
PLACES: dict[str, dict] = {
    "boreale": dict(hour="night", ground="peaks"),
    "playguard": dict(hour="night", ground="hills",
                      stands=lambda c: pine(24, 192, 34, c) + pine(40, 195, 24, c) + cabin(220, 188, 0.85, c)),
    "pulka": dict(hour="blue", ground="slope", snowy=True,
                  stands=lambda c: pine(228, 172, 36, SNOW_PINE) + pine(208, 180, 26, SNOW_PINE) + pine(26, 204, 22, SNOW_PINE)),
    "sillage": dict(hour="predawn", ground="shore", free=lambda c: wake()),
    "probe": dict(hour="dusk", ground="peaks"),
    "aurore": dict(hour="night", ground="peaks", wave="M0 150 C 50 92, 104 150, 162 104 S 232 62, 256 80"),
    "ha": dict(hour="dusk", ground="hills", stands=lambda c: pine(30, 206, 30, c) + pine(46, 208, 20, c) + cabin(206, 198, 1.0, c)),
    "atlas": dict(hour="blue", ground="peaks", sky=constellation),
    "bivouac": dict(hour="predawn", ground="hills",
                    stands=lambda c: pine(28, 204, 36, c) + pine(46, 208, 24, c) + pine(226, 200, 30, c) + fire(196, 206)),
    "lantern": dict(hour="dusk", ground="shore", stands=lambda c: lamp(206, 198, c)),
    "bridge": dict(hour="blue", ground="shore", stands=span),
    "sdk": dict(hour="night", ground="shore", stands=lambda c: lamp(44, 198, c)),
    "kit": dict(hour="night", ground="hills", stands=lambda c: pine(222, 204, 30, c) + pine(206, 208, 20, c)),
    "link": dict(hour="blue", ground="hills", stands=lambda c: pine(30, 206, 30, c)),
}

# The mark in an icon: every one as wide to the eye, at the same height, so
# that a row of them on the HOME menu is even. PlayGuard's shield is drawn
# larger in its file, and a circle looks smaller than a square as wide.
MARK_AT = 104
MARK_SCALE = {"playguard": 0.48, "boreale": 0.6}
MARK_SCALE_DEFAULT = 0.62


def landscape(key: str, prefix: str, named: bool) -> str:
    """A project's place, full-bleed, and its mark lifted by a shadow."""
    place = PLACES[key]
    hour = HOURS[place["hour"]]
    far, mid, near = GROUNDS[place["ground"]]
    snowy = place.get("snowy", False)
    wave = place.get("wave", WAVE)
    draw = dice(key)
    stars = "".join(
        f'<circle cx="{10 + next(draw) % 237}" cy="{8 + next(draw) % 97}" r="{(0.9, 1.1, 1.4, 1.7)[next(draw) % 4]}" fill="{SNOW}" '
        f'opacity="{(0.45, 0.65, 0.9)[next(draw) % 3]}"/>' for _ in range(9))
    stands = place["stands"](hour["near"]) if "stands" in place else ""
    if "free" in place and not named:
        stands += place["free"](hour["near"])
    lake = ""
    if place["ground"] == "shore":
        lake = (f'<rect y="178" width="256" height="78" fill="{hour["lake"]}"/>'
                f'<rect y="178" width="256" height="78" fill="url(#{prefix}-colour)" opacity="0.16"/>'
                f'<path d="M24 196 h70 M120 190 h96 M60 210 h120 M150 224 h80 M16 232 h64" stroke="{SNOW}" stroke-opacity="0.22" '
                f'stroke-width="2.5" stroke-linecap="round"/>'
                f'<path d="M0 236 C 70 226, 170 244, 256 232 L 256 256 L 0 256 Z" fill="{hour["near"]}"/>')
    k = MARK_SCALE.get(key, MARK_SCALE_DEFAULT)
    return f"""<defs>
    <linearGradient id="{prefix}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{hour["sky"][0]}"/><stop offset="0.5" stop-color="{hour["sky"][1]}"/><stop offset="0.8" stop-color="{hour["sky"][2]}"/></linearGradient>
    <linearGradient id="{prefix}-colour" x1="0" y1="0" x2="1" y2="0">{GRADIENT}</linearGradient>
    <linearGradient id="{prefix}-rise" gradientUnits="userSpaceOnUse" x1="0" y1="124" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0.85"/><stop offset="0.35" stop-color="#fff" stop-opacity="0.4"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <linearGradient id="{prefix}-warm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF9E7A" stop-opacity="0"/><stop offset="1" stop-color="#FFB98A" stop-opacity="0.55"/></linearGradient>
    <pattern id="{prefix}-rays" width="11" height="256" patternUnits="userSpaceOnUse"><rect width="11" height="256" fill="#fff" opacity="0.5"/><rect x="2" width="3" height="256" fill="#fff"/><rect x="7" width="2" height="256" fill="#fff" opacity="0.8"/></pattern>
    <filter id="{prefix}-ray-blur" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="1.6 0"/></filter>
    <mask id="{prefix}-curtain" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256"><g filter="url(#{prefix}-ray-blur)"><rect x="-8" width="272" height="256" fill="url(#{prefix}-rays)"/></g></mask>
    <mask id="{prefix}-low" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256"><path d="{wave} L 256 0 L 0 0 Z" fill="url(#{prefix}-rise)"/></mask>
    <mask id="{prefix}-high" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256"><path d="{WAVE_HIGH} L 256 0 L 0 0 Z" fill="url(#{prefix}-rise)"/></mask>
    <filter id="{prefix}-shadow" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#030816" flood-opacity="0.5"/></filter>
  </defs>
  <rect width="256" height="256" fill="url(#{prefix}-sky)"/>
  {f'<rect y="120" width="256" height="76" fill="url(#{prefix}-warm)"/>' if hour.get("warm") else ""}{stars}
  <g opacity="{n(hour["aurora"] * 0.45)}" mask="url(#{prefix}-high)"><rect width="256" height="256" fill="url(#{prefix}-colour)"/></g>
  <g opacity="{hour["aurora"]}" mask="url(#{prefix}-low)"><rect width="256" height="256" fill="url(#{prefix}-colour)" mask="url(#{prefix}-curtain)"/></g>
  <path d="{wave}" fill="none" stroke="url(#{prefix}-colour)" stroke-width="3" stroke-linecap="round" opacity="{n(min(1, hour["aurora"] + 0.1))}"/>
  {place["sky"]() if "sky" in place else ""}
  <path d="{far}" fill="{hour["far"]}"/>{f'<path d="{PEAKS_LIT}" fill="{SNOW}" opacity="0.16"/>' if place["ground"] == "peaks" else ""}
  <path d="{mid}" fill="{SNOWFIELD_FAR if snowy else hour["mid"]}"/>{lake}
  {f'<path d="{near}" fill="{SNOWFIELD if snowy else hour["near"]}"/>' if near else ""}{stands}
  <g filter="url(#{prefix}-shadow)" transform="translate(128 {MARK_AT}) scale({k}) translate(-128 -130)">{inner(mark(key), prefix)}</g>"""


def icon(key: str) -> str:
    p = PROJECTS[key]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <!-- {p["name"]}'s icon, written by tools/brand.py: its place as a flat landscape (a sky at its hour of the night, the aurora, its grounds), its mark lifted by a shadow. Full-bleed: the consoles, the stores and the phones round its corners; <image href="icon.svg"> elsewhere rounds them itself. -->
  {landscape(key, "i", named=False)}
</svg>
"""


def console_icon(key: str) -> str:
    """The HOME menu icon of a Switch homebrew: its icon's landscape and mark,
    the name in Sora 700 beneath, as the console's other homebrews show
    theirs."""
    p = PROJECTS[key]
    ink = NIGHT if PLACES[key].get("snowy") else SNOW
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <!-- {p["name"]}'s HOME menu icon (icon.jpg), written by tools/brand.py: its icon's landscape and mark, its name in Sora 700 on the near ground. Everywhere else, icon.svg. -->
  {landscape(key, "c", named=True)}
  <text x="128" y="228" text-anchor="middle" font-family="Sora" font-weight="700" font-size="34" letter-spacing="-0.8" fill="{ink}">{p["name"]}</text>
</svg>
"""


# The marks under 24 px and in one ink, for each product (Boréale's are drawn
# by hand): the mark's frame and drawing, bolder and without the aurora for the
# small one, in one ink with the night left empty for the other (what prints,
# engraves, or Android's themed icon takes). `draw(ink, t)` is the drawing in
# one ink, t the weight added.
def _playguard(ink: str, t: int) -> str:
    return f'<path d="M108 98 L 156 130 L 108 162 Z" fill="{ink}" stroke="{ink}" stroke-width="{10 + t}" stroke-linejoin="round"/>'


def _pulka(ink: str, t: int) -> str:
    return pulka(ink, ink, t)


def _sillage(ink: str, t: int) -> str:
    dots = "M99 158 a5 5 0 1 0 10 0 a5 5 0 1 0 -10 0 Z M119.5 170 a4.5 4.5 0 1 0 9.0 0 a4.5 4.5 0 1 0 -9.0 0 Z M141 156 a5 5 0 1 0 10 0 a5 5 0 1 0 -10 0 Z M110.5 188 a3.5 3.5 0 1 0 7.0 0 a3.5 3.5 0 1 0 -7.0 0 Z M136 184 a4 4 0 1 0 8 0 a4 4 0 1 0 -8 0 Z M161 170 a3 3 0 1 0 6 0 a3 3 0 1 0 -6 0 Z"
    return (f'<path d="M96 66 L 142 66 L 164 88 L 164 136 M92 136 L 92 72 Q 92 66 96 66" fill="none" stroke="{ink}" stroke-width="{10 + t}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{dots}" fill="{ink}"/>')


def _aurore(ink: str, t: int) -> str:
    return (f'<path d="M40 150 C 80 132, 120 150, 150 128 S 196 100, 216 104" fill="none" stroke="{ink}" stroke-width="{10 + t}" stroke-linecap="round"/>'
            f'<path d="M40 216 L 40 200 L 84 164 L 106 184 L 140 146 L 186 192 L 216 172 L 216 216 Z" fill="{ink}"/>')


def _ha(ink: str, t: int) -> str:
    return (f'<rect x="74" y="120" width="108" height="62" rx="14" fill="none" stroke="{ink}" stroke-width="{10 + t}"/>'
            f'<path d="M98 122 L 98 180 M158 122 L 158 180" stroke="{ink}" stroke-width="{8 + t}" stroke-linecap="round"/>')


def _atlas(ink: str, t: int) -> str:
    return (f'<path d="M70 88 L 104 76 L 152 92 L 186 80 L 186 172 L 152 184 L 104 168 L 70 180 Z M104 76 L 104 168 M152 92 L 152 184" fill="none" stroke="{ink}" stroke-width="{12 + t}" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="M128 106 L 132 118 L 144 119 L 135 127 L 138 139 L 128 132 L 118 139 L 121 127 L 112 119 L 124 118 Z" fill="{ink}"/>')


def _bivouac(ink: str, t: int) -> str:
    if not t:
        return bivouac(ink)
    # Under 24 px, the tent alone, larger: the star and the ground would blur.
    return (f'<path d="M128 84 Q 143 142 188 176 L 156 176 Q 134 152 128 120 Q 122 152 100 176 L 68 176 Q 113 142 128 84 Z" fill="{ink}" stroke="{ink}" stroke-width="{4 + t}" stroke-linejoin="round"/>')


# frame, how it is drawn (a path, or Aurore's rounded square), the drawing,
# a transform for the drawing and the frame together.
SMALL = {
    "playguard": (SHIELD, _playguard, 'transform="translate(128 130) scale(1.3) translate(-128 -130)"'),
    "pulka": (SQUARE, _pulka, ""),
    "sillage": (SQUARE, _sillage, ""),
    "aurore": (None, _aurore, ""),
    "ha": (HOUSE, _ha, ""),
    "atlas": (SQUARE, _atlas, ""),
    "bivouac": (SQUARE, _bivouac, ""),
}
AURORE_FRAME = 'x="42" y="42" width="172" height="172" rx="34"'


def _frame(key: str, fill: str, stroke: str, width: int) -> str:
    frame = SMALL[key][0]
    attrs = f'fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"'
    return f"<rect {AURORE_FRAME} {attrs}/>" if frame is None else f'<path d="{frame}" {attrs}/>'


def _clip(key: str, body: str) -> str:
    """Aurore's mountains stay inside its pane."""
    return f'<g clip-path="url(#pane)">{body}</g>' if key == "aurore" else body


def mark_small(key: str) -> str:
    """The mark under 24 px (favicons): a heavier frame, a heavier drawing, no aurora."""
    _, draw, _ = SMALL[key]
    transform = 'transform="translate(128 130) scale(1.15) translate(-128 -130)"' if key == "playguard" else ""
    name = PROJECTS[key]["name"]
    pane = '<clipPath id="pane"><rect x="50" y="50" width="156" height="156" rx="26"/></clipPath>' if key == "aurore" else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <!-- {name}'s mark under 24 px (favicons), written by tools/brand.py: a heavier frame and drawing than the mark's, no aurora. -->
  <defs><linearGradient id="colour" x1="0" y1="0" x2="1" y2="1">{DIAGONAL}</linearGradient>{pane}</defs>
  <g {transform}>
  {_frame(key, NIGHT, "url(#colour)", 26)}
  {_clip(key, draw(SNOW, 5))}
  </g>
</svg>
"""


def mark_mono(key: str, ink: str, label: str) -> str:
    """The mark in one ink, the night left empty."""
    _, draw, transform = SMALL[key]
    name = PROJECTS[key]["name"]
    pane = '<defs><clipPath id="pane"><rect x="50" y="50" width="156" height="156" rx="26"/></clipPath></defs>' if key == "aurore" else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <!-- {name}'s mark in one colour ({label}), written by tools/brand.py, for what prints or engraves one ink and for Android's themed icon: the frame and the drawing, the night left empty. -->
  {pane}
  <g {transform}>
  {_frame(key, "none", ink, 16)}
  {_clip(key, draw(ink, 0))}
  </g>
</svg>
"""


def wordmark(key: str, light: bool) -> str:
    """The name in Sora 700, underlined by the aurora: snow for the night, the
    night for light grounds. 360 × 88 units, a transparent ground."""
    p = PROJECTS[key]
    ink, ground = (ABYSS, "light grounds") if light else (SNOW, "the night")
    size = 60 if len(p["name"]) <= 10 else 40
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="176" viewBox="0 0 360 88">
  <!-- {p["name"]}'s wordmark for {ground}, written by tools/brand.py: the name in Sora 700, underlined by the aurora's colours. -->
  <defs><linearGradient id="w-word" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{AURORA}"/><stop offset="0.55" stop-color="{ICE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient></defs>
  <text x="180" y="56" text-anchor="middle" font-family="Sora" font-weight="700" font-size="{size}" letter-spacing="-1.5" fill="{ink}">{p["name"]}</text>
  <rect x="150" y="80" width="60" height="4" rx="2" fill="url(#w-word)"/>
</svg>
"""


def inner(svg: str, prefix: str) -> str:
    """A drawing's body, its ids made unique so several share one file."""
    body = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    for name in sorted(set(re.findall(r'id="([^"]+)"', body))):
        body = body.replace(f'id="{name}"', f'id="{prefix}-{name}"').replace(f"url(#{name})", f"url(#{prefix}-{name})")
    return body.strip()


def mark(key: str) -> str:
    return (BRANDING / key / "mark.svg").read_text(encoding="utf-8")


def by_boreale(right: int, y: int, tool: bool = False) -> str:
    """Boréale's mark and name in a pill, its right edge at right: "by
    Boréale" for a product, "part of Boréale" for a tool."""
    words, w = ("part of", 236) if tool else ("by", 192)
    return (f'<g transform="translate({right - w} {y})">'
            f'<rect width="{w}" height="52" rx="26" fill="{NIGHT}" stroke="#22324F" stroke-width="2"/>'
            f'<svg x="12" y="8" width="36" height="36" viewBox="0 0 256 256">{inner(mark("boreale"), "b")}</svg>'
            f'<text x="58" y="34" font-family="Sora" font-weight="400" font-size="20" fill="{MIST}">{words} <tspan font-weight="700" fill="{SNOW}">Boréale</tspan></text></g>')


def banner(key: str) -> str:
    p = PROJECTS[key]
    pill = "" if key == "boreale" else by_boreale(1252, 28, p.get("tool", False))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="320" viewBox="0 0 1280 320">
  <!-- {p["name"]}'s README banner, written by tools/brand.py: the night, the aurora, its mark, its name, what it does, and Boréale's mark and name in a pill. Sora. -->
  <defs>
    <linearGradient id="word" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{AURORA}"/><stop offset="0.55" stop-color="{ICE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
    <linearGradient id="c1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AURORA}" stop-opacity="0"/><stop offset="1" stop-color="{AURORA}" stop-opacity="0.3"/></linearGradient>
    <linearGradient id="c2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ICE}" stop-opacity="0"/><stop offset="1" stop-color="{ICE}" stop-opacity="0.22"/></linearGradient>
    <linearGradient id="c3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0.24"/></linearGradient>
    <filter id="soft"><feGaussianBlur stdDeviation="12"/></filter>
  </defs>
  <rect width="1280" height="320" rx="24" fill="{ABYSS}"/>
  <g filter="url(#soft)">
    <path d="M0 170 C 220 110, 420 190, 640 130 S 1040 80, 1280 120 L 1280 10 C 1040 -10, 860 60, 640 30 S 220 0, 0 60 Z" fill="url(#c1)"/>
    <path d="M0 130 C 260 90, 480 150, 700 110 S 1080 60, 1280 90 L 1280 0 L 0 0 Z" fill="url(#c2)"/>
    <path d="M0 100 C 300 60, 520 120, 760 80 S 1100 40, 1280 60 L 1280 0 L 0 0 Z" fill="url(#c3)"/>
  </g>
  <g fill="{SNOW}"><circle cx="80" cy="40" r="1.4" opacity="0.7"/><circle cx="300" cy="28" r="1.2" opacity="0.5"/><circle cx="520" cy="54" r="1.6" opacity="0.7"/><circle cx="760" cy="22" r="1.1" opacity="0.5"/><circle cx="980" cy="48" r="1.5" opacity="0.7"/><circle cx="1180" cy="30" r="1.2" opacity="0.6"/></g>
  <svg x="72" y="76" width="168" height="168" viewBox="0 0 256 256">{inner(mark(key), "m")}</svg>
  <text x="276" y="172" font-family="Sora" font-weight="700" font-size="76" letter-spacing="-2.5" fill="{SNOW}">{p["name"]}</text>
  <rect x="280" y="192" width="72" height="5" rx="2.5" fill="url(#word)"/>
  <text x="278" y="236" font-family="Sora" font-weight="300" font-size="28" fill="{SNOW}">{p["tagline"]}</text>
  {pill}
</svg>
"""


def social(key: str) -> str:
    p = PROJECTS[key]
    line = html.escape(p["tagline"], quote=False)
    wave = "M0 330 C 220 220, 440 360, 700 270 S 1100 180, 1280 230"
    pill = "" if key == "boreale" else by_boreale(1240, 572, p.get("tool", False))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640">
  <!-- {p["name"]}'s social preview (1280 × 640: GitHub's Settings › General), written by tools/brand.py: the aurora's curtain over the night, the icon, the name, what it does, what it has, and Boréale's pill. Sora. -->
  <defs>
    <linearGradient id="s-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A1020"/><stop offset="1" stop-color="#141B2E"/></linearGradient>
    <linearGradient id="s-word" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{AURORA}"/><stop offset="0.55" stop-color="{ICE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
    <linearGradient id="s-colour" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{AURORA}" stop-opacity="0"/><stop offset="0.25" stop-color="{AURORA}"/><stop offset="0.65" stop-color="{ICE}"/><stop offset="0.9" stop-color="{VIOLET}"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>
    <linearGradient id="s-rise" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0.9"/><stop offset="0.3" stop-color="#fff" stop-opacity="0.5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <pattern id="s-rays" width="14" height="640" patternUnits="userSpaceOnUse"><rect width="14" height="640" fill="#fff" opacity="0.5"/><rect x="3.5" width="6.3" height="640" fill="#fff"/></pattern>
    <filter id="s-soft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="4.2 2"/></filter>
    <filter id="s-line" x="-10%" y="-100%" width="120%" height="300%"><feGaussianBlur stdDeviation="6"/></filter>
    <mask id="s-rays-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="1280" height="640"><rect width="1280" height="640" fill="url(#s-rays)" filter="url(#s-soft)"/></mask>
    <mask id="s-fade" maskUnits="userSpaceOnUse" x="0" y="0" width="1280" height="640"><path d="{wave} L 1280 0 L 0 0 Z" fill="url(#s-rise)"/></mask>
    <clipPath id="s-tile"><rect x="560" y="110" width="160" height="160" rx="36"/></clipPath>
  </defs>
  <rect width="1280" height="640" fill="url(#s-sky)"/>
  <g opacity="0.55">
    <g mask="url(#s-fade)"><rect width="1280" height="640" fill="url(#s-colour)" mask="url(#s-rays-mask)"/></g>
    <path d="{wave}" fill="none" stroke="url(#s-colour)" stroke-width="10" filter="url(#s-line)"/>
    <path d="{wave}" fill="none" stroke="url(#s-colour)" stroke-width="2.5" opacity="0.8"/>
  </g>
  <g fill="{SNOW}">
    <circle cx="140" cy="60" r="1.6" opacity="0.7"/><circle cx="1130" cy="70" r="1.4" opacity="0.8"/>
    <circle cx="1200" cy="520" r="1.2" opacity="0.6"/><circle cx="90" cy="560" r="1.2" opacity="0.5"/>
    <circle cx="640" cy="40" r="1.3" opacity="0.6"/><circle cx="980" cy="600" r="1" opacity="0.5"/>
  </g>
  <g clip-path="url(#s-tile)"><svg x="560" y="110" width="160" height="160" viewBox="0 0 256 256">{inner(icon(key), "i")}</svg></g>
  <text x="640" y="400" text-anchor="middle" font-family="Sora" font-weight="700" font-size="104" letter-spacing="-2.5" fill="{SNOW}">{p["name"]}</text>
  <rect x="580" y="424" width="120" height="5" rx="2.5" fill="url(#s-word)"/>
  <text x="640" y="484" text-anchor="middle" font-family="Sora" font-size="30" fill="{MIST}">{line}</text>
  <text x="640" y="548" text-anchor="middle" font-family="Sora" font-size="22" fill="#6F7E99">{p["features"]}</text>
  {pill}
</svg>
"""


# The colours and fonts as data (branding/tokens.json, `schema` 1) and as CSS
# variables (branding/tokens.css), for the sites and themes that read them
# instead of copying the codes. Grounds and inks, with their contrast.
COLOURS = {
    "abyss": ABYSS, "night": NIGHT, "snow": SNOW, "mist": MIST,
    "aurora": AURORA, "ice": ICE, "violet": VIOLET,
}
FONTS = {
    "display": "Sora", "text": "Figtree", "mono": "JetBrains Mono",
}
PAIRS = [  # (ink, ground): what is allowed to sit on what
    ("snow", "abyss"), ("snow", "night"), ("mist", "abyss"), ("mist", "night"),
    ("aurora", "abyss"), ("aurora", "night"), ("ice", "abyss"), ("ice", "night"),
    ("violet", "abyss"), ("violet", "night"), ("abyss", "snow"), ("abyss", "aurora"),
]


def luminance(hex_colour: str) -> float:
    def channel(v: int) -> float:
        c = v / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(ink: str, ground: str) -> float:
    a, b = sorted((luminance(COLOURS[ink]), luminance(COLOURS[ground])), reverse=True)
    return (a + 0.05) / (b + 0.05)


def tokens_json() -> str:
    import json
    data = {
        "schema": 1,
        "colours": COLOURS,
        "gradient": {"direction": "135deg", "stops": [[AURORA, 0], [ICE, 0.65], [VIOLET, 1]]},
        "fonts": FONTS,
        "contrast": [
            {"ink": i, "ground": g, "ratio": round(contrast(i, g), 2),
             "text": "AAA" if contrast(i, g) >= 7 else "AA" if contrast(i, g) >= 4.5 else "large only" if contrast(i, g) >= 3 else "no"}
            for i, g in PAIRS
        ],
        "projects": [k for k, p in PROJECTS.items() if not p.get("tool")],
    }
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def tokens_css() -> str:
    lines = [f"  --{name}: {value};" for name, value in COLOURS.items()]
    lines.append(f"  --gradient: linear-gradient(135deg, {AURORA} 0%, {ICE} 65%, {VIOLET} 100%);")
    lines += [f'  --font-{role}: "{name}", system-ui, sans-serif;' if role != "mono" else f'  --font-{role}: "{name}", ui-monospace, monospace;'
              for role, name in FONTS.items()]
    return ("/* Boréale's colours and fonts, written by tools/brand.py (branding/tokens.json holds the same). */\n"
            ":root {\n" + "\n".join(lines) + "\n}\n")


def loader() -> str:
    """The aurora's loading animation (branding/aurora-loader.svg): three
    curtains of the gradient swaying over a line, 3 s loop, no script, on a
    transparent ground. Under prefers-reduced-motion it stands still."""
    def band(y: int, op: float, dur: str, delay: str) -> str:
        a = f"M0 {y} C 50 {y - 40}, 90 {y + 40}, 128 {y} S 206 {y - 40}, 256 {y}"
        b = f"M0 {y} C 50 {y + 40}, 90 {y - 40}, 128 {y} S 206 {y + 40}, 256 {y}"
        return (f'<path d="{a}" fill="none" stroke="url(#g)" stroke-width="22" stroke-linecap="round" opacity="{op}">'
                f'<animate attributeName="d" dur="{dur}" begin="{delay}" repeatCount="indefinite" calcMode="spline" '
                f'keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" values="{a};{b};{a}"/></path>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-label="Loading">\n'
        "<!-- SPDX-License-Identifier: GPL-3.0-or-later. Written by tools/brand.py. -->\n"
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{AURORA}"/>'
        f'<stop offset="0.65" stop-color="{ICE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient></defs>\n'
        + band(104, 0.45, "3s", "0s") + "\n" + band(128, 0.8, "3s", "-1s") + "\n" + band(152, 0.45, "3s", "-2s") + "\n"
        "<style>@media (prefers-reduced-motion: reduce) { animate { display: none } }</style>\n</svg>\n")


def outputs() -> dict[Path, str]:
    files: dict[Path, str] = {BRANDING / "tokens.json": tokens_json(), BRANDING / "tokens.css": tokens_css(),
                                  BRANDING / "aurora-loader.svg": loader()}
    for key in PROJECTS:
        d = BRANDING / key
        if not PROJECTS[key].get("tool"):
            files[d / "icon.svg"] = icon(key)
            files[d / "wordmark.svg"] = wordmark(key, light=False)
            files[d / "wordmark-light.svg"] = wordmark(key, light=True)
        if PROJECTS[key].get("console"):
            files[d / "icon-console.svg"] = console_icon(key)
        if key in SMALL:
            files[d / "mark-small.svg"] = mark_small(key)
            files[d / "mark-mono-white.svg"] = mark_mono(key, "#FFFFFF", "white")
            files[d / "mark-mono-black.svg"] = mark_mono(key, "#000000", "black")
        files[d / "banner.svg"] = banner(key)
        if key not in SITED:
            files[d / "social-preview.svg"] = social(key)
    return files


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = []
    for path, text in outputs().items():
        rel = path.relative_to(ROOT)
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(str(rel))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(rel)
    if stale:
        print("Not up to date (python3 tools/brand.py):\n  " + "\n  ".join(stale), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
