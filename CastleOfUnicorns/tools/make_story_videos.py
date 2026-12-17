"""Build the six Castle of Unicorns story films as HyperFrames projects.

    python3 make_story_videos.py content/stories.json NARR_DIR WORDS_DIR OUT_DIR ASSETS_DIR

NARR_DIR  : narration WAVs from narrate.py (<story>_<n>.wav, <story>_t.wav, end.wav)
WORDS_DIR : word timings per line (`hyperframes transcribe --json` "words" event, <story>_<n>.json)
ASSETS_DIR: shared files copied into every project (starline.svg, lullaby.wav, gsap.min.js, sfx/*.mp3)
OUT_DIR   : one HyperFrames project per story (index.html + compositions/ + assets/)

Every film: title card -> 7 narrated scenes -> "The End". The voice is the clock: each scene lasts
its line plus a short breath, Starline's horn draws each stroke on the word that names it, and the
captions highlight each word as it is spoken. All motion is explicit, seeded GSAP, so every render
is identical and every element can be edited in the HyperFrames desktop app.
"""
import json, math, os, random, re, shutil, sys, wave

sys.path.insert(0, os.path.dirname(__file__))
import storybook_art as A

W, H, GROUND = 1920, 1080, 868
LETTERS = {  # same strokes as the app (letter units: y 0 = cap line, 1 = baseline)
    "H": (0.8, [(0, 0, 0, 1), (.8, 0, .8, 1), (0, .5, .8, .5)]),
    "I": (0.8, [(.4, 0, .4, 1), (0, 0, .8, 0), (0, 1, .8, 1)]),
    "L": (0.7, [(0, 0, 0, 1), (0, 1, .7, 1)]),
    "T": (0.9, [(0, 0, .9, 0), (.45, 0, .45, 1)]),
    "E": (0.7, [(0, 0, 0, 1), (0, 0, .7, 0), (0, .5, .55, .5), (0, 1, .7, 1)]),
    "F": (0.7, [(0, 0, 0, 1), (0, 0, .7, 0), (0, .5, .55, .5)]),
}
ANCHORS = {"H": ["down", "down", "across"], "I": ["down", "top", "bottom"], "L": ["down", "across"],
           "T": ["across", "down"], "E": ["down", "top", "middle", "bottom"], "F": ["down", "top", "middle"]}
TAIL = {"intro": 0.9, "friend": 1.0, "problem": 1.3, "draw": 1.4, "letter": 1.5, "happy": 1.8, "yourturn": 2.6}
LEAD = 0.35
RAINBOW = ["#ff7eb6", "#ffb36b", "#ffd84d", "#5fd6a4", "#5cb8ff", "#a98bf5"]
DOTS = ["#ff7eb6", "#8a5cf6", "#2fb4ff", "#33c28a"]
# Slate (the lined "magic page" Starline writes on): letter height and guide lines
SLATE = dict(cx=1080, top=150, w=640, h=600, L=380, cap=250)


def wav_len(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


def star_svg(color, size=40):
    return (f'<svg width="{size}" height="{size}" viewBox="-10 -10 20 20"><path d="M0,-10 C1.2,-2.4 2.4,-1.2 10,0 '
            f'C2.4,1.2 1.2,2.4 0,10 C-1.2,2.4 -2.4,1.2 -10,0 C-2.4,-1.2 -1.2,-2.4 0,-10 Z" fill="{color}"/></svg>')


def heart_svg(color="#ff7eb6", size=46):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 20 20"><path d="M10,18 C2,12 0,8 2,5 C4,2 8,2 10,6 '
            f'C12,2 16,2 18,5 C20,8 18,12 10,18 Z" fill="{color}"/></svg>')


class Scene:
    """Collects markup, CSS and GSAP lines for one sub-composition."""

    def __init__(self, cid, dur, seed):
        self.cid, self.dur, self.html, self.css, self.js = cid, dur, [], [], []
        self.rng = random.Random(seed)
        self.n = 0

    def id(self, name):
        return f"{self.cid}-{name}"

    def uid(self, base):
        self.n += 1
        return self.id(f"{base}{self.n}")

    def tw(self, line):
        # cold-seek safety: a fromTo that sets opacity in its from-vars must also state it in the to-vars
        m = re.match(r'(tl\.fromTo\("[^"]+", \{[^}]*\}, \{)(.*)$', line)
        if m and "opacity" in line.split("}, {")[0] and "opacity" not in m.group(2):
            line = m.group(1) + "opacity: 1, " + m.group(2)
        self.js.append(line)

    # ---- characters -------------------------------------------------------------
    def starline(self, x, name="sl", scale=1.0):
        """Starline with her feet at (x, GROUND). Wrapper moves; inner .slb bobs/squashes."""
        p = self.id(name)
        self.html.append(
            f'<div id="{p}" class="sl" style="left:{x - 190}px;top:{GROUND - 424}px">'
            f'<div id="{p}-b" class="slb"><img src="assets/starline.svg" alt="Starline">'
            f'<div id="{p}-lid" class="lid"></div><div id="{p}-glow" class="glow"></div></div></div>')
        self.tw(f'tl.set("#{p}-lid", {{scaleY: 0}}, 0);')
        if scale != 1:
            self.tw(f'tl.set("#{p}", {{scale: {scale}}}, 0);')
        # life: blinks every ~2.6 s, a breathing horn glow
        t = 0.8 + self.rng.random()
        while t < self.dur - 0.3:
            self.tw(f'tl.to("#{p}-lid", {{scaleY: 1, duration: 0.07, ease: "power1.in"}}, {t:.2f});')
            self.tw(f'tl.to("#{p}-lid", {{scaleY: 0, duration: 0.1, ease: "power1.out"}}, {t + 0.1:.2f});')
            t += 2.2 + self.rng.random() * 1.2
        reps = max(0, int(self.dur / 1.6) - 1)
        self.tw(f'tl.fromTo("#{p}-glow", {{opacity: 0.35, scale: 0.8}}, {{opacity: 1, scale: 1.15, duration: 0.8, '
                f'ease: "sine.inOut", yoyo: true, repeat: {reps}}}, 0);')
        return p

    def friend(self, kind, x, size=260, name="fr", flip=True):
        p = self.id(name)
        self.html.append(
            f'<div id="{p}" class="fr" style="left:{x - size / 2}px;top:{GROUND - size + 6}px;width:{size}px;height:{size}px">'
            f'<div id="{p}-b" class="frb" style="transform-origin:50% 100%"><img src="assets/{kind}.svg" alt="{kind}" '
            f'style="width:{size}px;height:{size}px;{"transform:scaleX(-1)" if flip else ""}"></div></div>')
        return p

    def img(self, src, x, y, w, h=None, name="img", z=None, extra=""):
        p = self.uid(name)
        hh = f"height:{h}px;" if h else ""
        zz = f"z-index:{z};" if z is not None else ""
        self.html.append(f'<div id="{p}" class="abs" style="left:{x - w / 2}px;top:{y - (h or w) / 2}px;width:{w}px;{hh}{zz}{extra}">'
                         f'<img src="assets/{src}" style="width:100%;{"height:100%;" if h else ""}display:block" alt=""></div>')
        return p

    # ---- motion helpers ----------------------------------------------------------
    def hop(self, p, t, height=60, n=1, dur=0.42):
        """Anticipation squash, jump, land squash, settle (applied to the inner bob layer)."""
        b = f"#{p}-b"
        for k in range(n):
            s = t + k * (dur + 0.12)
            self.tw(f'tl.to("{b}", {{scaleY: 0.9, scaleX: 1.06, duration: 0.08, ease: "power2.out"}}, {s:.2f});')
            self.tw(f'tl.to("{b}", {{y: -{height}, scaleY: 1.06, scaleX: 0.96, duration: {dur / 2:.2f}, ease: "power2.out"}}, {s + 0.08:.2f});')
            self.tw(f'tl.to("{b}", {{y: 0, scaleY: 1, scaleX: 1, duration: {dur / 2:.2f}, ease: "power2.in"}}, {s + 0.08 + dur / 2:.2f});')
            self.tw(f'tl.to("{b}", {{scaleY: 0.92, scaleX: 1.05, duration: 0.06, yoyo: true, repeat: 1}}, {s + 0.08 + dur:.2f});')

    def walk_in(self, p, frm, t, dur):
        self.tw(f'tl.fromTo("#{p}", {{x: {frm}}}, {{x: 0, duration: {dur}, ease: "power1.out"}}, {t});')
        steps = max(1, int(dur / 0.36))
        self.tw(f'tl.to("#{p}-b", {{y: -16, rotation: -2, duration: 0.18, ease: "sine.out", yoyo: true, repeat: {steps * 2 - 1}}}, {t});')

    def pop_in(self, p, t, from_y=0):
        self.tw(f'tl.fromTo("#{p}", {{scale: 0, y: {from_y}, opacity: 0}}, {{scale: 1, y: 0, opacity: 1, duration: 0.5, ease: "back.out(2.2)"}}, {t:.2f});')

    def sparkle_burst(self, x, y, t, n=14, radius=170, colors=None, size=(22, 46)):
        colors = colors or ["#ffd84d", "#ff9ecf", "#ffffff", "#c7a8ff", "#9fd3ff"]
        for k in range(n):
            sid = self.uid("spk")
            sz = self.rng.randint(*size)
            ang = k / n * 2 * math.pi + self.rng.random() * 0.4
            r = radius * (0.6 + self.rng.random() * 0.6)
            self.html.append(f'<div id="{sid}" class="abs" style="left:{x - sz / 2}px;top:{y - sz / 2}px;opacity:0">{star_svg(self.rng.choice(colors), sz)}</div>')
            self.tw(f'tl.fromTo("#{sid}", {{x: 0, y: 0, scale: 0.2, opacity: 1, rotation: 0}}, {{x: {r * math.cos(ang):.0f}, '
                    f'y: {r * math.sin(ang):.0f}, scale: 1, rotation: {self.rng.randint(-120, 120)}, duration: 0.9, ease: "power3.out"}}, {t:.2f});')
            self.tw(f'tl.to("#{sid}", {{opacity: 0, scale: 0.3, duration: 0.45, ease: "power1.in"}}, {t + 0.7:.2f});')

    def hearts(self, x, y, t, n=5):
        for k in range(n):
            hid = self.uid("hrt")
            self.html.append(f'<div id="{hid}" class="abs" style="left:{x - 23}px;top:{y - 23}px;opacity:0">{heart_svg(self.rng.choice(["#ff7eb6", "#ff9ecf", "#c7a8ff"]))}</div>')
            dx = self.rng.randint(-120, 120)
            s = t + k * 0.22
            self.tw(f'tl.fromTo("#{hid}", {{x: 0, y: 0, scale: 0.3, opacity: 0}}, {{x: {dx}, y: -220, scale: 1.1, opacity: 1, duration: 1.0, ease: "sine.out"}}, {s:.2f});')
            self.tw(f'tl.to("#{hid}", {{opacity: 0, duration: 0.4}}, {s + 0.8:.2f});')

    def confetti(self, t, n=46, x0=200, x1=1720):
        for k in range(n):
            cid = self.uid("cf")
            x = self.rng.uniform(x0, x1)
            c = self.rng.choice(RAINBOW + ["#ffffff"])
            if self.rng.random() < 0.4:
                inner, sz = star_svg(c, 30), 30
            else:
                sz = 18
                inner = f'<div style="width:14px;height:22px;border-radius:4px;background:{c}"></div>'
            self.html.append(f'<div id="{cid}" class="abs" style="left:{x:.0f}px;top:-40px">{inner}</div>')
            s = t + self.rng.random() * 0.7
            self.tw(f'tl.fromTo("#{cid}", {{y: 0, x: 0, rotation: 0}}, {{y: {self.rng.randint(700, 1000)}, x: {self.rng.randint(-160, 160)}, '
                    f'rotation: {self.rng.randint(-540, 540)}, duration: {self.rng.uniform(2.2, 3.2):.2f}, ease: "sine.in"}}, {s:.2f});')

    def label(self, text, y, size=96, t=0.2, color="#4b3a6b", name="lbl"):
        p = self.id(name)
        self.html.append(f'<div id="{p}" class="label" style="top:{y}px;font-size:{size}px;color:{color}"><span id="{p}-t" class="rainbow">{text}</span></div>')
        self.tw(f'tl.fromTo("#{p}-t", {{scale: 0.4, opacity: 0, y: 30}}, {{scale: 1, opacity: 1, y: 0, duration: 0.55, ease: "back.out(2)"}}, {t:.2f});')
        return p

    def build(self):
        tpl = f'''<template>
<style>
#root {{ position: absolute; inset: 0; font-family: Nunito, sans-serif; }}
.abs, .sl, .fr {{ position: absolute; }}
.sl {{ width: 400px; height: 440px; transform-origin: 190px 424px; }}
.slb {{ position: absolute; inset: 0; transform-origin: 190px 424px; }}
.slb img {{ width: 400px; height: 440px; display: block; }}
.lid {{ position: absolute; left: 274px; top: 119px; width: 24px; height: 30px; border-radius: 50%; background: #fffaf7; transform-origin: 50% 0; }}
.glow {{ position: absolute; left: 240px; top: -36px; width: 120px; height: 120px; border-radius: 50%; mix-blend-mode: screen;
        background: radial-gradient(circle, #fffbe0 0%, rgba(255,236,150,.75) 30%, rgba(255,236,150,0) 70%); }}
.frb {{ position: absolute; inset: 0; }}
.label {{ position: absolute; left: 0; width: 1920px; text-align: center; font-weight: 900; letter-spacing: 1px; }}
.label span {{ display: inline-block; }}
.rainbow {{ background: linear-gradient(90deg,#ff7eb6,#ffb36b,#e0b400,#33c28a,#2fb4ff,#a98bf5); -webkit-background-clip: text;
           background-clip: text; color: transparent; filter: drop-shadow(0 4px 0 rgba(255,255,255,.95)) drop-shadow(0 8px 18px rgba(120,80,170,.25)); }}
.slate {{ position: absolute; border-radius: 40px; background: #fffdf6; box-shadow: 0 14px 0 #eadffc, 0 24px 60px rgba(120,80,170,.22); }}
{"".join(self.css)}
</style>
<div id="root" data-composition-id="{self.cid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap data-layout-allow-overflow>
{chr(10).join(self.html)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(self.js)}
window.__timelines["{self.cid}"] = tl;
</script>
</template>
'''
        return tpl


# ---------------------------------------------------------------- slate + letter drawing

def slate_geo(letter):
    w, strokes = LETTERS[letter]
    s = SLATE
    x0 = s["cx"] - w * s["L"] / 2
    return [(x0 + a * s["L"], s["cap"] + b * s["L"], x0 + c * s["L"], s["cap"] + d * s["L"]) for a, b, c, d in strokes]


def add_slate(sc, letter, mode, stroke_times=None):
    """mode: 'draw' (strokes appear on their words), 'done' (rainbow letter), 'trace' (dotted + numbered)."""
    s = SLATE
    left, sid = s["cx"] - s["w"] / 2, sc.id("slate")
    segs = slate_geo(letter)
    lines = "".join(
        f'<line x1="40" y1="{y - s["top"]}" x2="{s["w"] - 40}" y2="{y - s["top"]}" stroke="{c}" stroke-width="{w}" '
        f'stroke-linecap="round" {"stroke-dasharray=\"18 16\"" if dash else ""}/>'
        for y, c, w, dash in ((s["cap"], "#9fd3ff", 5, False), (s["cap"] + s["L"] / 2, "#ffb3d6", 4, True), (s["cap"] + s["L"], "#7fd8a8", 7, False)))
    defs = ('<defs><linearGradient id="{0}-rb" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="640" y2="600">'.format(sid)
            + "".join(f'<stop offset="{k / 5:.2f}" stop-color="{c}"/>' for k, c in enumerate(RAINBOW))
            + '</linearGradient><filter id="{0}-gl" filterUnits="userSpaceOnUse" x="0" y="0" width="640" height="600"><feGaussianBlur stdDeviation="9"/></filter></defs>'.format(sid))
    body = ""
    for k, (x1, y1, x2, y2) in enumerate(segs):
        X1, Y1, X2, Y2 = x1 - left, y1 - s["top"], x2 - left, y2 - s["top"]
        ln = math.hypot(X2 - X1, Y2 - Y1)
        if mode == "trace":
            body += (f'<line x1="{X1}" y1="{Y1}" x2="{X2}" y2="{Y2}" stroke="{RAINBOW[(k * 2) % 6]}" stroke-width="16" stroke-linecap="round" '
                     f'stroke-dasharray="1 30" opacity=".85"/>')
        else:
            stroke = f"url(#{sid}-rb)" if mode == "done" else "#ffbf1f"
            body += f'<line id="{sid}-g{k}" x1="{X1}" y1="{Y1}" x2="{X2}" y2="{Y2}" stroke="#ffe58a" stroke-width="44" stroke-linecap="round" filter="url(#{sid}-gl)" opacity=".8" stroke-dasharray="{ln:.1f}" stroke-dashoffset="{0 if mode == "done" else ln:.1f}"/>'
            body += f'<line id="{sid}-s{k}" x1="{X1}" y1="{Y1}" x2="{X2}" y2="{Y2}" stroke="{stroke}" stroke-width="30" stroke-linecap="round" stroke-dasharray="{ln:.1f}" stroke-dashoffset="{0 if mode == "done" else ln:.1f}"/>'
    if mode == "trace":  # numbered start dots; later dots that share a spot step up-right
        used = []
        for k, (x1, y1, *_rest) in enumerate(segs):
            X, Y = x1 - left, y1 - s["top"]
            clash = sum(1 for q in used if abs(q[0] - X) < 5 and abs(q[1] - Y) < 5)
            used.append((X, Y))
            X, Y = X + clash * 46, Y - clash * 46
            body += (f'<circle cx="{X}" cy="{Y}" r="26" fill="{DOTS[k % 4]}"/><text x="{X}" y="{Y + 11}" text-anchor="middle" '
                     f'font-family="Nunito" font-weight="900" font-size="32" fill="#fff">{k + 1}</text>')
    sc.html.append(f'<div id="{sid}" class="slate" style="left:{left}px;top:{s["top"]}px;width:{s["w"]}px;height:{s["h"]}px">'
                   f'<svg width="{s["w"]}" height="{s["h"]}" style="position:absolute;left:0;top:0;overflow:visible">{defs}{lines}{body}</svg></div>')
    if mode == "draw":
        for k, ((x1, y1, x2, y2), (t0, d)) in enumerate(zip(segs, stroke_times)):
            ln = math.hypot(x2 - x1, y2 - y1)
            for part in ("g", "s"):
                sc.tw(f'tl.fromTo("#{sid}-{part}{k}", {{attr: {{"stroke-dashoffset": {ln:.1f}}}}}, {{attr: {{"stroke-dashoffset": 0}}, duration: {d:.2f}, ease: "sine.inOut"}}, {t0:.2f});')
            for j in range(7):  # glitter left behind the magic tip
                f = (j + 0.5) / 7
                gx, gy = x1 + (x2 - x1) * f, y1 + (y2 - y1) * f
                gid = sc.uid("gl")
                sz = sc.rng.randint(18, 34)
                sc.html.append(f'<div id="{gid}" class="abs" style="left:{gx - sz / 2:.0f}px;top:{gy - sz / 2:.0f}px;opacity:0;z-index:5">{star_svg(sc.rng.choice(["#fff", "#ffd84d", "#ff9ecf"]), sz)}</div>')
                tt = t0 + d * f
                sc.tw(f'tl.fromTo("#{gid}", {{opacity: 1, scale: 0.2, x: 0, y: 0}}, {{opacity: 1, scale: 1, x: {sc.rng.randint(-40, 40)}, y: {sc.rng.randint(-60, 10)}, rotation: 90, duration: 0.5, ease: "power2.out"}}, {tt:.2f});')
                sc.tw(f'tl.to("#{gid}", {{opacity: 0, duration: 0.5}}, {tt + 0.5:.2f});')
    return sid


def magic_beam(sc, sl_x, letter, stroke_times):
    """A soft beam from Starline's horn to a glowing star that leads each stroke."""
    hx, hy = sl_x - 190 + 300, GROUND - 424 + 24
    segs = slate_geo(letter)
    bid, tid = sc.id("beam"), sc.id("tip")
    x1, y1 = segs[0][0], segs[0][1]
    sc.html.append(f'<svg class="abs" style="left:0;top:0;z-index:4;overflow:visible" width="{W}" height="{H}"><line id="{bid}" x1="{hx}" y1="{hy}" x2="{x1}" y2="{y1}" '
                   f'stroke="#fff3b0" stroke-width="10" stroke-linecap="round" opacity="0"/></svg>')
    sc.html.append(f'<div id="{tid}" class="abs" style="left:{x1 - 40}px;top:{y1 - 40}px;z-index:6;opacity:0">{star_svg("#fff8d0", 80)}</div>')
    for k, ((a, b, c, d), (t0, dur)) in enumerate(zip(segs, stroke_times)):
        sc.tw(f'tl.set("#{bid}", {{attr: {{x2: {a:.0f}, y2: {b:.0f}}}, opacity: 0.7}}, {t0 - 0.05:.2f});')
        sc.tw(f'tl.to("#{bid}", {{attr: {{x2: {c:.0f}, y2: {d:.0f}}}, duration: {dur:.2f}, ease: "sine.inOut"}}, {t0:.2f});')
        sc.tw(f'tl.set("#{tid}", {{x: {a - x1:.0f}, y: {b - y1:.0f}, opacity: 1}}, {t0 - 0.05:.2f});')
        sc.tw(f'tl.to("#{tid}", {{x: {c - x1:.0f}, y: {d - y1:.0f}, rotation: "+=180", duration: {dur:.2f}, ease: "sine.inOut"}}, {t0:.2f});')
        sc.tw(f'tl.to(["#{bid}", "#{tid}"], {{opacity: 0, duration: 0.15}}, {t0 + dur + 0.02:.2f});')


# ---------------------------------------------------------------- per-story actions

def problem(sc, story):
    f, d = story["friend"], sc.dur
    if f == "bunny":
        xs = (980, 1260, 1540)
        clouds = [sc.img("cloud.svg", x, 760, 300, 210, "cld") for x in xs]
        p = sc.friend("bunny", 1260, 220)
        sc.tw(f'tl.set("#{p}", {{y: -140}}, 0);')
        reps = max(1, int((d - 0.4) / 0.7))
        sc.tw(f'tl.to("#{p}-b", {{y: -170, duration: 0.35, ease: "power2.out", yoyo: true, repeat: {reps * 2 - 1}}}, 0.2);')
        sc.tw(f'tl.to("#{p}-b", {{rotation: 14, duration: 0.35, ease: "sine.inOut", yoyo: true, repeat: {reps * 2 - 1}}}, 0.2);')
        for c in clouds:
            sc.tw(f'tl.to("#{c}", {{scaleY: 0.82, scaleX: 1.08, duration: 0.35, ease: "sine.inOut", yoyo: true, repeat: {reps * 2 - 1}}}, 0.2);')
    elif f == "owl":
        p = sc.friend("owl", 1340, 280)
        reps = max(1, int(d / 0.9))
        sc.tw(f'tl.to("#{p}-b", {{rotation: 12, duration: 0.45, ease: "sine.inOut", yoyo: true, repeat: {reps * 2 - 1}}}, 0.1);')
        for k, (x, y) in enumerate(((1200, 470), (1350, 420), (1500, 480))):
            q = sc.uid("q")
            sc.html.append(f'<div id="{q}" class="abs" style="left:{x}px;top:{y}px;font:900 110px Nunito;color:#fff6c9;opacity:0;text-shadow:0 0 24px #c7a8ff">?</div>')
            sc.tw(f'tl.fromTo("#{q}", {{opacity: 0, y: 40, scale: 0.3}}, {{opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(2)"}}, {0.4 + k * 0.45:.2f});')
            sc.tw(f'tl.to("#{q}", {{y: -30, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: 1}}, {0.9 + k * 0.45:.2f});')
    elif f == "badger":
        sc.html.append(f'<div class="abs" style="left:760px;top:760px;width:900px;height:120px;border-radius:30px;'
                       f'background:repeating-linear-gradient(90deg,#ffd0e4 0 40px,#fff6fa 40px 80px),#ffd0e4;opacity:.9"></div>')
        sc.friend("badger", 1750, 250, flip=True)
        rnd = random.Random(42)
        for k in range(12):
            x, y = rnd.uniform(800, 1600), rnd.uniform(690, 820)
            c = sc.img("cupcake.svg", x, y, 96, 96, "cup")
            sc.tw(f'tl.fromTo("#{c}", {{rotation: {rnd.randint(-25, 25)}}}, {{rotation: {rnd.randint(-25, 25)}, duration: 0.3, ease: "sine.inOut", yoyo: true, repeat: {max(1, int(d / 0.3)) - 1}}}, {k * 0.05:.2f});')
    elif f == "turtle":
        sc.friend("turtle", 760, 230, flip=False)
        sc.html.append('<svg class="abs" style="left:0;top:0" width="1920" height="1080"><path d="M900,640 Q960,600 1010,660 Q1070,610 1130,690 Q1190,640 1250,720 Q1310,680 1370,760" '
                       'fill="none" stroke="#c9a27e" stroke-width="22" stroke-linecap="round"/></svg>')
        sc.html.append('<div class="abs" style="left:1500px;top:820px;width:380px;height:90px;border-radius:50%;background:#9fd3ff;box-shadow:inset 0 -10px 0 #7cc0f2"></div>')
        a = sc.img("acorn.svg", 900, 590, 90, 90, "acorn")
        path_pts = [(900, 590), (960, 560), (1010, 615), (1070, 565), (1130, 645), (1190, 600), (1260, 520), (1330, 700), (1380, 820)]
        dt = (d - 0.6) / len(path_pts)
        for k, (x, y) in enumerate(path_pts[1:], 1):
            sc.tw(f'tl.to("#{a}", {{x: {x - 900}, y: {y - 590}, rotation: {k * 70}, duration: {dt:.2f}, ease: "{"power1.in" if k % 2 else "power1.out"}"}}, {0.2 + (k - 1) * dt:.2f});')
    elif f == "squirrel":
        p = sc.friend("squirrel", 1350, 260)
        rnd = random.Random(7)
        for k in range(5):
            e = sc.img("envelope.svg", 1350 + rnd.randint(-330, 330), 420 + rnd.randint(-80, 120), 120, 114, "env")
            sc.tw(f'tl.fromTo("#{e}", {{y: 0, rotation: {rnd.randint(-15, 15)}}}, {{y: -40, rotation: {rnd.randint(-25, 25)}, duration: 0.6, ease: "sine.inOut", yoyo: true, repeat: {max(1, int(d / 0.6)) - 1}}}, {k * 0.12:.2f});')
        sc.tw(f'tl.to("#{p}-b", {{x: 10, duration: 0.08, yoyo: true, repeat: {max(1, int(d / 0.08)) - 1}}}, 0.6);')
    elif f == "fox":
        p = sc.friend("fox", 1520, 260)
        k = sc.img("kite.svg", 1180, 330, 170, 170, "kite")
        sc.html.append(f'<svg class="abs" style="left:0;top:0" width="1920" height="1080"><line id="{sc.id("str")}" x1="1450" y1="760" x2="1180" y2="415" stroke="#8a7aa8" stroke-width="3"/></svg>')
        fall = d - 1.0
        reps = max(1, int(fall / 0.16))
        sc.tw(f'tl.to("#{k}", {{rotation: 28, x: 30, duration: 0.16, ease: "sine.inOut", yoyo: true, repeat: {reps - 1}}}, 0);')
        sc.tw(f'tl.to("#{k}", {{y: 420, x: 120, rotation: 150, duration: 0.8, ease: "power2.in"}}, {fall:.2f});')
        sc.tw(f'tl.to("#{sc.id("str")}", {{attr: {{x2: 1300, y2: 835}}, duration: 0.8, ease: "power2.in"}}, {fall:.2f});')
        sc.tw(f'tl.to("#{p}-b", {{scaleY: 0.9, duration: 0.2, yoyo: true, repeat: 1}}, {fall + 0.8:.2f});')


def happy(sc, story):
    f, d = story["friend"], sc.dur
    if f == "bunny":
        g = sc.friend("grandma", 1680, 250)
        sc.pop_in(g, 0.1)
        sc.html.append('<svg class="abs" style="left:0;top:0" width="1920" height="1080">' + "".join(
            f'<path d="M820,{870} Q1180,{420 + k * 14} 1540,870" fill="none" stroke="{c}" stroke-width="14" opacity=".75"/>' for k, c in enumerate(RAINBOW)) + "</svg>")
        b = sc.friend("bunny", 860, 210)
        hops = 3
        for k in range(hops):
            t = 0.3 + k * 0.6
            sc.tw(f'tl.to("#{b}", {{x: {(k + 1) * 220}, duration: 0.55, ease: "none"}}, {t:.2f});')
            sc.tw(f'tl.to("#{b}-b", {{y: -150, duration: 0.275, ease: "power2.out", yoyo: true, repeat: 1}}, {t:.2f});')
        sc.hearts(1590, 700, 0.3 + hops * 0.6, 6)
    elif f == "owl":
        sc.img("treehome.svg", 1660, 720, 300, 450, "tree")
        sc.html.append('<svg class="abs" style="left:0;top:0" width="1920" height="1080"><path d="M1000,520 L1640,790" stroke="#fff3b0" stroke-width="26" stroke-linecap="round" opacity=".45"/>'
                       '<path d="M1000,520 L1640,790" stroke="#ffffff" stroke-width="8" stroke-linecap="round" stroke-dasharray="2 26" opacity=".9"/></svg>')
        o = sc.friend("owl", 1000, 200, flip=True)
        sc.tw(f'tl.set("#{o}", {{y: -250}}, 0);')
        sc.tw(f'tl.to("#{o}", {{x: 640, y: 20, scale: 0.6, duration: {d - 1.2:.2f}, ease: "sine.inOut"}}, 0.3);')
        sc.tw(f'tl.to("#{o}-b", {{scaleX: 0.8, duration: 0.15, yoyo: true, repeat: {int((d - 1.2) / 0.15)}}}, 0.3);')
        sc.sparkle_burst(1660, 800, d - 0.9, 12, 140)
    elif f == "badger":
        sc.html.append('<div class="abs" style="left:760px;top:760px;width:900px;height:120px;border-radius:30px;'
                       'background:repeating-linear-gradient(90deg,#ffd0e4 0 40px,#fff6fa 40px 80px),#ffd0e4;opacity:.9"></div>')
        b = sc.friend("badger", 1750, 250, flip=True)
        rnd = random.Random(42)
        for k in range(12):
            x, y = rnd.uniform(800, 1600), rnd.uniform(690, 820)
            r1, _ = rnd.randint(-25, 25), rnd.randint(-25, 25)
            c = sc.img("cupcake.svg", x, y, 96, 96, "cup")
            tx = 800 + k * 70
            sc.tw(f'tl.fromTo("#{c}", {{x: 0, y: 0, rotation: {r1}}}, {{x: {tx - x:.0f}, y: {780 - y:.0f}, rotation: 0, duration: 0.6, ease: "back.out(1.6)"}}, {0.2 + k * 0.12:.2f});')
        sc.hop(b, 1.9, 70, 3)
        sc.hearts(1750, 560, 2.0, 4)
    elif f == "turtle":
        sc.friend("turtle", 760, 230, flip=False)
        sc.html.append('<svg class="abs" style="left:0;top:0" width="1920" height="1080">' + "".join(
            f'<circle cx="{900 + k * 60}" cy="{640 + k * 25}" r="11" fill="#d9c3a8" stroke="#b79a7a" stroke-width="3"/>' for k in range(11)) + "</svg>")
        sc.html.append('<div class="abs" style="left:1500px;top:820px;width:380px;height:90px;border-radius:50%;background:#9fd3ff;box-shadow:inset 0 -10px 0 #7cc0f2"></div>')
        a = sc.img("acorn.svg", 900, 590, 90, 90, "acorn")
        sc.tw(f'tl.to("#{a}", {{x: 700, y: 270, rotation: 720, duration: 1.6, ease: "power1.in"}}, 0.3);')
        sc.tw(f'tl.to("#{a}", {{opacity: 0, scale: 0.6, duration: 0.15}}, 1.9);')
        for k in range(3):  # splash rings
            r = sc.uid("ring")
            sc.html.append(f'<div id="{r}" class="abs" style="left:1520px;top:842px;width:200px;height:44px;border-radius:50%;border:5px solid #fff;opacity:0"></div>')
            sc.tw(f'tl.fromTo("#{r}", {{scale: 0.2, opacity: 1}}, {{scale: 1.6, opacity: 0, duration: 1.0, ease: "power2.out"}}, {1.9 + k * 0.18:.2f});')
        for k in range(8):  # droplets
            dr = sc.uid("drop")
            sc.html.append(f'<div id="{dr}" class="abs" style="left:1610px;top:850px;width:18px;height:24px;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;background:#9fd3ff;opacity:0"></div>')
            sc.tw(f'tl.fromTo("#{dr}", {{x: 0, y: 0, opacity: 1}}, {{x: {sc.rng.randint(-160, 160)}, y: -{sc.rng.randint(80, 200)}, duration: 0.4, ease: "power2.out"}}, 1.9);')
            sc.tw(f'tl.to("#{dr}", {{y: 20, opacity: 0, duration: 0.4, ease: "power2.in"}}, 2.3);')
        sc.hop(sc.id("fr"), 2.0, 60, 2)
    elif f == "squirrel":
        sc.img("cake.svg", 1220, 800, 240, 216, "cake")
        s = sc.friend("squirrel", 1520, 240)
        for k, kind in enumerate(("bunny", "owl", "fox", "turtle")):
            x = (820, 980, 1700, 1840)[k] if kind != "turtle" else 1840
            p = sc.friend(kind, x, 180, name=f"g{k}", flip=x > 1220)
            sc.pop_in(p, 0.3 + k * 0.35, 40)
            h = sc.img("hat.svg", x, GROUND - 190, 70, 76, "hat")
            sc.pop_in(h, 0.45 + k * 0.35)
        sc.hop(s, 1.8, 70, 2)
        sc.confetti(1.4)
    elif f == "fox":
        p = sc.friend("fox", 1520, 260)
        k = sc.img("kite.svg", 1250, 640, 170, 170, "kite")
        sc.html.append(f'<svg class="abs" style="left:0;top:0" width="1920" height="1080"><line id="{sc.id("str")}" x1="1450" y1="760" x2="1250" y2="725" stroke="#8a7aa8" stroke-width="3"/></svg>')
        sc.tw(f'tl.to("#{k}", {{y: -460, x: -60, rotation: -8, duration: 2.2, ease: "power2.out"}}, 0.3);')
        sc.tw(f'tl.to("#{sc.id("str")}", {{attr: {{x2: 1190, y2: 265}}, duration: 2.2, ease: "power2.out"}}, 0.3);')
        sc.tw(f'tl.to("#{k}", {{rotation: 6, duration: 0.9, ease: "sine.inOut", yoyo: true, repeat: {max(1, int((d - 2.5) / 0.9))}}}, 2.5);')
        sc.hop(p, 1.0, 60, 2)
        sc.sparkle_burst(1190, 180, 2.3, 12, 150)


# ---------------------------------------------------------------- scene builders

def scene_html(kind, sc, story, words):
    d, f = sc.dur, story["friend"]
    letter, word = story["letter"], story["word"]
    if kind == "title":
        card = sc.id("card")
        sc.html.append(f'<div id="{card}" class="abs" style="left:360px;top:110px;width:1200px;height:330px;border-radius:48px;background:rgba(255,253,246,.94);'
                       f'box-shadow:0 14px 0 #eadffc,0 30px 80px rgba(120,80,170,.25);text-align:center">'
                       f'<div style="margin-top:44px;font:800 34px Nunito;letter-spacing:8px;color:#7d5fb8">CASTLE OF UNICORNS</div>'
                       f'<div style="margin-top:22px;font:900 82px/1.1 Nunito;color:#4b3a6b">{story["title"]}</div></div>')
        sc.tw(f'tl.fromTo("#{card}", {{scale: 0.6, opacity: 0, y: 40}}, {{scale: 1, opacity: 1, y: 0, duration: 0.7, ease: "back.out(1.8)"}}, 0.15);')
        sc.tw(f'tl.to("#{card}", {{opacity: 0, y: -40, duration: 0.4, ease: "power2.in"}}, {d - 0.45:.2f});')
        sc.sparkle_burst(960, 270, 0.5, 18, 520)
        p = sc.starline(620)
        sc.walk_in(p, -900, 0.2, 1.4)
        sc.hop(p, 1.75, 70)
    elif kind == "intro":
        p = sc.starline(620)
        sc.walk_in(p, -900, 0.0, 1.6)
        sc.hop(p, 1.8, 60)
        sc.sparkle_burst(620 - 190 + 300, GROUND - 400, 2.0, 16, 200)
    elif kind == "friend":
        sc.starline(620)
        fr = sc.friend(f, 1400, 260)
        sc.pop_in(fr, 0.25, 60)
        sc.hop(fr, 1.0, 50, 2)
        sc.hearts(1010, 640, 1.1, 4)
    elif kind == "problem":
        sc.starline(420)
        problem(sc, story)
    elif kind == "draw":
        p = sc.starline(330)
        sc.friend(f, 1700, 200)
        times = stroke_times(letter, words, d)
        add_slate(sc, letter, "draw", times)
        sc.tw(f'tl.fromTo("#{sc.id("slate")}", {{scale: 0.85, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.5, ease: "back.out(1.6)"}}, 0);')
        magic_beam(sc, 330, letter, times)
    elif kind == "letter":
        p = sc.starline(330)
        fr = sc.friend(f, 1700, 200)
        sid = add_slate(sc, letter, "done")
        sc.tw(f'tl.fromTo("#{sid}", {{scale: 1}}, {{scale: 1.06, duration: 0.25, ease: "power2.out", yoyo: true, repeat: 1}}, 0.3);')
        sc.label(f"{letter} is for {word}!", 22, 92, 0.35)
        sc.sparkle_burst(SLATE["cx"], SLATE["cap"] + SLATE["L"] / 2, 0.35, 22, 420)
        sc.hop(fr, 0.9, 60, 2)
        sc.hop(p, 1.2, 50)
    elif kind == "happy":
        sc.starline(420)
        happy(sc, story)
        sc.hop(sc.id("sl"), 0.6, 50, 2)
    elif kind == "yourturn":
        p = sc.starline(330)
        sid = add_slate(sc, letter, "trace")
        sc.tw(f'tl.fromTo("#{sid}", {{scale: 0.85, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.5, ease: "back.out(1.6)"}}, 0.1);')
        sc.label("Your turn!", 26, 88, 0.3)
        seg = slate_geo(letter)[0]
        tip = sc.id("ptr")
        sc.html.append(f'<div id="{tip}" class="abs" style="left:{seg[0] - 36}px;top:{seg[1] - 36}px;z-index:6;opacity:0">{star_svg("#ffd84d", 72)}</div>')
        reps = max(1, int((d - 1.0) / 1.4))
        sc.tw(f'tl.set("#{tip}", {{opacity: 1}}, 0.8);')
        sc.tw(f'tl.fromTo("#{tip}", {{x: 0, y: 0}}, {{x: {seg[2] - seg[0]:.0f}, y: {seg[3] - seg[1]:.0f}, rotation: 180, duration: 1.1, ease: "sine.inOut", repeat: {reps - 1}, repeatDelay: 0.3}}, 0.8);')
        sc.tw(f'tl.to("#{p}-b", {{rotation: -4, duration: 0.5, ease: "sine.inOut", yoyo: true, repeat: {max(1, int(d / 0.5)) - 1}}}, 0.2);')
    elif kind == "end":
        c = sc.img("castle.svg", 960, 430, 420, 525, "castle")
        sc.tw(f'tl.fromTo("#{c}", {{y: 120, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.9, ease: "power2.out"}}, 0);')
        sc.label("The End", 60, 150, 0.4)
        p = sc.starline(560)
        fr = sc.friend(f, 1380, 260)
        sc.hop(p, 0.8, 60, 2)
        sc.hop(fr, 0.9, 60, 2)
        sc.confetti(0.6)
        sc.sparkle_burst(960, 340, 0.9, 20, 380)


def stroke_times(letter, words, d):
    """Each stroke starts on the word that names it ('down', 'across', 'top'...)."""
    want, out, i = ANCHORS[letter], [], 0
    lw = [w["text"].lower().strip(".,!?") for w in words]
    for a in want:
        while i < len(lw) and lw[i] != a:
            i += 1
        out.append(words[i]["start"] if i < len(lw) else None)
        i += 1
    n = len(out)
    for k in range(n):  # fallback if a word was missed: spread evenly over the back half
        if out[k] is None:
            out[k] = d * 0.4 + k * (d * 0.5 / n)
    times = []
    for k, t in enumerate(out):
        nxt = out[k + 1] if k + 1 < n else d - 0.3
        times.append((t, max(0.45, min(1.1, nxt - t - 0.05))))
    return times


# ---------------------------------------------------------------- background, sparkles, captions

def bg_comp(story, D):
    sc = Scene("bg", D, 1)
    place = story["place"]
    sc.html.append(f'<div id="bg-pan" class="abs" style="left:0;top:0;width:{W}px;height:{H}px;transform-origin:50% 70%"><img src="assets/bg.svg" style="width:{W}px;height:{H}px;display:block" alt=""></div>')
    sc.tw(f'tl.fromTo("#bg-pan", {{scale: 1}}, {{scale: 1.05, duration: {D:.2f}, ease: "none"}}, 0);')
    if place == "night":
        sc.html.append('<div id="bg-moon" class="abs" style="left:300px;top:110px;width:150px;height:150px;border-radius:50%;background:#fff6d0;box-shadow:0 0 80px 30px rgba(255,246,208,.45)"></div>')
        for k in range(40):
            s = sc.uid("tw")
            x, y, sz = sc.rng.uniform(40, 1880), sc.rng.uniform(30, 560), sc.rng.randint(10, 26)
            sc.html.append(f'<div id="{s}" class="abs" style="left:{x:.0f}px;top:{y:.0f}px">{star_svg("#fff8d0", sz)}</div>')
            cyc = sc.rng.uniform(0.9, 2.0)
            sc.tw(f'tl.fromTo("#{s}", {{opacity: 0.25, scale: 0.6}}, {{opacity: 1, scale: 1.1, duration: {cyc:.2f}, ease: "sine.inOut", yoyo: true, repeat: {max(1, int(D / cyc)) - 1}}}, {sc.rng.random():.2f});')
    else:
        for k in range(4):
            c = sc.img("cloud.svg", sc.rng.uniform(100, 1800), sc.rng.uniform(90, 330), sc.rng.randint(220, 360), None, "cl", extra="opacity:.92")
            sc.tw(f'tl.fromTo("#{c}", {{x: 0}}, {{x: {sc.rng.choice([-1, 1]) * sc.rng.randint(120, 260)}, duration: {D:.2f}, ease: "none"}}, 0);')
    if place == "sunset":
        sc.html.append('<div id="bg-sun" class="abs" style="left:1500px;top:200px;width:200px;height:200px;border-radius:50%;background:#ffd27a;box-shadow:0 0 90px 40px rgba(255,200,120,.55)"></div>')
        sc.tw(f'tl.fromTo("#bg-sun", {{y: 0}}, {{y: 420, duration: {D:.2f}, ease: "none"}}, 0);')
    if place in ("sky", "windy"):
        sc.html.append('<svg class="abs" style="left:0;top:0;opacity:.45" width="1920" height="1080">' + "".join(
            f'<path d="M-100,820 Q960,{60 + k * 22} 2020,820" fill="none" stroke="{c}" stroke-width="22"/>' for k, c in enumerate(RAINBOW)) + "</svg>")
    if place == "windy":
        for k in range(5):
            w = sc.uid("wind")
            sc.html.append(f'<svg id="{w}" class="abs" style="left:-300px;top:{140 + k * 90}px" width="260" height="60"><path d="M0,30 C60,0 120,60 180,30 C210,15 240,20 250,35" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity=".8"/></svg>')
            cyc = 2.4 + k * 0.3
            sc.tw(f'tl.fromTo("#{w}", {{x: 0}}, {{x: 2400, duration: {cyc:.2f}, ease: "none", repeat: {max(1, int(D / cyc)) - 1}}}, {k * 0.5:.2f});')
    sc.html.insert(0, '')
    return sc.build()


def sparkles_comp(D):
    sc = Scene("sparkles", D, 9)
    for k in range(34):
        s = sc.uid("am")
        x, y, sz = sc.rng.uniform(30, 1890), sc.rng.uniform(40, 860), sc.rng.randint(12, 30)
        c = sc.rng.choice(["#ffffff", "#ffe58a", "#ffc2e0", "#d8c6ff"])
        sc.html.append(f'<div id="{s}" class="abs" style="left:{x:.0f}px;top:{y:.0f}px;opacity:0">{star_svg(c, sz)}</div>')
        cyc = sc.rng.uniform(1.4, 2.6)
        sc.tw(f'tl.fromTo("#{s}", {{opacity: 0, scale: 0.3, rotation: 0}}, {{opacity: 0.95, scale: 1, rotation: 90, duration: {cyc / 2:.2f}, ease: "sine.inOut", yoyo: true, repeat: {max(2, int(D / cyc) * 2) - 1}}}, {sc.rng.uniform(0, 2):.2f});')
        sc.tw(f'tl.fromTo("#{s}", {{y: 0}}, {{y: -{sc.rng.randint(80, 220)}, duration: {D:.2f}, ease: "none"}}, 0);')
    return sc.build()


def captions_comp(groups, D):
    """groups: list of (start, end, [(text, wstart, wend), ...]) in film seconds."""
    sc = Scene("captions", D, 3)
    # one group on screen at a time: each group ends where the next one starts
    groups = sorted(groups, key=lambda g: g[0])
    groups = [(gs, min(ge, groups[i + 1][0]) if i + 1 < len(groups) else ge, ws) for i, (gs, ge, ws) in enumerate(groups)]
    assert all(a[1] <= b[0] for a, b in zip(groups, groups[1:]))
    sc.css.append(".cap { position: absolute; left: 0; width: 1920px; bottom: 60px; text-align: center; opacity: 0; }"
                  ".cap .pill { display: inline-block; padding: 12px 40px 16px; border-radius: 44px; background: rgba(255,255,255,.9);"
                  " box-shadow: 0 6px 0 rgba(200,180,240,.6); font: 800 60px/1.25 Nunito; color: #4b3a6b; }"
                  ".cap .w { display: inline-block; margin: 0 9px; }")
    for gi, (gs, ge, ws) in enumerate(groups):
        gid = f"cap{gi}"
        spans = "".join(f'<span id="{gid}-w{k}" class="w">{t}</span> ' for k, (t, _, _) in enumerate(ws))
        sc.html.append(f'<div id="{gid}" class="cap"><span class="pill">{spans}</span></div>')
        sc.tw(f'tl.fromTo("#{gid}", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.18, ease: "power2.out"}}, {gs:.2f});')
        for k, (_, a, b) in enumerate(ws):
            sc.tw(f'tl.to("#{gid}-w{k}", {{color: "#ff4f9a", scale: 1.12, duration: 0.08}}, {a:.2f});')
            sc.tw(f'tl.to("#{gid}-w{k}", {{color: "#8a5cf6", scale: 1, duration: 0.15}}, {max(b, a + 0.1):.2f});')
        sc.tw(f'tl.to("#{gid}", {{opacity: 0, duration: 0.12, ease: "power2.in"}}, {ge - 0.12:.2f});')
        sc.tw(f'tl.set("#{gid}", {{opacity: 0, visibility: "hidden"}}, {ge:.2f});')
    return sc.build()


def caption_groups(words, offset, limit_end):
    """Break at sentence ends or 5 words; one group visible at a time."""
    groups, cur = [], []
    for k, w in enumerate(words):
        cur.append(w)
        end_sentence = w["text"][-1:] in ".!?,"
        if end_sentence and len(cur) >= 2 or len(cur) >= 5 or k == len(words) - 1:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    out = []
    for gi, g in enumerate(groups):
        gs = offset + g[0]["start"] - 0.1
        nxt = offset + groups[gi + 1][0]["start"] - 0.12 if gi + 1 < len(groups) else min(limit_end, offset + g[-1]["end"] + 0.9)
        out.append((gs, max(nxt, offset + g[-1]["end"] + 0.05), [(w["text"], offset + w["start"], offset + w["end"]) for w in g]))
    return out


# ---------------------------------------------------------------- project assembly

def build_story(story, narr, words_dir, out, shared):
    sid = story["id"]
    proj = os.path.join(out, sid)
    if os.path.exists(proj):
        shutil.rmtree(proj)
    os.makedirs(os.path.join(proj, "compositions"))
    os.makedirs(os.path.join(proj, "assets", "vo"))
    for name in os.listdir(shared):
        src = os.path.join(shared, name)
        (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, os.path.join(proj, "assets", name))
    art = {f"{k}.svg": fn() for k, fn in A.FRIENDS.items()}
    art["grandma.svg"] = A.bunny("#efe8f5", "#cfc3dd", True, True)
    art.update({f"{k}.svg": fn() for k, fn in A.PROPS.items()})
    art["bg.svg"] = A.background(story["place"])
    for name, svgtext in art.items():
        open(os.path.join(proj, "assets", name), "w").write(svgtext)

    # ---- the clock: title, scenes, end (each a narrated line + breath)
    plan = [("title", f"{sid}_t", None)] + [(k, f"{sid}_{i}", i) for i, (k, _) in enumerate(story["scenes"])] + [("end", "end", None)]
    t, scenes, voices, groups = 0.0, [], [], []
    for kind, wav, idx in plan:
        src = os.path.join(narr, wav + ".wav")
        ln = wav_len(src)
        lead = 0.6 if kind == "title" else 0.5 if kind == "end" else LEAD
        tail = 1.3 if kind == "title" else 3.4 if kind == "end" else TAIL[kind]
        dur = round(lead + ln + tail, 2)
        words = []
        if idx is not None:
            words = json.load(open(os.path.join(words_dir, f"{wav}.json")))["words"]
            script = story["scenes"][idx][1].split()
            if len(script) == len(words):  # show the script's own words; the transcript only gives timing
                words = [dict(w, text=t) for w, t in zip(words, script)]
            words = [dict(w, start=w["start"] + lead, end=w["end"] + lead) for w in words]
            groups += caption_groups(words, t, t + dur - 0.05)
        shutil.copy(src, os.path.join(proj, "assets", "vo", f"{wav}.wav"))
        scenes.append((kind, idx, t, dur, words))
        voices.append((wav, t + lead, ln))
        t = round(t + dur, 2)
    D = round(t, 2)

    # ---- scene files
    host = []
    for n, (kind, idx, start, dur, words) in enumerate(scenes):
        cid = "title" if kind == "title" else "end" if kind == "end" else f"s{idx}"
        sc = Scene(cid, dur, hash((sid, cid)) & 0xFFFF)
        scene_html(kind, sc, story, words)
        open(os.path.join(proj, "compositions", f"{cid}.html"), "w").write(sc.build())
        host.append(f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{start}" '
                    f'data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:2"></div>')
    open(os.path.join(proj, "compositions", "bg.html"), "w").write(bg_comp(story, D))
    open(os.path.join(proj, "compositions", "sparkles.html"), "w").write(sparkles_comp(D))
    open(os.path.join(proj, "compositions", "captions.html"), "w").write(captions_comp(groups, D))

    # ---- sound: voice, music bed (two back-to-back copies of the 40 s loop), a few effects
    audio = [f'<audio id="vo-{w.replace("_", "-")}" class="clip" src="assets/vo/{w}.wav" data-start="{s:.2f}" data-duration="{ln:.2f}" data-track-index="5" data-volume="1"></audio>'
             for w, s, ln in voices]
    mt, k = 0.0, 0
    while mt < D:
        md = round(min(40.0, D - mt), 2)
        fades = (' data-fade-in="1.5"' if k == 0 else "") + (' data-fade-out="2.5"' if mt + md >= D - 0.01 else "")
        audio.append(f'<audio id="music{k}" class="clip" src="assets/lullaby.wav" data-start="{mt:.2f}" data-duration="{md}" data-track-index="6" data-volume="0.16"{fades}></audio>')
        mt += 40.0
        k += 1
    sfx = []
    for kind, idx, start, dur, _ in scenes:
        if kind == "friend":
            sfx.append(("pop", start + 0.27))
        if kind in ("intro", "letter", "title"):
            sfx.append(("sparkle", start + {"intro": 2.0, "letter": 0.35, "title": 0.5}[kind]))
        if kind == "draw":
            sfx.append(("sparkle", start + 0.1))
    audio += [f'<audio id="sfx{k}" class="clip" src="assets/sfx/{n}.mp3" data-start="{s:.2f}" data-duration="{ {'pop': 0.72, 'sparkle': 1.8}[n]}" data-track-index="{7 + k % 2}" data-volume="0.45"></audio>' for k, (n, s) in enumerate(sfx)]

    index = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>{story["title"]} - Castle of Unicorns</title>
<script src="assets/gsap.min.js"></script>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #fdf4ff; }}
#root {{ position: relative; width: 100%; height: 100%; font-family: Nunito, sans-serif; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="{W}" data-height="{H}" data-fps="30">
<div id="bg" data-composition-id="bg" data-composition-src="compositions/bg.html" data-start="0" data-duration="{D}" data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>
{chr(10).join(host)}
<div id="sparkles" data-composition-id="sparkles" data-composition-src="compositions/sparkles.html" data-start="0" data-duration="{D}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>
<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{D}" data-track-index="3" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:4"></div>
{chr(10).join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
'''
    open(os.path.join(proj, "index.html"), "w").write(index)
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
               "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
               "media": {"autoProxy": True}, "authoringSkill": "hyperframes"},
              open(os.path.join(proj, "hyperframes.json"), "w"), indent=2)
    json.dump({"id": sid, "name": story["title"]}, open(os.path.join(proj, "meta.json"), "w"), indent=2)
    print(f"{sid}: {D:.1f}s, {len(scenes)} scenes, {len(groups)} caption groups")
    return D


if __name__ == "__main__":
    stories_path, narr, words_dir, out, shared = sys.argv[1:6]
    only = sys.argv[6:]
    for st in json.load(open(stories_path)):
        if not only or st["id"] in only:
            build_story(st, narr, words_dir, out, shared)
