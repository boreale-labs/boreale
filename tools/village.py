"""The scene of the home page: a village on the shore, one place for each of
Boréale's projects, and two constellations over it (site/README.md, "The
village"). The sky, the mountains and the lake are boreale-site's
(boreale_site/landscape.py); this draws what stands before them, in its
coordinates (1440 by 660, standing on HORIZON) and its colours, which follow
the theme.

Each place is a group `at-<project>`: site.css lights its `lit` halo when the
project's link, laid over the drawing (places()), is under the pointer or has
the focus.
"""
import html

from boreale_site import landscape

G = landscape.HORIZON
# The village from left to right, then the sky: the middle of each place, the
# top of what is drawn, its width. site.css has each link's box (.to-<key>).
ORDER = ("bridge", "lantern", "playguard", "pulka", "ha", "sdk", "atlas", "aurore")


def _place(key: str, x: float, y: float, reach: float, drawing: str) -> str:
    """A project's place, its light behind it: the one it always has, and the
    one its link turns on."""
    light = landscape.glow(x, y, reach)
    if key == "lantern":
        light = f'<g class="s-flame">{light}</g>'
    return (f'<g class="at at-{key}">{light}<g class="lit">{landscape.glow(x, y, reach * 1.5)}</g>'
            f'{drawing}</g>')


def _bridge() -> str:
    """One low span from the far bank to the village, three lamps on its rail."""
    def deck(t, up=0.0):  # a point of the deck's curve
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        return 20 * a + 110 * b + 320 * c + 410 * d, 474 * a + 414 * b + 414 * c + 474 * d - up

    posts = "".join("M{:.1f} {:.1f}V{:.1f}".format(*deck(k / 12), deck(k / 12, 20)[1]) for k in range(1, 12))
    lamps = ""
    for t in (0.2, 0.5, 0.8):
        x, y = deck(t, 20)
        lamps += (landscape.glow(round(x, 1), round(y - 16, 1), 46)
                  + f'<path class="v-line" d="M{x:.1f} {y:.1f}v-12"/><circle class="s-window" cx="{x:.1f}" cy="{y - 17:.1f}" r="6"/>')
    return ('<path class="s-build" d="M20 474C110 414 320 414 410 474V492H372C310 434 120 434 58 492H20Z"/>'
            f'<path class="v-line" d="M20 454C110 394 320 394 410 454"/><path class="v-line" d="{posts}"/>{lamps}')


def _lantern(x: float) -> str:
    """A lantern on its post, taller than a person, where the path begins."""
    return (f'<path class="v-post" d="M{x - 30} {G}V374q0-28 28-28h2v8"/>'
            f'<path class="s-build" d="M{x - 36} {G}v-8h12v8z"/>'
            f'<path class="s-build" d="M{x - 20} 370L{x - 8} 354H{x + 8}L{x + 20} 370Z"/>'
            f'<path class="s-window" d="M{x - 14} 370h28v40h-28z"/>'
            f'<path class="s-build" d="M{x - 17} 368h5v44h-5zM{x + 12} 368h5v44h-5zM{x - 20} 408h40v8h-40z"/>')


def _cabin(x: float) -> str:
    """PlayGuard's: a cabin that is all roof, its front of glass."""
    return (landscape.smoke(x + 48, 348)
            + f'<path class="s-build" d="M{x + 40} 350h17v84h-17z"/>'
            f'<path class="s-build" d="M{x} 340L{x - 88} {G}H{x + 88}Z"/>'
            f'<path class="s-window" d="M{x} 378L{x - 58} 474H{x + 58}Z"/>'
            f'<path class="s-build" d="M{x - 3} 376h6v64h-6zM{x - 46} 430h92v6h-92zM{x - 18} 434h36v52h-36zM{x - 40} 434h5v42h-5zM{x + 35} 434h5v42h-5z"/>'
            f'<path class="s-build-2" d="M{x} 328L{x - 98} {G}H{x - 82}L{x} 354 {x + 82} {G}H{x + 98}Z"/>')


def _sled(x: float) -> str:
    """Pulka's: the low sled of its mark, loaded with game cases."""
    return (f'<path class="s-build-2" d="M{x - 2} 424l25-7 13 49-25 7z"/>'
            f'<path class="s-build" d="M{x - 48} 408h40q5 0 5 5v55h-50v-55q0-5 5-5z"/>'
            f'<path class="s-window" d="M{x - 36} 422l24 14-24 14z"/>'
            f'<path class="v-hull" d="M{x - 62} 474H{x + 34}C{x + 58} 474 {x + 68} 458 {x + 68} 434"/>'
            f'<path class="v-line" d="M{x - 40} 482H{x + 30}M{x + 68} 438q22 24 40 42"/>')


def _house(x: float) -> str:
    """Home Assistant's: a house of several rooms, most of them lit."""
    return (f'<path class="s-build" d="M{x - 84} 404h168v82h-168zM{x - 38} 346h110v60h-110z"/>'
            f'<path class="s-build-2" d="M{x - 94} 396h190v9h-190zM{x - 48} 338h132v9h-132z"/>'
            f'<path class="s-window" d="M{x - 68} 422h30v40h-30zM{x - 34} 422h30v40h-30zM{x + 40} 422h28v28h-28zM{x - 24} 360h36v24h-36z"/>'
            f'<path class="s-build-2" d="M{x + 28} 360h30v24h-30zM{x + 8} 426h22v60h-22z"/>'
            # Upstairs, somebody comes and goes (site.css).
            f'<path class="s-window upstairs" d="M{x + 28} 360h30v24h-30z"/>')


def _workshop(x: float) -> str:
    """The SDK's: a workshop, its door open on the lantern being made."""
    teeth = "".join(f"V388L{x - 90 + 60 * k} 424" for k in (1, 2, 3))
    return (f'<path class="s-build" d="M{x + 62} 352h15v70h-15z"/>'
            f'<path class="s-build" d="M{x - 90} {G}{teeth}V{G}Z"/>'
            f'<path class="s-window" d="M{x - 76} 438h34v20h-34zM{x + 42} 438h34v20h-34zM{x - 26} 436h52v50h-52z"/>'
            f'<path class="s-build" d="M{x - 61} 438h4v20h-4zM{x + 57} 438h4v20h-4z'
            f'M{x - 12} 476h24v10h-24zM{x - 9} 474v-16l5-7h8l5 7v16z"/>')


def _stars(points, lines) -> str:
    return (f'<path class="v-link" d="{lines}"/>'
            + "".join(f'<circle class="v-star" cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in points))


def _sky() -> str:
    """Atlas and Aurore, which stand under all the others: a game controller,
    and the same horizon across a large screen and a small one."""
    pad = [(150, 88, 3.5), (184, 74, 2.5), (246, 74, 3), (280, 88, 2.5), (306, 150, 4), (284, 170, 2.5), (254, 138, 3),
           (176, 138, 2.5), (146, 170, 3), (124, 150, 2.5)]
    outline = "M" + "L".join(f"{x} {y}" for x, y, _ in pad) + "Z"
    screens = [(1142, 76, 4), (1258, 76, 2.5), (1258, 146, 3), (1142, 146, 2.5), (1284, 92, 2.5), (1316, 92, 3), (1316, 146, 2.5), (1284, 146, 3.5)]
    return (f'<g class="at at-atlas">{_stars(pad + [(182, 106, 3), (246, 100, 2.5), (258, 114, 2.5)], outline)}</g>'
            f'<g class="at at-aurore">{_stars(screens, "M1142 76H1258V146H1142ZM1284 92H1316V146H1284ZM1142 126C1176 106 1200 134 1258 112M1284 126C1294 116 1304 130 1316 118")}</g>')


def _pines(*trees) -> str:
    return "".join(landscape.pine(x, height) for x, height in trees)


def scene(label: str) -> str:
    """The village, and its smaller one for a phone: the lantern, the cabin and the sled."""
    wide = (_sky()
            + _pines((-64, 122), (-28, 78), (506, 96), (534, 62), (706, 84), (924, 132), (1100, 74), (1122, 118), (1346, 92), (1384, 142), (1418, 86))
            + _place("bridge", 215, 420, 60, _bridge())
            + _place("lantern", 430, 390, 104, _lantern(430))
            + _place("playguard", 620, 436, 130, _cabin(620))
            + _place("pulka", 796, 438, 74, _sled(796))
            + _place("ha", 1000, 430, 130, _house(1000))
            + _place("sdk", 1225, 456, 110, _workshop(1225)))
    phone = (_pines((548, 70), (716, 92), (934, 74), (958, 140), (990, 104), (1022, 66))
             + _place("lantern", 490, 390, 104, _lantern(490))
             + _place("playguard", 636, 436, 130, _cabin(636))
             + _place("pulka", 804, 438, 74, _sled(804)))
    land = landscape.shore(-420, 190) + landscape.shore(250, 1500)
    return landscape.scene(wide, label, ground=land, phone=phone, css="village")


def places(names: dict, texts: dict, urls: dict, label: str) -> str:
    """The links over the drawing, one to a place, in its reading order: the
    project's name under it, and what it is when it is pointed at. Only where
    the whole village shows (site.css); the list under it has them all too."""
    links = "".join(f'<li class="to-{key}"><a href="{html.escape(urls[key], quote=True)}"><strong>{names[key]}</strong>'
                    f'<small>{texts[key]}</small></a></li>' for key in ORDER)
    return f'<nav class="places" aria-label="{html.escape(label, quote=True)}"><ul>{links}</ul></nav>'
