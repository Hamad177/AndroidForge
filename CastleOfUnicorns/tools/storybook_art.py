"""Storybook art for the Castle of Unicorns videos: friends, props and backgrounds as SVG strings.

Style rules (matching Starline, see starline_art.py): soft pastel fills, a slightly darker outline
of the same hue at 2.5 px, round caps, big dark eyes with a white shine and pink cheeks.
Characters use a 200x200 viewBox with their feet at the bottom centre (100,196).
"""

import math

EYE = "#3d2f55"


def ell(cx, cy, rx, ry, fill, stroke=None, w=2.5, extra=""):
    s = f' stroke="{stroke}" stroke-width="{w}"' if stroke else ""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{s} {extra}/>'


def path(d, fill="none", stroke=None, w=2.5, extra=""):
    s = f' stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


def face(x, y, gap, r=6.5, cheek="#ffb7c5", smile=True):
    """Two shiny eyes, rosy cheeks and a small smile centred on (x, y)."""
    out = ""
    for dx in (-gap / 2, gap / 2):
        out += ell(x + dx, y, r, r * 1.15, EYE) + ell(x + dx + r * .35, y - r * .4, r * .38, r * .38, "#fff")
        out += ell(x + dx * 1.55, y + r * 2, r * 1.1, r * .7, cheek, extra='opacity=".75"')
    if smile:
        out += path(f"M{x - 6},{y + r * 2.1} Q{x},{y + r * 2.9} {x + 6},{y + r * 2.1}", stroke=EYE, w=2.2)
    return out


def svg(inner, vb="0 0 200 200"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{inner}</svg>'


# ------------------------------------------------------------------ friends

def bunny(fur="#fffaf5", line="#e3cfd8", glasses=False, shawl=False):
    i = ""
    for side in (-1, 1):  # long ears with pink insides
        i += f'<g transform="rotate({side * 12} 100 70)">' + ell(100 + side * 20, 38, 13, 38, fur, line) + ell(100 + side * 20, 42, 6, 27, "#ffc9d8") + "</g>"
    i += ell(100, 152, 46, 42, fur, line)                       # body
    i += ell(146, 168, 12, 11, "#fff", line)                     # fluffy tail
    i += ell(76, 190, 18, 9, fur, line) + ell(124, 190, 18, 9, fur, line)  # feet
    i += ell(100, 96, 40, 36, fur, line)                         # head
    i += face(100, 94, 30)
    i += ell(100, 104, 5, 3.6, "#ff9fb8")                        # nose
    if glasses:
        i += f'<circle cx="85" cy="94" r="12" fill="none" stroke="#b48be8" stroke-width="3"/><circle cx="115" cy="94" r="12" fill="none" stroke="#b48be8" stroke-width="3"/>'
        i += path("M97,94 L103,94", stroke="#b48be8", w=3)
    if shawl:
        i += path("M60,128 Q100,160 140,128 L134,146 Q100,170 66,146 Z", "#ff9ecf", "#e07fb0")
    return svg(i)


def owl():
    i = path("M58,52 L66,28 L80,48 Z", "#b59ad6", "#9b7fc4") + path("M142,52 L134,28 L120,48 Z", "#b59ad6", "#9b7fc4")  # ear tufts
    i += ell(100, 118, 60, 74, "#c8b0ea", "#9b7fc4")             # body
    i += ell(100, 136, 38, 50, "#f8efff")                        # belly
    for k in range(3):
        for j in (-1, 1):
            i += path(f"M{100 + j * 14 - 8},{120 + k * 18} q8,8 16,0", stroke="#d9c9f0", w=2)
    i += ell(45, 128, 14, 36, "#b59ad6", "#9b7fc4", extra='transform="rotate(12 45 128)"')   # wings
    i += ell(155, 128, 14, 36, "#b59ad6", "#9b7fc4", extra='transform="rotate(-12 155 128)"')
    for x in (78, 122):  # big round eyes
        i += ell(x, 78, 22, 22, "#fff", "#9b7fc4") + ell(x + 2, 80, 11, 12, EYE) + ell(x + 6, 75, 4, 4, "#fff")
    i += path("M93,94 L107,94 L100,108 Z", "#ffb36b", "#e8924a")   # beak
    i += ell(70, 104, 8, 5, "#ffb7c5", extra='opacity=".7"') + ell(130, 104, 8, 5, "#ffb7c5", extra='opacity=".7"')
    i += path("M80,190 l-6,6 M86,190 l0,6 M114,190 l0,6 M120,190 l6,6", stroke="#e8924a", w=3)
    return svg(i)


def badger():
    i = ell(100, 150, 52, 44, "#c3bdd3", "#9e96b5")              # body
    i += ell(100, 158, 30, 30, "#f1edf8")                        # tummy
    i += ell(72, 190, 16, 8, "#8f88a8") + ell(128, 190, 16, 8, "#8f88a8")
    i += ell(68, 62, 12, 11, "#c3bdd3", "#9e96b5") + ell(132, 62, 12, 11, "#c3bdd3", "#9e96b5")  # ears
    i += ell(100, 96, 46, 38, "#c3bdd3", "#9e96b5")              # head
    i += path("M100,58 C88,70 86,96 92,122 L108,122 C114,96 112,70 100,58 Z", "#fff")  # white stripe
    i += ell(76, 92, 13, 18, "#6f6788", extra='transform="rotate(-20 76 92)"') + ell(124, 92, 13, 18, "#6f6788", extra='transform="rotate(20 124 92)"')
    for x in (78, 122):
        i += ell(x, 92, 5.5, 6.5, "#fff") + ell(x, 93, 4, 4.8, EYE)
    i += ell(100, 118, 8, 6, "#ff9fb8") + path("M93,126 Q100,132 107,126", stroke=EYE, w=2.2)
    i += ell(68, 112, 8, 5, "#ffb7c5", extra='opacity=".7"') + ell(132, 112, 8, 5, "#ffb7c5", extra='opacity=".7"')
    return svg(i)


def turtle():
    i = ell(40, 156, 22, 18, "#c9efb5", "#8fcf90") + ell(160, 178, 16, 12, "#c9efb5", "#8fcf90")  # legs
    i += ell(62, 182, 16, 12, "#c9efb5", "#8fcf90")
    i += path("M30,160 C30,96 66,72 104,72 C142,72 172,100 172,160 Z", "#9be7c9", "#5fbf98")     # shell
    for d in ("M70,100 L98,90 L122,104 L118,132 L86,136 L66,124 Z", "M44,150 L66,124 L86,136 L80,160", "M122,104 L150,112 L160,150 M118,132 L132,160"):
        i += path(d, "none", "#5fbf98", 3)
    i += path("M24,160 L178,160", stroke="#5fbf98", w=5)
    i += ell(178, 122, 28, 26, "#c9efb5", "#8fcf90")             # head peeking out (right)
    i += ell(172, 116, 5.5, 6.5, EYE) + ell(186, 116, 5.5, 6.5, EYE) + ell(174, 113, 2, 2, "#fff") + ell(188, 113, 2, 2, "#fff")
    i += ell(166, 130, 6, 4, "#ffb7c5", extra='opacity=".75"') + path("M172,132 Q180,138 188,132", stroke=EYE, w=2.2)
    return svg(f'<g transform="translate(-16,0)">{i}</g>')


def squirrel():
    i = path("M58,176 C10,170 8,96 46,70 C70,54 92,74 78,96 C66,114 74,142 92,152 Z", "#ffab73", "#e8874f")  # tail
    i += path("M38,96 C50,84 66,86 70,96", stroke="#ffd0a8", w=4)
    i += ell(112, 150, 38, 40, "#ffbc8a", "#e8874f")             # body
    i += ell(116, 158, 22, 26, "#fff3e6")
    i += ell(96, 190, 14, 7, "#e8874f") + ell(132, 190, 14, 7, "#e8874f")
    i += path("M92,64 L96,38 L110,60 Z", "#ffbc8a", "#e8874f") + path("M134,60 L146,38 L148,66 Z", "#ffbc8a", "#e8874f")
    i += ell(122, 88, 34, 30, "#ffbc8a", "#e8874f")
    i += face(124, 86, 26, r=6)
    i += ell(124, 96, 4.5, 3.4, "#c46a4a")
    return svg(i)


def fox():
    i = path("M60,170 C18,176 6,128 30,104 C44,92 62,104 58,122 C54,140 62,156 80,160 Z", "#ff9a5c", "#e07a3e")  # tail
    i += path("M30,104 C22,116 22,128 28,138 C36,126 42,114 44,100 Z", "#fff6ec")                         # tail tip
    i += ell(108, 150, 40, 42, "#ffa66b", "#e07a3e")
    i += ell(112, 160, 22, 26, "#fff6ec")
    i += ell(92, 190, 14, 7, "#8a5a4a") + ell(128, 190, 14, 7, "#8a5a4a")
    for side in (-1, 1):  # pointy ears with dark tips
        x = 112 + side * 26
        i += path(f"M{x - 13},70 L{x + side * 4},24 L{x + 13},70 Z", "#ffa66b", "#e07a3e")
        i += path(f"M{x - 4},44 L{x + side * 4},24 L{x + 6},44 Z", "#8a5a4a")
    i += path("M70,84 C78,56 146,56 154,84 C152,110 130,122 112,124 C94,122 72,110 70,84 Z", "#ffa66b", "#e07a3e")
    i += path("M82,96 C94,104 102,116 112,124 C122,116 130,104 142,96 C136,116 122,128 112,128 C102,128 88,116 82,96 Z", "#fff6ec")
    i += face(112, 86, 30, r=6)
    i += ell(112, 112, 5, 3.6, EYE)
    return svg(i)


FRIENDS = {"bunny": bunny, "owl": owl, "badger": badger, "turtle": turtle, "squirrel": squirrel, "fox": fox}

# ------------------------------------------------------------------ props

def cloud(fill="#ffffff", shade="#e8defa"):
    d = "M30,120 C10,120 6,92 28,86 C26,60 58,48 76,64 C86,36 130,36 140,62 C160,52 186,66 180,90 C198,96 196,122 174,122 Z"
    return svg(path(d, fill, shade, 3) + path("M40,112 C80,124 140,124 170,112", stroke=shade, w=3), "0 0 200 140")


def cupcake():
    i = path("M22,70 L178,70 L160,190 L40,190 Z", "#fff3d6", "#e8c88f", 4)
    for x in range(40, 170, 22):
        i += path(f"M{x},74 L{x + 6},186", stroke="#f2d9a8", w=4)
    i += path("M14,76 C0,40 40,18 60,30 C70,0 130,0 140,30 C160,18 200,40 186,76 Z", "#ff9ecf", "#e07fb0", 4)
    i += ell(100, 18, 18, 18, "#6b6fd6", "#4b4fb6", 3) + ell(94, 12, 5, 5, "#fff", extra='opacity=".7"')
    for x, y in ((50, 50), (90, 42), (130, 52), (70, 62), (150, 62)):
        i += ell(x, y, 4, 2, "#fff6c9")
    return svg(i)


def acorn():
    i = ell(100, 120, 50, 58, "#d9a067", "#b07a45", 4)
    i += path("M44,96 C44,58 156,58 156,96 C130,106 70,106 44,96 Z", "#a8754a", "#86592f", 4)
    i += path("M100,62 L104,40", stroke="#86592f", w=8)
    i += ell(82, 128, 10, 18, "#f0c48e", extra='opacity=".6"')
    return svg(i)


def envelope(color="#ffc2dd", line="#e07fb0"):
    i = path("M10,40 L190,40 L190,150 L10,150 Z", color, line, 4)
    i += path("M10,40 L100,104 L190,40", "none", line, 4)
    i += path("M100,94 c-8,-12 -24,-4 -16,8 l16,14 l16,-14 c8,-12 -8,-20 -16,-8 Z", "#ff6fae")
    return svg(i, "0 0 200 190")


def kite():
    i = path("M100,10 L170,90 L100,190 L30,90 Z", "#fff", "#c49be6", 4)
    cols = ["#ff9ecf", "#ffc2a1", "#ffe27a", "#9be7c9", "#9fd3ff", "#c7a8ff"]
    for k, c in enumerate(cols):  # rainbow stripes clipped to the diamond
        i += f'<path d="M{30 + k * 23.3},0 L{53.3 + k * 23.3},0 L{53.3 + k * 23.3},200 L{30 + k * 23.3},200 Z" fill="{c}" clip-path="url(#kc)"/>'
    i = '<defs><clipPath id="kc"><path d="M100,10 L170,90 L100,190 L30,90 Z"/></clipPath></defs>' + i
    i += path("M100,10 L100,190 M30,90 L170,90", stroke="#ffffff", w=4)
    i += path("M100,10 L170,90 L100,190 L30,90 Z", "none", "#c49be6", 4)
    return svg(i)


def party_hat(c1="#9fd3ff", c2="#ffe27a"):
    i = path("M20,120 L60,6 L100,120 Z", c1, "#6ab0e8", 3)
    i += path("M34,82 L86,82 M44,52 L76,52", stroke=c2, w=8)
    i += ell(60, 6, 9, 9, "#ff9ecf")
    return svg(i, "0 0 120 130")


def cake():
    i = path("M20,90 L180,90 L180,170 L20,170 Z", "#fff3d6", "#e8c88f", 4)
    i += path("M20,90 C40,110 60,80 80,100 C100,120 120,80 140,100 C160,118 170,96 180,92 L180,80 L20,80 Z", "#ff9ecf", "#e07fb0", 3)
    for x in (60, 100, 140):
        i += path(f"M{x - 4},48 L{x + 4},48 L{x + 4},82 L{x - 4},82 Z", "#9fd3ff") + ell(x, 40, 6, 9, "#ffcf33")
    return svg(i, "0 0 200 180")


def tree_home():
    i = path("M60,300 C60,220 70,170 66,120 L134,120 C130,170 140,220 140,300 Z", "#c9a27e", "#a7805c", 4)
    i += ell(100, 84, 96, 76, "#9be7c9", "#6cc9a5", 4) + ell(60, 64, 40, 34, "#b8f0d6") + ell(140, 100, 34, 28, "#86dcb8")
    i += ell(100, 200, 22, 28, "#ffd86b", "#d9a93a", 4) + ell(100, 200, 14, 20, "#fff3b0")
    return svg(i, "0 0 200 300")


def castle():
    i = ""
    for x, h in ((40, 170), (160, 170)):  # side towers
        i += path(f"M{x - 22},{240} L{x - 22},{240 - h + 30} L{x + 22},{240 - h + 30} L{x + 22},240 Z", "#ffd9ec", "#e7b3d3", 3)
        i += path(f"M{x - 28},{240 - h + 30} L{x},{240 - h - 20} L{x + 28},{240 - h + 30} Z", "#c7a8ff", "#a98bd9", 3)
        i += path(f"M{x},{240 - h - 20} L{x},{240 - h - 46} L{x + 22},{240 - h - 38} L{x},{240 - h - 30}", "#ffcf33", "#e0b400", 2)
    i += path("M58,240 L58,120 L142,120 L142,240 Z", "#fff0f7", "#e7b3d3", 3)  # keep
    i += path("M50,120 L100,40 L150,120 Z", "#b49cf0", "#9b80dd", 3)
    i += path("M100,40 L100,8 L126,18 L100,26", "#ffcf33", "#e0b400", 2)
    i += path("M84,240 L84,196 C84,176 116,176 116,196 L116,240 Z", "#c7a8ff", "#a98bd9", 3)
    for x, y in ((40, 120), (160, 120), (100, 150)):
        i += path(f"M{x - 7},{y + 14} L{x - 7},{y} C{x - 7},{y - 9} {x + 7},{y - 9} {x + 7},{y} L{x + 7},{y + 14} Z", "#ffe58a")
    return svg(i, "0 0 200 250")


PROPS = {"cloud": cloud, "cupcake": cupcake, "acorn": acorn, "envelope": envelope, "kite": kite,
         "hat": party_hat, "cake": cake, "treehome": tree_home, "castle": castle}

# ------------------------------------------------------------------ backgrounds (1920x1080)

PLACES = {
    #        sky top,   sky bottom, far hill,  near hill, ground,   night
    "sky":    ("#bfe3ff", "#ffe6f4", "#d6f0e4", "#bfe8d2", "#a8dfc0", False),
    "night":  ("#2d2c6b", "#7d63b8", "#4a4a8c", "#3c3d78", "#34366c", True),
    "garden": ("#c9ecff", "#fff3e0", "#cdeec9", "#b5e6b4", "#9fdc9e", False),
    "hill":   ("#c4e6ff", "#f3f0ff", "#cfeed8", "#b8e6c4", "#a2dcb0", False),
    "sunset": ("#ffb59e", "#ffe3c4", "#f0c9d8", "#e2b8d6", "#d6a9cd", False),
    "windy":  ("#9fd6ff", "#e8f6ff", "#c8f0d0", "#ade6bd", "#96dcab", False),
}


def background(place):
    top, bottom, far, near, ground, night = PLACES[place]
    i = f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff8d6" stop-opacity=".9"/><stop offset="1" stop-color="#fff8d6" stop-opacity="0"/></radialGradient>
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .55  0 0 0 0 .45  0 0 0 0 .6  0 0 0 .07 0"/></filter>
</defs>
<rect width="1920" height="1080" fill="url(#sky)"/>'''
    if not night:  # soft watercolour sky blooms
        i += ell(420, 220, 420, 160, "#ffffff", extra='opacity=".35"') + ell(1500, 160, 380, 120, "#ffffff", extra='opacity=".3"')
    i += path("M0,700 C260,600 520,640 760,600 C1040,552 1300,640 1560,590 C1740,556 1860,600 1920,610 L1920,1080 L0,1080 Z", far)
    i += f'<g transform="translate(1180,348) scale(1.05)" opacity="{".95" if not night else ".9"}">{castle()[castle().index(">") + 1:-6]}</g>'
    i += path("M0,820 C300,740 600,780 900,760 C1240,738 1560,800 1920,770 L1920,1080 L0,1080 Z", near)
    i += path("M0,930 C400,900 800,915 1200,905 C1500,898 1760,910 1920,905 L1920,1080 L0,1080 Z", ground)
    for x, y, s in ((140, 760, 1), (330, 790, .8), (1700, 740, 1.1), (1840, 790, .8)):  # round storybook trees
        c, d = ("#5e8f8a", "#4d7a76") if night else ("#9be7c9", "#7fd4b2")
        i += f'<g transform="translate({x},{y}) scale({s})"><rect x="-8" y="0" width="16" height="70" rx="6" fill="{"#6d5a7d" if night else "#c9a27e"}"/>{ell(0, -20, 60, 56, c)}{ell(-18, -36, 28, 24, d, extra='opacity=".6"')}</g>'
    if not night:
        for x, y, c in ((260, 960, "#ff9ecf"), (520, 990, "#ffe27a"), (760, 950, "#c7a8ff"), (1080, 985, "#ff9ecf"), (1340, 955, "#9fd3ff"), (1620, 990, "#ffe27a")):
            for k in range(5):
                i += f'<circle cx="{x + 9 * math.cos(k * 1.256)}" cy="{y + 9 * math.sin(k * 1.256)}" r="7" fill="{c}"/>'
            i += f'<circle cx="{x}" cy="{y}" r="5" fill="#fff6c9"/>'
    i += '<rect width="1920" height="1080" filter="url(#paper)"/>'
    return svg(i, "0 0 1920 1080")
