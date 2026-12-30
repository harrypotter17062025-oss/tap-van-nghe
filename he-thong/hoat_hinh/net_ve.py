"""Bộ vẽ: nhân vật chibi, đồ vật (SVG) và cọ sơn dầu (OpenCV)."""
import math, random
import numpy as np, cv2

O = "#5b3522"            # viền nâu
W, H = 1920, 1080


def el(cx, cy, rx, ry, f, o=O, w=5, extra=""):
    st = f'stroke="{o}" stroke-width="{w}"' if o else ""
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{f}" {st} {extra}/>'


def rc(x, y, w, h, f, r=0, o=O, sw=5, extra=""):
    st = f'stroke="{o}" stroke-width="{sw}"' if o else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{f}" {st} {extra}/>'


def pt(d, f="none", o=O, w=5, extra=""):
    st = f'stroke="{o}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if o else ""
    return f'<path d="{d}" fill="{f}" {st} {extra}/>'


def g(s, x=0, y=0, k=1, rot=0, flip=False, op=1):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({-k if flip else k},{k})" opacity="{op}">{s}</g>'


def limb(pts, w, col, o=O):
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    return pt(d, "none", o, w + 9) + pt(d, "none", col, w)


def ik(a, b, l1, l2, bend):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1, math.hypot(dx, dy))
    if d >= l1 + l2:
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    d = max(d, abs(l1 - l2) + 1)
    c = (l1 * l1 + d * d - l2 * l2) / (2 * d)
    h = math.sqrt(max(0, l1 * l1 - c * c))
    return (a[0] + dx / d * c - dy / d * h * bend, a[1] + dy / d * c + dx / d * h * bend)


def person(x, y, k=1, skin="#f3c9a2", hair="short", hc="#3b2a25", top="#3f8f8c", pants="#4a5a78", arms=None,
           mode="front", look=0.0, mood="smile", walk=None, legs=True, flip=False, glasses=False, stache=False,
           scarf=None, badge=False, inner=None, dots=None, pack=None, tilt=0, blink=False, collar=None, hold="", shadow=True, skirt=None,
           hs=1.2, sleeve="long", shorts=None, dress=None, aodai=False, stripes=None, cap=None, shades=False, lany="#6a3fa0", trim=None, wide=1.0, vest=None, non=False):
    """Gốc toạ độ ở bàn chân, cao khoảng 370."""
    s = ""
    if shadow and legs:
        s += el(0, 0, 85, 15, "#3a2f1e", None, 0, 'opacity=".35"')
    arms = arms or ((-62, -112), (62, -112))
    bob = 0
    # chân
    if legs:
        if walk is None:
            f = [(-24, -8), (24, -8)]
        else:
            a = math.sin(walk)
            f = [(-36 * a, -8 - max(0, math.cos(walk)) * 14), (36 * a, -8 - max(0, -math.cos(walk)) * 14)]
            bob = -abs(math.cos(walk)) * 5
        for i, (fx, fy) in enumerate(f):
            hip = (-20 + 40 * i, -108 + bob) if walk is None else (-8 + 16 * i, -108 + bob)
            kn = ik(hip, (fx, fy - 6), 52, 52, -1)
            mid = kn if walk is not None else ((hip[0] + fx) / 2, (hip[1] + fy) / 2)
            bare = shorts or (dress and not aodai)
            s += limb([hip, mid, (fx, fy - 6)], 26 if bare else 32, skin if bare else pants)
            if shorts: s += limb([hip, (hip[0] * .3 + mid[0] * .7, hip[1] * .3 + mid[1] * .7)], 34, shorts)
            s += el(fx + (8 if walk is not None else (-4 + 8 * i)), fy, 25, 12, "#6b4a3a")
    if skirt:
        s += pt("M-48,-130 L-66,-52 Q0,-36 66,-52 L48,-130 Z", skirt)
    b = ""
    if pack and mode != "back":
        b += rc(-66, -222, 132, 108, pack, 24)
    head = (0, -300)
    hb = ""
    if hair in ("long", "bob", "pony", "mid"):
        lo = {"long": -170, "bob": -246, "pony": -262, "mid": -205}[hair]
        hb += pt(f"M-74,-300 C-86,-395 86,-395 74,-300 Q84,{(lo-300)/2:.0f} 66,{lo} Q0,{lo+14} -66,{lo} Q-84,{(lo-300)/2:.0f} -74,-300 Z", hc)
    if hair == "pony":
        hb += pt("M56,-340 Q122,-350 112,-262 Q104,-222 84,-218 Q92,-280 52,-312 Z", hc)
    if hair == "bun":
        hb += el(0, -378, 30, 26, hc)
    H0 = f'<g transform="rotate({tilt} 0 -240) translate(0,{240*(hs-1):.1f}) scale({hs})">'
    if mode != "back":
        b += H0 + hb + "</g>"
    b += rc(-17, -256, 34, 44, skin, 8)
    # thân
    if wide != 1: b += f'<g transform="scale({wide},1)">'
    TOR = "M-30,-234 Q-58,-230 -58,-198 L-54,-98 Q0,-86 54,-98 L58,-198 Q58,-230 30,-234 Q0,-222 -30,-234 Z"
    b += pt(TOR, top)
    if stripes:
        b += "".join(rc(x, -226 if abs(x + 8) < 30 else -216, 15, 124, stripes, 0, None) for x in (-48, -20, 8, 36)) + pt(TOR, "none")
    if wide != 1: b += "</g>"
    if dress:
        hem = -14 if aodai else dress; ww = 60 if aodai else 78
        b += pt(f"M-54,-128 L{-ww},{hem} Q0,{hem+14} {ww},{hem} L54,-128", top)
        if aodai: b += pt(f"M40,-108 L46,{hem+4}", "none", O, 3) + "".join(flower(x, y, 8, "#ffffff", "#f6d36b", None) for x, y in [(-30, -60), (6, -40), (-8, -92), (26, -76)])
        else: b += pt(f"M-26,-100 L-36,{hem} M22,-100 L32,{hem}", "none", O, 3, 'opacity=".4"')
    if mode != "back":
        if inner:
            b += pt("M-18,-229 Q0,-222 18,-229 L22,-94 Q0,-90 -22,-94 Z", inner, O, 4)
        else:
            b += pt("M-20,-231 L0,-206 L20,-231", collar or "none", O, 4)
            b += pt("M0,-206 L0,-94", "none", O, 3, 'opacity=".55"')
        if dots:
            for i, (dx, dy) in enumerate([(-34, -190), (30, -178), (-26, -150), (36, -132), (-36, -116), (14, -112), (14, -200)]):
                b += flower(dx, dy, 7, dots, "#f6d36b", None)
        if trim: b += pt("M-24,-232 L-30,-212 L-4,-198 L0,-208 L4,-198 L30,-212 L24,-232", "none", O, 11) + pt("M-24,-232 L-30,-212 L-4,-198 L0,-208 L4,-198 L30,-212 L24,-232", "none", trim, 5)
        if badge:
            b += pt("M-22,-230 L0,-160 L22,-230", "none", lany, 6) + rc(-15, -162, 30, 38, "#fdf6e6", 4, O, 3) + rc(-9, -154, 18, 13, "#7fb3d8", 2, None)
    if pack and mode == "back":
        b += rc(-46, -226, 92, 112, pack, 24) + rc(-32, -172, 64, 46, pack, 12, O, 4) + pt("M-14,-226 Q0,-244 14,-226", "none")
    elif pack:
        b += pt("M-40,-230 L-36,-120", "none", O, 17) + pt("M-40,-230 L-36,-120", "none", pack, 9)
        b += pt("M40,-230 L36,-120", "none", O, 17) + pt("M40,-230 L36,-120", "none", pack, 9)
    # đầu
    h = H0
    l = look * 18
    if mode == "back":
        h += hb + el(-66, -296, 11, 15, skin) + el(66, -296, 11, 15, skin)
        h += pt("M-68,-300 C-78,-392 78,-392 68,-300 Q64,-248 0,-240 Q-64,-248 -68,-300 Z", "#9a9794" if hair == "grey" else (skin if hair == "bald" else hc))
        h += pt("M-20,-350 Q-34,-310 -28,-270 M14,-352 Q28,-310 22,-268", "none", "#ffffff", 4, 'opacity=".18"')
    else:
        h += el(-66 + l * .3, -294, 11, 15, skin) + el(66 + l * .3, -294, 11, 15, skin)
        h += pt("M-66,-302 C-68,-376 68,-376 66,-302 C66,-258 34,-238 0,-237 C-34,-238 -66,-258 -66,-302 Z", skin)
        h += el(-38 + l, -274, 13, 8, "#ee8f7c", None, 0, 'opacity=".55"') + el(38 + l, -274, 13, 8, "#ee8f7c", None, 0, 'opacity=".55"')
        for sx in (-1, 1):
            ex = sx * 25 + l
            if mood == "scared":
                h += el(ex, -296, 17, 20, "#ffffff", O, 4) + el(ex, -294, 5, 6, "#3a241b", None)
            elif mood == "peek" and sx < 0: h += pt(f"M{ex-13},-302 L{ex+9},-293 L{ex-13},-284", "none", "#3a241b", 5.5)
            elif mood == "tense": h += pt(f"M{ex-12*sx},-303 L{ex+10*sx},-294 L{ex-12*sx},-285", "none", "#3a241b", 5.5)
            elif mood in ("happy", "tender") or blink:
                q = 10 if mood == "happy" and not blink else -8
                h += pt(f"M{ex-11},{-294 + (4 if q>0 else 0)} Q{ex},{-294-q} {ex+11},{-294 + (4 if q>0 else 0)}", "none", "#3a241b", 5)
            else:
                h += el(ex, -294, 10, 13.5, "#3a241b", None) + el(ex + 3 + look, -299, 3.8, 4.6, "#fff", None) + el(ex - 3, -288, 2, 2.2, "#fff", None)
            by = -318 if mood != "sad" else -316
            sl = -4 * sx if mood == "sad" else 0
            h += pt(f"M{ex-11},{by - sl} Q{ex},{by-7} {ex+11},{by + sl}", "none", "#4a3026" if hair != "grey" else "#7c7a78", 4.5)
        h += pt(f"M{l*1.2-3},{-281} q4,5 8,0", "none", "#b9764f", 4)
        if mood in ("happy", "talk"):
            h += pt(f"M{l-16},-266 Q{l},-262 {l+16},-266 Q{l+12},-246 {l},-246 Q{l-12},-246 {l-16},-266 Z", "#a5362f", O, 4)
        elif mood == "scared": h += pt(f"M{l-20},-262 Q{l-10},-272 {l},-264 Q{l+10},-272 {l+20},-262 Q{l+16},-240 {l},-240 Q{l-16},-240 {l-20},-262 Z", "#a5362f", O, 4)
        elif mood in ("tense", "peek"): h += pt(f"M{l-17},-258 q6,-7 11,0 q6,7 12,0 q6,-7 11,0", "none", O, 4.5)
        elif mood == "sad":
            h += pt(f"M{l-11},-257 Q{l},-263 {l+11},-257", "none", O, 4.5)
        else:
            h += pt(f"M{l-14},-264 Q{l},-252 {l+14},-264", "none", O, 4.5)
        if stache:
            h += pt(f"M{l-20},-268 Q{l-8},-279 {l},-273 Q{l+8},-279 {l+20},-268 Q{l},-265 {l-20},-268 Z", "#8b8784", O, 3)
        if hair == "bald": h += pt("M-24,-350 Q-4,-362 18,-354", "none", "#ffffff", 5, 'opacity=".45"')
        if hair == "quiff":
            h += pt("M-70,-292 C-80,-350 -66,-384 -30,-394 C0,-412 60,-404 72,-366 Q82,-340 70,-292 L60,-318 Q56,-338 36,-344 Q-6,-334 -34,-352 Q-50,-336 -58,-312 Z", hc)
            h += pt("M-40,-368 Q0,-392 48,-368 M-20,-356 Q14,-370 44,-354", "none", "#ffffff", 3.5, 'opacity=".22"')
        if hair in ("short", "grey"):
            c = hc if hair == "short" else "#9a9794"
            h += pt("M-70,-294 C-84,-390 -22,-394 4,-384 C60,-396 84,-340 70,-294 L60,-314 Q48,-336 20,-332 Q-4,-322 -18,-338 Q-34,-320 -58,-316 Z", c)
        elif hair == "spike":
            h += pt("M-70,-296 C-84,-360 -62,-372 -60,-386 L-36,-378 L-22,-402 L2,-384 L24,-402 L34,-378 L62,-382 C68,-356 78,-340 70,-296 L58,-322 L38,-334 L18,-322 L-4,-338 L-24,-322 L-46,-332 L-58,-314 Z", hc)
        elif hair in ("long", "bob", "pony", "mid"):
            h += pt("M-72,-280 C-88,-392 88,-392 72,-280 L62,-312 Q40,-322 26,-342 Q-6,-316 -60,-314 Z", hc)
        elif hair == "bun":
            h += pt("M-70,-286 C-84,-384 84,-384 70,-286 Q62,-330 6,-350 Q-52,-334 -70,-286 Z", hc)
            h += pt("M-40,-352 Q-20,-366 6,-364", "none", "#ffffff", 4, 'opacity=".25"')
        if glasses:
            h += el(-25 + l, -295, 18, 17, "#ffffff", "#4a3026", 4, 'fill-opacity=".18"') + el(25 + l, -295, 18, 17, "#ffffff", "#4a3026", 4, 'fill-opacity=".18"')
            h += pt(f"M{l-7},-296 L{l+7},-296", "none", "#4a3026", 4)
        if shades: h += pt(f"M{l-46},-306 H{l-5} Q{l-6},-276 {l-26},-276 Q{l-46},-278 {l-46},-306 Z M{l+5},-306 H{l+46} Q{l+46},-278 {l+26},-276 Q{l+6},-276 {l+5},-306 Z M{l-8},-302 H{l+8}", "#2d2730") + pt(f"M{l-38},-298 l10,0 M{l+13},-298 l10,0", "none", "#fff", 4, 'opacity=".5"')
    if cap: h += pt("M-72,-318 C-72,-396 72,-396 72,-318 Q0,-334 -72,-318 Z", cap) + (pt(f"M{-50+l*1.5},-322 Q{l*2},-296 {56+l*1.5},-322 Q{l},-340 {-50+l*1.5},-322 Z", cap) if mode != "back" else "") + el(0, -378, 7, 5, cap)
    if non: h += pt("M-112,-326 L0,-424 L112,-326 Q0,-296 -112,-326 Z", "#efdca6") + pt("M-74,-334 Q0,-314 74,-334 M-38,-366 Q0,-354 38,-366", "none", O, 3, 'opacity=".5"')
    h += "</g>"
    b += h
    if scarf:
        b += pt("M-44,-242 Q0,-214 44,-242 Q52,-222 40,-214 Q0,-192 -40,-214 Q-52,-222 -44,-242 Z", scarf)
        if mode != "back":
            b += pt("M14,-212 L38,-216 L42,-150 L20,-146 Z", scarf)
    b += hold
    for i, t in enumerate(arms):
        if t is None:
            continue
        sh = (-46 if i == 0 else 46, -206)
        e = ik(sh, t, 56, 56, 1 if i == 0 else -1)
        if t[1] < -215:
            e = ik(sh, t, 56, 56, -1 if i == 0 else 1)
        if sleeve == "long": b += limb([sh, e, t], 25, top)
        else:
            b += limb([sh, e, t], 21, skin)
            if sleeve == "short": b += limb([sh, (sh[0] * .3 + e[0] * .7, sh[1] * .3 + e[1] * .7)], 28, top)
        b += el(t[0], t[1], 15, 15, skin)
        # khớp vai liền với thân
        b += el(sh[0], sh[1], 12, 12, top if sleeve != "none" else skin, None)
    s += g(b, 0, bob)
    return g(s, x, y, k, 0, flip)


def flower(x, y, r, c="#f59ab0", m="#f3c24f", o="#c9617c", rot=0):
    s = ""
    for i in range(5):
        a = math.radians(rot + i * 72 - 90)
        s += el(x + math.cos(a) * r * .62, y + math.sin(a) * r * .62, r * .5, r * .5, c, o, max(1.2, r * .07))
    return s + el(x, y, r * .27, r * .27, m, None)


def bud(x, y, r, c="#ef7f9b"):
    return el(x, y, r * .5, r * .7, c, "#b9506c", 2)


def branch(seed, pts, w=16, n=26, r=(16, 30), bloom=1.0, spread=34):
    """Cành đào: thân cong và hoa rải dọc cành."""
    R = random.Random(seed)
    s, P = "", [np.array(p, float) for p in pts]
    d = f"M{P[0][0]},{P[0][1]} " + " ".join(f"L{p[0]:.0f},{p[1]:.0f}" for p in P[1:])
    s += pt(d, "none", O, w + 8) + pt(d, "none", "#8a5a40", w)
    tw, fl = "", ""
    for i in range(n):
        j = R.randrange(len(P) - 1)
        q = P[j] + (P[j + 1] - P[j]) * R.random()
        e = q + np.array([R.uniform(-1, 1), R.uniform(-1, .8)]) * spread * R.uniform(.5, 1.7)
        tw += pt(f"M{q[0]:.0f},{q[1]:.0f} L{e[0]:.0f},{e[1]:.0f}", "none", "#7a4b34", max(3, w * .3))
        rr = R.uniform(*r)
        fl += flower(e[0], e[1], rr, R.choice(["#f7a8bb", "#f48fa9", "#fbc6d2"]), rot=R.uniform(0, 72)) if R.random() < bloom else bud(e[0], e[1], rr * .8)
        if R.random() < .3:
            fl += pt(f"M{e[0]+rr*.6:.0f},{e[1]:.0f} q{rr*.6:.0f},{-rr*.8:.0f} {rr*1.2:.0f},{-rr*.2:.0f} q{-rr*.5:.0f},{rr*.5:.0f} {-rr*1.2:.0f},{rr*.2:.0f} Z", "#8fbf5a", "#5d8a3c", 2)
    return s + tw + fl


def peachtree(x, y, k, seed, sway=0):
    s = pt("M-12,0 Q-22,-90 -6,-170 L10,-170 Q24,-90 16,0 Z", "#8a5a40")
    for i, p in enumerate([[(0, -160), (-70, -240), (-150, -290)], [(2, -165), (10, -270), (-30, -370)], [(4, -160), (80, -240), (150, -310)], [(0, -120), (-60, -160), (-120, -170)], [(6, -130), (70, -170), (130, -190)]]):
        s += branch(seed + i, p, 10, 24, (12, 21), .93, 38)
    return g(s, x, y, k, sway)


def suitcase(x, y, k=1, c="#d9764a", handle=True):
    s = el(0, 0, 60, 9, "#3a2f1e", None, 0, 'opacity=".3"')
    if handle:
        s += pt("M-20,-118 L-20,-172 L20,-172 L20,-118", "none", O, 10) + pt("M-20,-118 L-20,-172 L20,-172 L20,-118", "none", "#cfc7b6", 4)
    s += el(-32, -6, 9, 9, "#4b4440") + el(32, -6, 9, 9, "#4b4440") + rc(-50, -122, 100, 112, c, 14)
    for i in (-24, 0, 24):
        s += pt(f"M{i},-108 L{i},-24", "none", O, 3, 'opacity=".5"')
    return g(s + rc(-12, -112, 24, 14, "#f6d36b", 4, O, 3), x, y, k)


def lantern(x, y, k=1, rot=0):
    s = pt("M0,-70 L0,-34", "none", O, 4) + el(0, 0, 36, 33, "#dd4433") + pt("M-14,-30 Q-26,0 -14,30 M14,-30 Q26,0 14,30 M0,-32 L0,32", "none", "#f0b03f", 3)
    s += rc(-16, -40, 32, 10, "#f0b03f", 3, O, 3) + rc(-16, 30, 32, 10, "#f0b03f", 3, O, 3) + pt("M-8,42 L-8,68 M0,42 L0,74 M8,42 L8,68", "none", "#f0b03f", 4)
    return g(s, x, y, k, rot)


def wheel(x, y, r, a, c="#6d6660"):
    s = el(0, 0, r, r, c, O, r * .09) + el(0, 0, r * .8, r * .8, "#a39a8d", O, r * .06)
    for i in range(6):
        t = a + i * math.pi / 3
        s += pt(f"M0,0 L{math.cos(t)*r*.76:.1f},{math.sin(t)*r*.76:.1f}", "none", O, r * .15) + pt(f"M0,0 L{math.cos(t)*r*.76:.1f},{math.sin(t)*r*.76:.1f}", "none", "#7d746a", r * .08)
    return g(s + el(0, 0, r * .24, r * .24, "#d5493a", O, r * .06), x, y)


def train(x, y, k, a=0, cars=3, flowers=True):
    """Đầu tàu ở bên phải, (x, y) là mũi tàu chạm ray."""
    s = ""
    for c in range(cars):
        x0 = -470 - (c + 1) * 455
        s += rc(x0 + 440, -52, 30, 14, "#4b4440", 3)
        s += rc(x0, -205, 442, 172, "#f7ead0", 14) + rc(x0 + 3, -98, 436, 62, "#2f77a8", 4, None) + rc(x0 + 3, -110, 436, 13, "#d9473a", 0, None)
        s += rc(x0, -216, 442, 22, "#8d98a0", 10)
        for i in range(6):
            s += rc(x0 + 30 + i * 66, -180, 48, 52, "#bfe3e8", 8, O, 4) + pt(f"M{x0+38+i*66},-138 l20,-32", "none", "#fff", 5, 'opacity=".7"')
        s += rc(x0, -205, 442, 172, "none", 14)
        for wx in (70, 130, 312, 372):
            s += wheel(x0 + wx, -26, 26, a)
    s += pt("M-470,-34 L-470,-222 L-150,-222 Q-60,-220 -30,-130 L-8,-60 Q-4,-34 -24,-34 Z", "#d9473a")
    s += pt("M-468,-118 L-24,-118 L-12,-84 L-468,-84 Z", "#f6c94f", O, 3)
    s += pt("M-150,-204 L-108,-202 Q-76,-190 -58,-140 L-150,-140 Z", "#bfe3e8") + pt("M-136,-150 l26,-40", "none", "#fff", 6, 'opacity=".7"')
    for i in range(4):
        s += rc(-440 + i * 62, -196, 44, 42, "#b93c31", 6, O, 4)
    s += rc(-420, -244, 160, 24, "#8d98a0", 6) + el(-30, -64, 15, 15, "#fff3b8")
    for wx in (-410, -345, -280, -175, -110):
        s += wheel(wx, -26, 26, a)
    if flowers:
        for i, (fx, fy) in enumerate([(-60, -100), (-92, -104), (-32, -98), (-124, -98)]):
            s += flower(fx, fy, 23, ["#f7a8bb", "#f48fa9"][i % 2], rot=i * 20)
    return g(s, x, y, k)


def puff(x, y, r, op=.9):
    return g("".join(el(a * r, b * r, c * r, c * r * .9, "#fff8ea", None) for a, b, c in [(0, 0, .8), (.7, .15, .6), (-.7, .2, .6), (.2, -.5, .6)]), x, y, 1, 0, False, op)


def petals(t, seed=1, n=16, k=1):
    R = random.Random(seed); s = ""
    for _ in range(n):
        x0, y0, v, r, ph = R.uniform(-100, W), R.uniform(0, H), R.uniform(70, 150), R.uniform(8, 15) * k, R.uniform(0, 6)
        y = (y0 + v * t) % (H + 60) - 30
        x = (x0 + 60 * t + 26 * math.sin(t * 1.6 + ph)) % (W + 80) - 40
        s += g(el(0, 0, r, r * .55, R.choice(["#f9b7c6", "#f58fa9", "#fde0e4"]), "#d9758f", 1.5), x, y, 1, math.degrees(math.sin(t * 2 + ph)) * .9 + ph * 50)
    return s


# ---------- cọ sơn dầu ----------
def paint(ref, seed=0, passes=((34, 90, 1.0), (17, 52, 1.5), (9, 30, 1.9), (5, 17, 1.5))):
    """ref BGR -> tranh nhiều lớp nét cọ. Lớp sau chỉ đắp chỗ còn lệch màu."""
    rng = np.random.default_rng(seed)
    h, w = ref.shape[:2]
    canvas = cv2.GaussianBlur(ref, (0, 0), 25)
    n1 = cv2.resize(rng.random((5, 8), np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(rng.random((9, 14), np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    for pi, (wd, ln, dens) in enumerate(passes):
        rb = cv2.GaussianBlur(ref, (0, 0), max(.8, wd * .22))
        gray = cv2.cvtColor(rb, cv2.COLOR_BGR2GRAY).astype(np.float32)
        gx, gy = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=5)
        gx, gy = cv2.GaussianBlur(gx, (0, 0), 3), cv2.GaussianBlur(gy, (0, 0), 3)
        mag = np.hypot(gx, gy)
        hsv = cv2.cvtColor(rb, cv2.COLOR_BGR2HSV)
        n = int(w * h / (wd * ln) * dens * 1.25)
        xs, ys = rng.integers(0, w, n), rng.integers(0, h, n)
        diff = np.abs(rb.astype(np.int16) - canvas).sum(2)
        jit = rng.normal(0, 1, (n, 4))
        out = canvas.copy()
        for i in range(n):
            x, y = xs[i], ys[i]
            m = mag[y, x]
            if pi >= 2 and diff[y, x] < 26 and m < 60 and rng.random() < .72:
                continue
            hh, ss, _ = hsv[y, x]
            green = 32 < hh < 85 and ss > 70
            if m > 160:
                a = math.atan2(gx[y, x], -gy[y, x]); L = ln * .6
            elif green:
                a = -math.pi / 2 + jit[i, 0] * .45; L = ln * .5
            else:
                a = (n1[y, x] - .5) * 2.4 + (n2[y, x] - .5) * 1.2 + jit[i, 0] * .12; L = ln
            L *= .7 + .6 * abs(jit[i, 1]) ** .5
            c = rb[y, x].astype(np.float32) + jit[i, 2] * (7 if pi < 3 else 5) + np.array([jit[i, 3] * 3, 0, -jit[i, 3] * 3])
            c = tuple(float(v) for v in np.clip(c, 0, 255))
            dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
            mx, my = x - dy * .12, y + dx * .12
            p = np.array([[x - dx, y - dy], [mx, my], [x + dx, y + dy]], np.float32)
            cv2.polylines(out, [np.round(p * 8).astype(np.int32)], False, c, max(2, int(wd * (.75 + .3 * rng.random()))), cv2.LINE_AA, 3)
        canvas = cv2.addWeighted(out, .9, canvas, .1, 0)
    gn = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), .8) * 6
    return np.clip(canvas + gn[..., None], 0, 255).astype(np.uint8)


def brush_texture(seed=3):
    """Vân cọ ngang để phủ lên nhân vật, giá trị quanh 1."""
    rng = np.random.default_rng(seed)
    t = np.full((H, W), 128, np.uint8)
    for _ in range(16000):
        x, y, L = rng.integers(0, W), rng.integers(0, H), rng.integers(14, 46)
        a = rng.normal(-.12, .16)
        cv2.line(t, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), int(np.clip(128 + rng.normal(0, 34), 40, 215)), int(rng.integers(2, 6)), cv2.LINE_AA)
    return (1 + (cv2.GaussianBlur(t, (0, 0), .8).astype(np.float32) - 128) / 128 * .2)[..., None]
