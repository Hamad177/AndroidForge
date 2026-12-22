"""Starline artwork as one list of paths -> SVG (web) + VectorDrawable (Android), so both stay identical.
viewBox 200x220, facing right, hooves touch the ground at y=212 around x=95, horn tip at (150,12)."""
import math, sys
OUT = "#d8c8ea"; COAT = "#fffaf7"; COAT2 = "#f4ecf6"; LAV = "#c9b3ec"; LAV2 = "#a98bd9"; GOLD = "#f2c14e"; GOLD2 = "#fff0b8"
def ell(cx, cy, rx, ry): return f"M{cx-rx},{cy} a{rx},{ry} 0 1,0 {2*rx},0 a{rx},{ry} 0 1,0 {-2*rx},0 Z"
def star(cx, cy, r):
    pts = [(cx + (r if i % 2 == 0 else r*.45)*math.sin(i*math.pi/5), cy - (r if i % 2 == 0 else r*.45)*math.cos(i*math.pi/5)) for i in range(10)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
P = []  # (d, fill, stroke, width, alpha, cap)
def fill(d, f, s=OUT, w=2, a=1): P.append((d, f, s, w, a, "round"))
def line(d, s, w, a=1, cap="round"): P.append((d, None, s, w, a, cap))
def leg(d, coat, hoof_d):                     # outlined thick stroke + flat golden hoof
    line(d, OUT, 19); line(d, coat, 15); line(hoof_d, "#d9a93a", 18, cap="butt"); line(hoof_d, GOLD, 14, cap="butt")

# soft ground shadow
fill(ell(98, 212, 52, 5), "#cdbfe6", None, 0, .35)
# tail
fill("M58,122 C28,110 12,144 26,166 C34,178 26,190 14,186 C24,204 58,198 54,170 C62,180 58,190 52,194 C70,190 66,168 58,158 C54,148 56,138 64,134 Z", LAV)
line("M50,130 C34,134 30,156 40,172", LAV2, 2.2); line("M44,176 C42,186 34,190 26,190", LAV2, 2)
# far legs (slightly shaded)
leg("M66,150 L66,200", COAT2, "M66,200 L66,207")
leg("M118,150 L119,200", COAT2, "M119,200 L119,207")
# near legs: back straight, front raised (bent knee, hoof forward)
leg("M84,150 L84,201", COAT, "M84,201 L84,209")
leg("M128,150 L134,176 L144,186", COAT, "M144,186 L150,191")
# body
fill("M52,140 C50,116 70,106 96,108 C122,110 142,118 142,142 C142,164 122,172 96,172 C70,172 54,162 52,140 Z", COAT)
# golden star spots on the rump
for x, y, r in [(68, 128, 5), (78, 140, 3.6), (64, 146, 3)]: fill(star(x, y, r), GOLD, "#d9a93a", .8)
# neck
fill("M108,134 C108,106 120,90 132,82 L156,94 C148,110 142,124 141,146 Z", COAT, None, 0)
line("M141,140 C142,124 148,110 155,96", OUT, 2)
# mane down the back of the neck
fill("M132,36 C106,34 90,56 96,80 C100,96 88,108 96,126 C100,136 110,136 108,124 C114,132 124,134 122,122 C128,128 134,124 130,114 C124,100 122,90 126,80 C132,66 130,56 140,48 Z", LAV)
line("M118,46 C104,58 102,78 106,98", LAV2, 2); line("M110,100 C106,110 104,118 102,126", LAV2, 2); line("M124,74 C118,90 118,104 124,118", LAV2, 1.8)
# head
fill(ell(142, 70, 30, 29), COAT)
# ear with pink inside
fill("M120,54 L121,30 L136,46 Z", COAT); fill("M123,48 L124,36 L132,46 Z", "#ffd0dc", None, 0)
# muzzle, nostril, smile
fill(ell(161, 86, 20, 15), "#ffd6dc", "#efb7c4", 1.6)
fill(ell(170, 81, 2, 2.6), "#c98c9e", None, 0)
line("M154,94 C159,99 166,99 170,94", "#9c6b82", 2)
# rosy cheek
fill(ell(130, 84, 7.5, 4.8), "#ffb7c5", None, 0, .7)
# big eye with shine and lashes
fill(ell(143, 67, 5.5, 7), "#3d2f55", None, 0)
fill(ell(145, 64, 2, 2.2), "#ffffff", None, 0)
line("M147,61 L151,58", "#3d2f55", 1.6); line("M148,64 L152,62", "#3d2f55", 1.6)
# forelock over the forehead
fill("M128,44 C142,36 158,42 156,56 C150,50 144,50 138,56 C136,50 132,48 128,50 Z", LAV)
line("M134,46 C142,44 150,46 152,52", LAV2, 1.8)
# horn glow + golden spiral horn
fill(ell(150, 22, 16, 16), "#fff3b0", None, 0, .45)
fill("M139,46 L152,44 L150,12 Z", GOLD, "#d9a93a", 1.4)
for y in (38, 30, 22): line(f"M{141+ (46-y)*.33:.1f},{y+2} L{151-(46-y)*.03:.1f},{y-2}", GOLD2, 1.8)

def svg():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 220">']
    for d, f, s, w, a, cap in P:
        attrs = f'd="{d}" fill="{f or "none"}"'
        if s and w: attrs += f' stroke="{s}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"'
        if a != 1: attrs += f' opacity="{a}"'
        out.append(f"<path {attrs}/>")
    return "".join(out) + "</svg>"
def vector():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Starline the Unicorn. Generated from the same path list as the SVG in web/index.html; keep both in sync. -->',
           '<vector xmlns:android="http://schemas.android.com/apk/res/android"',
           '    android:width="200dp" android:height="220dp" android:viewportWidth="200" android:viewportHeight="220">']
    for d, f, s, w, a, cap in P:
        attrs = [f'android:pathData="{d}"']
        if f: attrs.append(f'android:fillColor="{f}"'); a != 1 and attrs.append(f'android:fillAlpha="{a}"')
        if s and w:
            attrs += [f'android:strokeColor="{s}"', f'android:strokeWidth="{w}"', f'android:strokeLineCap="{cap}"', 'android:strokeLineJoin="round"']
            if a != 1: attrs.append(f'android:strokeAlpha="{a}"')
        out.append("    <path " + " ".join(attrs) + " />")
    return "\n".join(out + ["</vector>", ""])
if __name__ == "__main__":
    open(sys.argv[1], "w").write(svg()); open(sys.argv[2], "w").write(vector())
