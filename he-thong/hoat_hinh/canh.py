"""Toàn bộ cảnh của phim và bảng thời gian.

Mỗi cảnh có hai hàm: nền b_*() được quét cọ một lần, hình f_*(t, u) vẽ lại 10 lần mỗi giây
(t là giây trong cảnh, u chạy từ 0 đến 1). Cảnh từ giây 30 cắt theo ô nhịp 2,5 giây của bài hát.
"""

import base64, functools, math, random, re

import cv2

from .cau_hinh import ANH_DIR, TEN
from .net_ve import *

SON = dict(hair="quiff", hc="#2b2220", top="#6f4fa3", inner="#2f2d38", glasses=True, pants="#46587c", scarf="#d8473b")
SONW = dict(hair="quiff", hc="#2b2220", top="#2f2d38", trim="#ffffff", sleeve="short", glasses=True, pants="#5a5f70", badge=True)
MOM = dict(hair="bun", hc="#4a3a35", top="#c4586e", dots="#fbd9e6", pants="#3d3a4a", skin="#f0c39b")
DAD = dict(hair="grey", top="#a9713f", collar="#f6ead2", pants="#555048", glasses=True, stache=True, skin="#e9b78d")
# Đồng nghiệp: gợi theo tóc, trang phục và phụ kiện trong ảnh của phòng
TEAM = [dict(hair="short", hc="#2c2523", top="#f7f1e4", collar="#ffffff", sleeve="short", pants="#454a5c", glasses=True, badge=True),
        dict(hair="long", hc="#3a2620", top="#f6e4e0", pants="#4d4a63", badge=True, skin="#f8d3b0"),
        dict(hair="bald", top="#2f9e68", collar="#48b981", sleeve="short", pants="#8a7a68", badge=True, skin="#e8b68b"),
        dict(hair="bob", hc="#2f2422", top="#fff6ea", dress=-62, sleeve="short", badge=True, skin="#f8d3b0"),
        dict(hair="pony", hc="#2f2522", top="#6a3fa0", collar="#ef7d32", sleeve="short", pants="#4a4650", badge=True),
        dict(hair="short", hc="#2b2422", top="#3c4a68", sleeve="short", pants="#6a5a4a", badge=True, glasses=True, wide=1.12, skin="#efc096")]
JER = dict(hair="short", hc="#241f1f", top="#ffffff", stripes="#7cc0e6", sleeve="short", pants="#2f2f38", glasses=True)
NAVY = dict(hair="bob", hc="#241f1f", top="#343a66", dress=-26, sleeve="none", shades=True, skin="#f8d3b0")
TANK = dict(hair="spike", hc="#241f1f", top="#2f2d35", sleeve="none", shorts="#2f2d35", skin="#e8b68b")
BALD = dict(hair="bald", top="#cf3b3f", sleeve="short", shorts="#8a8a62", skin="#e8b68b")
CAPG = dict(hair="long", hc="#3a2620", top="#6a3fa0", collar="#ef7d32", sleeve="short", shorts="#fff4ea", cap="#d13a3a", skin="#f6cfa8")
WHT = dict(hair="bob", hc="#2f2422", top="#fffaf0", dress=-60, sleeve="none", skin="#f8d3b0")
BIG = dict(hair="short", hc="#2b2422", top="#3c4a68", sleeve="short", shorts="#4a5470", glasses=True, wide=1.15, skin="#efc096")
TRIP = dict(hair="quiff", hc="#2b2220", top="#2f2d38", trim="#ffffff", sleeve="short", glasses=True, shorts="#c9b48e")
AD = [dict(hair="long", hc="#241f1f", top="#c3b2ea", glasses=True), dict(hair="long", hc="#3a2620", top="#f7c6cf"), dict(hair="long", hc="#b8432f", top="#6f9fb8"), dict(hair="bob", hc="#2f2422", top="#c3b2ea"), dict(hair="long", hc="#2f2422", top="#fbf0dc"), dict(hair="bob", hc="#241f1f", top="#cf3040"), dict(hair="pony", hc="#3a2620", top="#f7b9c6")]
for d in AD: d.update(aodai=True, dress=-14, pants="#fffaf0", skin="#f8d3b0")
def P(who, x, y, k, **kw): return person(x, y, k, **{**who, **kw})

def defs(*gr):
    s = "<defs>"
    for i, stops in enumerate(gr):
        s += f'<linearGradient id="g{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>"
    return s + "</defs>"
SKY = [(0, "#5fa6c0"), (.45, "#a4cfc0"), (.8, "#f0e0a8"), (1, "#f8cf94")]
DAWN = [(0, "#3d5a8c"), (.4, "#a98fb0"), (.72, "#f5a883"), (1, "#ffdf9a")]
def glow(x, y, r, c, op=.8): return f'<defs><radialGradient id="gl{int(x)}"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/><stop offset=".35" stop-color="{c}" stop-opacity="{op*.6}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>' + el(x, y, r, r, f"url(#gl{int(x)})", None)
def thin(s, k=.55):
    return re.sub(r'stroke="#5b3522" stroke-width="([\d.]+)"', lambda m: f'stroke="#5b3522" stroke-width="{float(m[1])*k if float(m[1]) < 12 else float(m[1])-4}"', s)
def sky(h=1080): return rc(0, 0, W, h, "url(#g0)", 0, None)
def F(d, c, op=1): return pt(d, c, None, 0, f'opacity="{op}"')
def cloud(x, y, k, c="#fdf3dc", s2="#efd0bd"):
    B = [(-120, 10, 70, 32), (-50, -18, 80, 46), (40, -26, 90, 52), (120, 8, 74, 34)]
    return g("".join(el(a, b + 16, c1, d, s2, None) for a, b, c1, d in B) + "".join(el(a, b, c1, d, c, None) for a, b, c1, d in B), x, y, k)
def bush(seed, x0, x1, y, r, cols, n=60):
    R = random.Random(seed); return "".join(el(R.uniform(x0, x1), y + R.uniform(-r, r) * .5, r * R.uniform(.6, 1.1), r * R.uniform(.5, .9), R.choice(cols), None) for _ in range(n))
GR = ["#4f8f4c", "#6aa851", "#86bd59", "#3d7a4a", "#a6cb62"]
def meadow(y, c1="#8fbf52", c2="#5f9c46", seed=1, fl=True):
    s = F(f"M0,{y} Q480,{y-30} 960,{y} T1920,{y} V1080 H0 Z", c1) + F(f"M0,{(y+1080)/2+30} Q600,{(y+1080)/2-20} 1920,{(y+1080)/2+40} V1080 H0 Z", c2)
    R = random.Random(seed)
    if fl:
        for _ in range(60):
            yy = R.uniform(y + 20, 1070); r = 4 + (yy - y) / 60; s += el(R.uniform(0, W), yy, r, r, R.choice(["#fff4e0", "#f59ab0", "#f6c94f", "#b59be0"]), None)
    return s
def paddy(y0, cols=("#c9d66a", "#9cc455", "#d9da78", "#7fb04c")):
    s = ""; y = y0; i = 0
    while y < 1080:
        h = 14 + (y - y0) * .22; s += rc(0, y, W, h + 2, cols[i % len(cols)], 0, None); y += h; i += 1
    for k in range(-7, 8): s += F(f"M960,{y0} L{960+k*420-14},1080 L{960+k*420+14},1080 Z", "#6f9a48", .55)
    return s
def rail(y, k=1):
    s = rc(0, y + 4, W, 60 * k, "#b19a7d", 0, None)
    for i in range(0, W, int(58 * k)): s += rc(i, y + 6 * k, 34 * k, 18 * k, "#7b5a42", 2, None)
    return s + rc(0, y, W, 9 * k, "#8b8f94", 0, None)

def house(x, y, k=1, tet=True, small=False):
    s = rc(-330, -270, 660, 270, "#f3d489", 4) + rc(-350, -14, 700, 26, "#c9a27c", 4)
    s += pt("M-400,-262 L-300,-420 L300,-420 L400,-262 Z", "#c9573d")
    for r in range(4): s += pt(f"M{-385+r*25},{-285-r*37} H{385-r*25}", "none", "#8f3626", 4, 'opacity=".6"')
    for i in range(-11, 12): s += pt(f"M{i*26},-420 L{i*34},-262", "none", "#8f3626", 2.5, 'opacity=".4"')
    s += rc(-306, -434, 612, 18, "#a9452f", 6)
    s += rc(-70, -214, 140, 202, "#8a5a3c", 4) + pt("M0,-214 V-12", "none", O, 4) + el(-12, -110, 5, 5, "#f0b03f", None) + el(12, -110, 5, 5, "#f0b03f", None)
    for wx in (-245, 145):
        s += rc(wx, -196, 104, 104, "#7fb7b0", 4) + rc(wx + 8, -188, 88, 88, "#ffe9a8", 2, O, 3) + pt(f"M{wx+52},-196 V-92 M{wx},-144 H{wx+104}", "none", O, 5)
    for cx in (-318, -116, 100, 302): s += rc(cx, -264, 18, 254, "#fbe9c4", 3)
    if tet:
        for cx in (-104, 82): s += rc(cx, -206, 26, 130, "#cf3b31", 2, O, 3) + "".join(el(cx + 13, -188 + j * 28, 6, 8, "#f6c94f", None) for j in range(4))
        for cx in (-200, 200): s += lantern(cx, -196, .75)
    return g(s, x, y, k)
def gate_fence(x0, x1, y, k=1):
    s = ""; x = x0
    s += rc(x0, y - 78 * k, x1 - x0, 12 * k, "#e2cda4", 2, O, 4) + rc(x0, y - 36 * k, x1 - x0, 12 * k, "#e2cda4", 2, O, 4)
    while x < x1:
        s += pt(f"M{x},{y} V{y-96*k} L{x+15*k},{y-116*k} L{x+30*k},{y-96*k} V{y} Z", "#f6e7c6", O, 4); x += 50 * k
    return s

def room(wall="#f3d9a4", floor="#c08a5a", y=760):
    s = defs([(0, wall), (1, "#fbeac6")], [(0, floor), (1, "#8f5f3f")]) + rc(0, 0, W, y, "url(#g0)", 0, None) + rc(0, y, W, 400, "url(#g1)", 0, None) + rc(0, y - 16, W, 20, "#9a6a48", 0, None)
    for i in range(1, 6): s += rc(0, y + i * i * 11, W, 4, "#7d5136", 0, None)
    return s
def window(x, y, w, h, view=""):
    s = f'<clipPath id="w{x}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#w{x})">' + rc(x, y, w, h, "#a9d8dc", 0, None) + rc(x, y + h * .55, w, h * .25, "#f6dfa8", 0, None) + rc(x, y + h * .75, w, h * .3, "#8fbf59", 0, None) + view + "</g>"
    return s
def wframe(x, y, w, h): return rc(x, y, w, h, "none", 4, O, 6) + pt(f"M{x+w/2},{y} V{y+h} M{x},{y+h/2} H{x+w}", "none", O, 16) + pt(f"M{x+w/2},{y} V{y+h} M{x},{y+h/2} H{x+w}", "none", "#f6e7c6", 8) + rc(x - 8, y - 8, w + 16, h + 16, "none", 4, O, 16) + rc(x - 8, y - 8, w + 16, h + 16, "none", 4, "#f6e7c6", 8)
def desk(x, y, w, c="#d69c62"): return rc(x + 16, y + 20, 22, 150, "#a06c42", 3) + rc(x + w - 38, y + 20, 22, 150, "#a06c42", 3) + rc(x, y, w, 26, c, 5)
def monitor(x, y, k=1, back=False, i=0):
    s = rc(-14, -40, 28, 36, "#8d98a0", 2) + rc(-46, -10, 92, 12, "#8d98a0", 4) + rc(-96, -156, 192, 120, "#4f5b66" if not back else "#b9c0c2", 9)
    if back: s += el(0, -96, 12, 12, "#8d98a0", O, 3)
    else:
        s += rc(-85, -146, 170, 100, "#e9f6f2", 4, O, 3)
        for b, h in enumerate([30, 52, 40, 70, 58]): s += rc(-72 + b * 18, -54 - h * .9, 12, h * .9, ["#ef8468", "#3a9490", "#f2bd4a", "#5a8fc7", "#6faa5a"][(b + i) % 5], 2, None)
        s += pt("M28,-74 L42,-96 L56,-86 L74,-120", "none", "#d8473b", 5)
    return g(s, x, y, k)
def plant(x, y, k=1):
    s = "".join(pt(f"M0,-70 Q{a*.4},{b*.8} {a},{b} Q{a*.7+12},{b*.6} 0,-70 Z", c) for a, b, c in [(-70, -150, "#5f9c46"), (-34, -200, "#7fb550"), (20, -210, "#5f9c46"), (64, -160, "#7fb550")])
    return g(s + pt("M-40,-76 H40 L30,0 H-30 Z", "#cf6b48") + rc(-46, -88, 92, 20, "#df8159", 4), x, y, k)
def polaroid(inner, x, y, w, h, rot):
    s = rc(-w / 2 + 10, -h / 2 + 14, w, h + 60, "#3a2f1e", 6, None, 0, 'opacity=".25"') + rc(-w / 2, -h / 2, w, h + 56, "#fffaf0", 6, "#b79b7c", 3)
    s += f'<clipPath id="p{int(x)}"><rect x="{-w/2+18}" y="{-h/2+18}" width="{w-36}" height="{h-36}"/></clipPath><g clip-path="url(#p{int(x)})">{inner}</g>' + rc(-w / 2 + 18, -h / 2 + 18, w - 36, h - 36, "none", 0, "#b79b7c", 3)
    return g(s, x, y, 1, rot)
def S(t, f=1, a=1): return a * math.sin(t * f * 2 * math.pi)
def bl(t, o=0): return ((t + o) % 2.3) < .16
def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)

# 1 Bình minh làng quê
def b1(): return defs(DAWN) + sky(760) + glow(1180, 560, 460, "#ffe7ad") + el(1180, 560, 120, 120, "#fff3c4", None) + F("M0,520 Q300,360 620,500 T1250,470 T1920,500 V800 H0Z", "#7f86ab") + F("M0,600 Q400,500 800,590 T1920,570 V800 H0Z", "#5f7f86") + bush(1, 0, W, 660, 46, ["#476f5d", "#557f5a", "#3b6152"], 70) + paddy(690, ("#a8ab6a", "#7d9a55", "#cfb877", "#668a4e")) + cloud(380, 170, 1.2, "#f7c3b0", "#b996b4") + cloud(1560, 130, .9, "#f7c3b0", "#b996b4") + "".join(el(x, 655, 360, 20, "#ffe9c9", None, 0, 'opacity=".45"') for x in (300, 1000, 1700))
def f1(t, u):
    birds = "".join(pt(f"M{-20},{-6*S(t+i*.2,2)} Q-8,-8 0,0 Q8,-8 20,{-6*S(t+i*.2,2)}", "none", "#4b3b46", 4, f'transform="translate({700+i*70+t*60},{260+i*(-1)**i*24})"') for i in range(4))
    smoke = "".join(puff(520 + i * 20 + 8 * S(t, .4), 560 - i * 42, 14 + i * 7, .4 - i * .08) for i in range(4))
    birds += P(FARM[0], 1290 + t * 22, 905, .62, walk=t * 6, look=.6) + buffalo(1480 + t * 22, 912, .62, t) + P(FARM[1], 1720, 960, .6, arms=((-60, -112), (70, -90 + S(t, .8, 8)))) + "".join(stork(1500 + i * 130 + t * 40, 330 + (i % 2) * 50, .55, t + i * .2) for i in range(3))
    return birds + smoke + house(480, 850, .72) + peachtree(840, 868, .78, 5, S(t, .3, .8)) + peachtree(170, 900, .9, 12, S(t + 1, .3, .8)) + gate_fence(-10, 1000, 940, .8)
# 2 Cành đào hé nở
def b2(): return defs([(0, "#86b8cb"), (.6, "#f8d9a8"), (1, "#fbc58f")]) + sky(1080) + glow(1360, 640, 520, "#fff6cf", 1) + F("M0,820 Q500,720 1000,810 T1920,790 V1080 H0Z", "#a6c07f") + bush(3, 0, W, 960, 90, ["#7fae6a", "#9cc07a", "#6b9a62"], 50) + cloud(420, 260, 1.6)
def f2(t, u):
    s = g(branch(21, [(-60, 260), (300, 330), (640, 300), (1000, 420), (1300, 400)], 30, 40, (34, 58), .7, 92), 0, 0, 1, S(t, .25, .6)) + g(branch(33, [(1980, 80), (1700, 190), (1450, 170)], 22, 18, (30, 48), .75, 84), 0, 0, 1, S(t + .5, .25, -.5))
    k = .35 + .65 * ease(u * 1.3); s += g(pt("M0,0 Q-20,90 30,170", "none", O, 14) + pt("M0,0 Q-20,90 30,170", "none", "#8a5a40", 7), 985, 410) + bud(1015, 590, 90 * (1 - k * .8)) + g(flower(0, 0, 105, "#f7a0b6", rot=20 * k), 1015, 590, k)
    return s + petals(t, 2, 10, 1.2)
# 3 Con đường trải dài + tàu
def b3(): return defs(SKY) + sky(620) + cloud(420, 150, 1.3) + cloud(1240, 110, 1.6) + cloud(1780, 260, .9) + F("M0,470 L240,300 L430,430 L700,230 L980,440 L1230,290 L1500,450 L1720,320 L1920,430 V700 H0Z", "#7fb0b0") + F("M0,540 Q300,440 640,530 T1300,520 T1920,510 V740 H0Z", "#6fa77a") + bush(4, 0, W, 610, 40, GR, 80) + meadow(630, "#b6cf62", "#6aa851", 4) + F("M935,628 Q1120,690 930,770 Q640,880 560,1080 H1500 Q1240,900 1130,780 Q1220,690 965,628 Z", "#ecd2a0") + F("M949,640 Q1090,690 990,780 Q900,900 990,1080 H1040 Q960,900 1030,785 Q1130,690 956,640Z", "#fff4dc", .8)
def f3(t, u): return bikeman(900 + t * 34, 930, .85, t, FARM[1], "flower") + bikeman(1120 + t * 30, 800, .5, t, FARM[0]) + turbine(1500, 640, .8, t * 60) + turbine(1700, 640, .55, t * 70 + 40) + g(train(0, 0, .42, t * 12, 4), 1250 + t * 150, 632) + peachtree(210, 1010, 1.25, 41, S(t, .3)) + peachtree(1740, 1000, 1.15, 52, S(t + 1, .3)) + petals(t, 3, 14)
# 4 Núi non, ruộng bậc thang
def b4():
    s = defs(SKY) + sky(700) + cloud(300, 190, 1.4) + cloud(1500, 150, 1.2) + F("M0,480 L300,190 L520,400 L860,130 L1180,420 L1500,210 L1920,470 V800 H0Z", "#6d9fb0") + F("M0,600 L260,410 L560,570 L900,390 L1260,580 L1640,400 L1920,560 V820 H0Z", "#5b957c")
    for i, c in enumerate(["#cfd873", "#a9c95c", "#e3d481", "#86b551", "#cfd873", "#9cc455", "#dccb70", "#7aa94b"]):
        y = 620 + i * 52; s += F(f"M0,{y+40} Q330,{y-50} 700,{y+16} T1360,{y} T1920,{y-20} V1080 H0Z", c) + pt(f"M0,{y+40} Q330,{y-50} 700,{y+16} T1360,{y} T1920,{y-20}", "none", "#6d8f45", 6)
    return s + "".join(el(x, y, 300, 22, "#fff4dc", None, 0, 'opacity=".5"') for x, y in [(420, 560), (1300, 540)])
def f4(t, u):
    s = pt("M900,1080 Q1020,930 1240,930 Q1500,930 1920,1010 V1080 Z", "#6aa851")
    return s + P(SON, 1330, 985, 1.25, mode="back", pack="#e08a3c", arms=((-58, -110), (92, -330 + S(t, 1, 8)))) + P(TEAM[3], 1570, 1000, 1.15, mode="back", pack="#5a8fc7", badge=False, arms=((-90, -300 + S(t + .3, 1, 8)), (60, -112))) + petals(t, 7, 8)
# 5 Biển cả
def b5():
    s = defs(SKY, [(0, "#8fd0cc"), (1, "#2f8fa3")]) + sky(600) + cloud(360, 140, 1.4) + cloud(1360, 180, 1.5) + rc(0, 560, W, 520, "url(#g1)", 0, None)
    for x, w, h, c in [(180, 190, 300, "#7fae94"), (560, 130, 200, "#94bca4"), (1010, 230, 330, "#6fa285"), (1420, 150, 220, "#94bca4"), (1740, 240, 360, "#7fae94")]:
        s += F(f"M{x-w},590 Q{x-w*.9},{590-h*.7} {x-w*.35},{590-h*.92} Q{x},{590-h*1.1} {x+w*.4},{590-h*.8} Q{x+w*.95},{590-h*.6} {x+w},590Z", c) + F(f"M{x+w*.1},590 Q{x+w*.2},{590-h*.6} {x+w*.4},{590-h*.8} Q{x+w*.95},{590-h*.6} {x+w},590Z", "#557f74", .7) + el(x, 600, w, 10, "#e9f6e8", None, 0, 'opacity=".6"')
    R = random.Random(5)
    for _ in range(70): y = R.uniform(620, 1060); s += el(R.uniform(0, W), y, 30 + (y - 600) * .15, 4, R.choice(["#d9f3e6", "#5fb3bb", "#fff1c4"]), None, 0, 'opacity=".7"')
    return s
def f5(t, u):
    def boat(x, y, k, ph, c, crew=''): return g(crew + pt("M-10,-40 Q-30,-190 0,-320 Q150,-230 170,-60 Z", c) + "".join(pt(f"M{-16+i*2},{-90-i*55} Q80,{-110-i*50} {160-i*22},{-90-i*52}", "none", O, 4) for i in range(4)) + pt("M-4,-330 V-20", "none", O, 10) + pt("M-170,-40 Q0,-10 230,-50 L180,30 H-120 Z", "#9a6240") + pt("M-160,-20 Q0,8 214,-28", "none", "#f0c06a", 6), x, y + S(t + ph, .4, 7), k, S(t + ph, .4, 1.6))
    s = boat(1330 + t * 25, 740, .8, .3, "#e39a4a") + boat(560 + t * 45, 850, 1.35, 0, "#d8583d", P(TRIP, -92, 38, .54, mood="happy", legs=False, arms=((-110, -296 + S(t, 1.5, 12)), (60, -112))) + P(CAPG, 176, 34, .52, mood="happy", legs=False, arms=((-60, -112), (110, -296 - S(t, 1.5, 12)))))
    s += "".join(pt(f"M-26,{-9*S(t+i*.23,2)} Q-10,-12 0,0 Q10,-12 26,{-9*S(t+i*.23,2)}", "none", "#fffaf0", 7, f'transform="translate({1050+i*110+t*70},{330+(-1)**i*36})"') for i in range(4))
    return s
# 6 Văn phòng
def office(y): return room("#f1ecf2", "#a9a3b4", y) + rc(0, 0, W, 92, "#3a3e55", 0, None) + "".join(rc(x, 34, 210, 26, "#fffdf0", 0, None) for x in (140, 620, 1100, 1580)) + rc(0, y - 74, W, 58, "#7a52ae", 0, None)
def b6(): return office(740) + window(140, 140, 420, 330, bush(6, 140, 560, 430, 40, GR, 20)) + window(1360, 140, 420, 330, bush(7, 1360, 1780, 430, 40, GR, 20))
def f6(t, u):
    s = wframe(140, 140, 420, 330) + wframe(1360, 140, 420, 330) + rc(700, 120, 520, 150, "#6a3fa0", 12) + f'<text x="960" y="192" font-family="Montserrat" font-weight="800" font-size="40" fill="#fff4dc" text-anchor="middle">PHÒNG</text><text x="960" y="244" font-family="Montserrat" font-weight="800" font-size="40" fill="#f6d36b" text-anchor="middle">{TEN["phong"].removeprefix("PHÒNG ")}</text>'
    for i, x in enumerate((330, 760, 1190, 1620)):
        p = TEAM[i]; b = S(t * 3 + i * .3, 1, 4)
        s += P(p, x, 890, 1.15, shadow=False, look=[.5, -.4, .4, -.5][i], mood=["smile", "happy", "smile", "talk"][i], arms=((-46, -122 + b), (46, -122 - b)), blink=bl(t, i * .5))
    s += rc(150, 790, 1620, 150, "#c58a56", 4) + desk(110, 770, 1700, "#dca56a")
    for i, x in enumerate((330, 760, 1190, 1620)): s += monitor(x + 115, 772, .78, True) + rc(x - 96, 742, 30, 32, ["#f2bd4a", "#ef8468", "#5a8fc7", "#6faa5a"][i], 5, O, 4)
    return s + plant(70, 1000, 1.3) + plant(1850, 1000, 1.3)
# 7 Cận hai đồng nghiệp trao đổi
def b7(): return office(900) + window(1240, 130, 520, 420, bush(8, 1240, 1760, 470, 50, GR, 22)) + rc(120, 270, 420, 18, "#9a6a48", 0, None) + "".join(rc(140 + i * 46, 180 + (i * 37) % 30, 38, 92 - (i * 37) % 30, c, 3, None) for i, c in enumerate(["#d8473b", "#3a9490", "#f2bd4a", "#5a8fc7", "#b48ad0", "#6faa5a", "#ef8468", "#46587c"]))
def f7(t, u):
    s = wframe(1240, 130, 520, 420)
    s += P(TEAM[4], 560, 1290, 2.3, legs=False, look=.8, mood="talk", arms=((-60, -110), (112, -196 + S(t, 1.2, 6))), blink=bl(t))
    s += P(SONW, 1030, 1300, 2.3, legs=False, look=.6, mood="smile", arms=((-50, -104), (62, -104 + S(t, 3, 3))), blink=bl(t, 1.1))
    return s + desk(120, 985, 1720, "#dca56a") + monitor(1500, 990, 2.3) + g(rc(-28, -64, 56, 64, "#fbeed3", 8) + pt("M28,-52 q30,14 0,36", "none") + puff(0, -92 + S(t, .5, 4), 16, .5), 250, 988)
# 8 Họp nhóm
def b8(): return office(800)
def f8(t, u):
    s = rc(560, 100, 800, 410, "#fffaf0", 10, O, 8) + rc(590, 505, 740, 18, "#8d98a0", 4)
    s += rc(620, 150, 150, 80, "#bfe0ea", 10) + rc(880, 150, 150, 80, "#f9d98a", 10) + rc(1140, 150, 150, 80, "#c5e0a8", 10) + pt("M775,190 H870 M860,180 L874,190 L860,200 M1035,190 H1130 M1120,180 L1134,190 L1120,200", "none", O, 6)
    n = ease(u * 1.6)
    for i, h in enumerate([60, 95, 80, 130, 165]): s += rc(660 + i * 70, 460 - h * n, 46, h * n, ["#ef8468", "#f2bd4a", "#6faa5a", "#5a8fc7", "#3a9490"][i], 3, O, 4)
    s += pt("M1080,430 L1140,370 L1190,390 L1290,290", "none", "#d8473b", 8) + pt("M1262,290 L1292,288 L1290,318", "none", "#d8473b", 8)
    s += P(TEAM[1], 480, 960, 1.45, look=.6, mood="talk", arms=((-58, -114), (108, -286 + S(t, 1, 6))), blink=bl(t))
    s += P(SONW, 1470, 960, 1.45, look=-.7, mood="happy", arms=((-34, -152), (34, -150 + S(t, 1.5, 5))))
    s += P(TEAM[0], 1700, 985, 1.45, look=-.7, blink=bl(t, .7)) + P(TEAM[2], 210, 985, 1.45, look=.7, mood="happy")
    s += P(TEAM[5], 760, 1180, 1.5, mode="back", shadow=False) + P(TEAM[3], 1120, 1180, 1.5, mode="back", shadow=False, arms=((-60, -112), (90, -330 + S(t + .4, 1, 6))))
    return s
# 9 Áo dài và hoa
def vase(x, y, k, seed, cols):
    R = random.Random(seed); s = "".join(pt(f"M0,-70 L{a},{b}", "none", "#5f9c46", 5) for a, b in [(-60, -170), (-20, -200), (30, -190), (66, -160)])
    for _ in range(22): s += flower(R.uniform(-86, 86), -165 + R.uniform(-52, 52), R.uniform(17, 26), R.choice(cols), rot=R.uniform(0, 70))
    return g(rc(-44, -96, 88, 96, "#a9d8c4", 14, O, 5, 'fill-opacity=".85"') + s, x, y, k)
def b9(): return defs([(0, "#fbf6ee"), (1, "#eadcf0")], [(0, "#d6a878"), (1, "#a9764e")]) + rc(0, 0, W, 800, "url(#g0)", 0, None) + F("M0,0 H1920 V120 Q960,260 0,120 Z", "#ffffff") + rc(0, 200, 330, 420, "#4a2c78", 0, None) + rc(1640, 200, 290, 420, "#7a52ae", 0, None) + rc(0, 800, W, 300, "url(#g1)", 0, None) + el(960, 960, 760, 90, "#f4eef6", None)
def f9(t, u):
    s = ""
    for i, x in enumerate((330, 640, 960, 1280, 1590)):
        w = S(t + i * .2, 1.2, 6); hl = [((-62, -232 + w), (62, -232 - w)), ((-62, -112), (70, -236 + w))][i % 2]
        s += P(AD[i], x, 860 + (i % 2) * 14, 1.55, mood=["happy", "tender", "happy", "smile", "happy"][i], arms=hl, blink=bl(t, i * .4), tilt=S(t + i * .3, .6, 3))
    s += P(AD[5], 480, 1040, 1.42, mood="happy", arms=((-60, -112), (72, -232 + S(t, 1.2, 6))), shadow=False) + P(AD[6], 1440, 1040, 1.42, mood="happy", arms=((-72, -232 + S(t, 1.2, 6)), (60, -112)), shadow=False)
    return s + vase(760, 1050, 1.1, 3, ["#c3b2ea", "#fffaf0", "#a98be0"]) + vase(960, 1064, 1.25, 4, ["#f7b9c6", "#fbd9e0", "#f48fa9"]) + vase(1165, 1050, 1.1, 5, ["#fffaf0", "#f6e08a", "#f7b9c6"]) + petals(t, 9, 8)
# 10 Ngôi nhà ngày Tết
def b10(): return defs(SKY) + sky(700) + cloud(330, 150, 1.4) + cloud(1530, 120, 1.3) + bush(10, 0, W, 560, 80, GR, 90) + meadow(700, "#a6cb62", "#6aa851", 6) + F("M830,760 H1090 Q1160,900 1320,1080 H600 Q760,900 830,760Z", "#ecd2a0")
def f10(t, u): return house(960, 800, 1.28) + peachtree(330, 860, 1.35, 71, S(t, .3)) + peachtree(1600, 870, 1.4, 83, S(t + 1, .3)) + gate_fence(-10, 690, 960) + gate_fence(1240, 1930, 960) + "".join(plant(x, 880, .7) for x in (700, 1220)) + petals(t, 10, 18)
# 11 Mẹ gấp áo
def openbag(x, y, k, c="#d9764a"):
    return g(rc(-210, -210, 420, 200, "#f2d7b0", 18) + rc(-228, -226, 456, 226, "none", 22, O, 22) + rc(-228, -226, 456, 226, "none", 22, c, 12), x, y, k), g(pt("M-240,0 H240 L226,124 Q222,136 206,136 H-206 Q-222,136 -226,124 Z", c) + rc(-34, 44, 68, 30, "#f6d36b", 6) + rc(-250, -14, 500, 26, "#c4623a", 10), x, y, k)
def shirt(x, y, k, c, rot=0): return g(pt("M-70,-40 Q0,-56 70,-40 L78,44 Q0,56 -78,44Z", c) + pt("M-26,-46 L0,-18 L26,-48", "#fffaf0", O, 4) + pt("M0,-18 V48", "none", O, 3), x, y, k, rot)
def b11(): return room("#f6cf90", "#a9713f", 800) + window(170, 110, 460, 400, bush(11, 170, 630, 470, 50, GR, 22) + el(260, 200, 50, 50, "#fff0bd", None)) + rc(1330, 130, 420, 560, "#9a6240", 0, None) + rc(1350, 150, 380, 520, "#b97b4f", 0, None)
def f11(t, u):
    d = ease(u); back, front = openbag(1240, 850, 1.35)
    s = wframe(170, 110, 460, 400) + g(branch(91, [(150, 120), (300, 170), (440, 150)], 12, 16, (16, 26), .9, 40)) + rc(1330, 130, 420, 560, "none", 8) + pt("M1540,130 V690", "none") + el(1520, 420, 8, 8, "#f0b03f") + el(1560, 420, 8, 8, "#f0b03f")
    s += back + P(MOM, 700, 1240, 2.35, legs=False, look=.7, mood="tender", tilt=6, arms=((-10 + 50 * d, -140 - 8 * d), (100 + 30 * d, -146 - 14 * math.sin(d * 3)))) + shirt(840 + 95 * d, 885 - 40 * math.sin(d * 3), 1.35, "#6f4fa3", -4)
    return s + shirt(1240, 836, 1.3, "#f2bd4a") + front + rc(-10, 1010, 1940, 90, "#c98d5a", 0)
# 12 Bố chuẩn bị hành lý
def banhchung(x, y, k): return g(rc(-62, -62, 124, 124, "#5f9c46", 8) + pt("M-20,-62 V62 M20,-62 V62 M-62,-20 H62 M-62,20 H62", "none", "#f6e0a8", 6), x, y, k)
def b12(): return room("#f3d2a0", "#a9713f", 800) + rc(120, 120, 460, 300, "#8a5a3c", 0, None) + rc(140, 140, 420, 260, "#c9e0d0", 0, None) + F("M140,400 L280,240 L380,340 L460,260 L560,400Z", "#6fa77a") + rc(1390, 90, 60, 420, "#cf3b31", 0, None) + rc(1660, 90, 60, 420, "#cf3b31", 0, None)
def f12(t, u):
    d = ease(u * 1.1); s = rc(120, 120, 460, 300, "none", 4)
    for x in (1390, 1660): s += rc(x, 90, 60, 420, "none", 2) + "".join(flower(x + 30, 140 + j * 80, 20, "#f6c94f", "#fff4dc", "#b98a2a") for j in range(5))
    back, front = openbag(720, 860, 1.25, "#46707c")
    s += back + P(DAD, 1220, 1240, 2.35, legs=False, look=-.7, tilt=-5, mood="smile", arms=((-126 - 30 * d, -168 + 14 * d), (-30 - 40 * d, -128)), blink=bl(t)) + banhchung(890 - 100 * d, 800 + 38 * d - 40 * math.sin(d * 3), 1.0)
    return s + front + rc(-10, 1025, 1940, 80, "#c98d5a", 0) + g(rc(-90, -110, 180, 110, "#d8473b", 6) + pt("M0,-110 V0 M-90,-60 H90", "none", "#f6c94f", 14) + pt("M0,-110 Q-60,-170 -50,-112 M0,-110 Q60,-170 50,-112", "none", "#f6c94f", 10), 1640, 1026, 1.2) + banhchung(340, 958, 1.0)
# 13 Cả nhà quanh vali
def b13(): return room("#f6cf90", "#a9713f", 780) + window(710, 100, 500, 380, bush(13, 710, 1210, 440, 50, GR, 22))
def f13(t, u):
    s = wframe(710, 100, 500, 380) + "".join(lantern(x, 160, 1.3, S(t + x, .4, 3)) for x in (420, 1500)) + g(rc(-46, -90, 92, 90, "#5a8fc7", 20) + branch(95, [(0, -80), (-20, -190), (-90, -280)], 9, 16, (15, 24), .9, 36) + branch(96, [(6, -80), (40, -190), (100, -260)], 9, 14, (15, 24), .9, 36), 1700, 800, 1.3)
    s += P(SON, 960, 975, 1.7, mood="happy", look=S(t, .35, .4), arms=((-52, -112), (62, -112)))
    s += P(MOM, 672, 965, 1.65, look=.6, mood="tender", arms=((-56, -118), (126, -200)), tilt=4) + P(DAD, 1262, 965, 1.72, look=-.6, mood="happy", arms=((-126, -200 + S(t, 1, 2)), (60, -112)))
    return s + suitcase(1110, 1010, 1.4)
# 14 Cận tay mẹ
def b14(): return defs([(0, "#f9d79a"), (1, "#f0ad72")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(420, 320, 760, "#fff6d6", 1) + bush(14, 1200, 1920, 180, 90, ["#f7a8bb", "#f9c2cc", "#e9909f"], 30)
def f14(t, u):
    d = ease(u * 1.5); hx, hy = 1262 + 70 * (1 - d), 868 - 70 * (1 - d) + S(t, .6, 2)
    s = pt("M560,1090 Q580,900 760,850 L930,800 L1110,850 Q1300,900 1330,1090 Z", "#6f4fa3", O, 14)
    s += thin(person(930, 1870, 5.0, **{**SON, "legs": False, "look": .35, "mood": "tender" if u > .35 else "smile", "tilt": 5, "arms": (None, None), "hs": 1.02}))
    a = pt(f"M1980,1010 Q1680,690 {hx+110},{hy-20}", "none", O, 172) + pt(f"M1980,1010 Q1680,690 {hx+110},{hy-20}", "none", "#c4586e", 160)
    a += "".join(flower(x, y, 20, "#fbd9e6", "#f6d36b", None) for x, y in [(1560, 840), (1660, 860), (1760, 960), (1850, 940)])
    c = "#f0c39b"
    a += limb([(hx + 125, hy - 14), (hx + 50, hy - 6)], 82, c) + pt(f"M{hx+168},{hy-78} Q{hx+128},{hy-20} {hx+160},{hy+62}", "none", O, 24) + pt(f"M{hx+168},{hy-78} Q{hx+128},{hy-20} {hx+160},{hy+62}", "none", "#f0c24a", 14)
    fs = "".join(limb([(hx + 30, hy - 36 + i * 25), (hx - 46 + i * 5, hy - 34 + i * 29), (hx - 92 + i * 12, hy - 12 + i * 32)], 26, c) for i in range(4))
    a += fs + limb([(hx + 62, hy - 34), (hx + 14, hy - 66), (hx - 34, hy - 72)], 28, c) + el(hx + 46, hy - 2, 52, 50, c, None) + "".join(pt(f"M{hx+16},{hy-20+i*25} l24,-2", "none", "#c98d64", 4) for i in range(3))
    return s + a + petals(t, 14, 7, 1.3)
# 15 Chào bố mẹ
def b15(): return b10()
def f15(t, u): return house(560, 850, 1.75) + peachtree(1690, 860, 1.3, 101, S(t, .3)) + P(MOM, 380, 985, 1.55, look=.7, mood="tender", arms=((-100, -290 + S(t, 1.6, 12)), (60, -112))) + P(DAD, 650, 985, 1.62, look=.7, mood="smile", arms=((-60, -112), (60, -112)), blink=bl(t)) + P(SON, 1190, 1000, 1.6, look=-.7, mood="happy", pack="#e08a3c", arms=((-104, -300 + S(t, 1.8, 16)), (66, -114))) + suitcase(1330, 1015, 1.35) + petals(t, 15, 16)
# 16 Kéo vali bước đi
def b16(): return defs(SKY) + sky(640) + cloud(360, 170, 1.3) + cloud(1300, 130, 1.5) + F("M0,560 Q400,430 800,540 T1920,500 V760 H0Z", "#7fb0a0") + bush(16, 0, W, 640, 50, GR, 90) + paddy(680) + F("M0,850 Q900,810 1920,850 V1010 Q900,980 0,1010Z", "#ecd2a0") + F("M0,1010 Q900,980 1920,1010 V1080 H0Z", "#6aa851")
def f16(t, u):
    x = 640 + t * 330
    return g(train(0, 0, .3, t * 12, 4), 1500 + t * 140, 690) + house(210, 850, .95) + peachtree(520, 858, .9, 111, S(t, .3)) + P(SON, x, 965, 1.45, look=.9, walk=t * 9, pack="#e08a3c", arms=((-88, -128), (30 + S(t, 1.43, 24), -124)), mood="smile") + suitcase(x - 165, 968, 1.2) + petals(t, 16, 16)
# 17 Con ngoái lại
def b17(): return defs(SKY) + sky(1080) + cloud(1450, 180, 1.8) + bush(17, 0, W, 760, 120, GR, 70) + meadow(840, "#a6cb62", "#6aa851", 8)
def f17(t, u): return peachtree(330, 1060, 2.0, 121, S(t, .3)) + P(SON, 1080, 1420, 2.7, legs=False, look=-.9, mood="happy", pack="#e08a3c", arms=((-112, -322 + S(t, 1.8, 14)), (62, -110)), tilt=-4) + petals(t, 17, 18, 1.4)
# 18 Bố mẹ nhìn theo
def b18(): return defs(SKY) + sky(560) + cloud(500, 140, 1.4) + cloud(1450, 170, 1.2) + F("M0,480 Q400,350 800,460 T1920,430 V700 H0Z", "#7fb0a0") + bush(18, 0, W, 570, 44, GR, 90) + meadow(600, "#b6cf62", "#6aa851", 9) + F("M940,600 Q1080,680 940,780 Q700,900 640,1080 H1420 Q1180,900 1110,780 Q1180,680 985,600Z", "#ecd2a0")
def f18(t, u): return P(SON, 1010, 770 - t * 16, .58 - t * .03, mode="back", pack="#e08a3c", walk=t * 9, arms=((-64, -120), (60, -112))) + suitcase(1056, 772 - t * 16, .5) + P(MOM, 400, 1230, 1.95, mode="back", shadow=False, arms=((-96, -300 + S(t, 1.6, 12)), (60, -112))) + P(DAD, 680, 1250, 2.05, mode="back", shadow=False, arms=((-124, -200), (60, -112))) + gate_fence(1420, 1930, 1070, 1.4) + g(branch(131, [(1980, -10), (1700, 120), (1420, 110), (1240, 190)], 22, 30, (24, 40), .9, 70), 0, 0, 1, S(t, .3, .5)) + petals(t, 18, 14)
# 19 Bánh tàu
def b19(): return defs([(0, "#f6cf90"), (1, "#f3a878")]) + sky(760) + bush(19, 0, W, 660, 70, GR, 60) + rc(0, 740, W, 340, "#a98f74", 0, None) + "".join(rc(i * 190 - 40, 905, 120, 60, "#7b5a42", 0, None) for i in range(11))
def f19(t, u):
    a = 5.5 * t * t + .8 * t; x = -40 + 60 * t * t
    s = rc(x - 400, -60, 2600, 500, "#d9473a", 0) + rc(x - 400, 170, 2600, 90, "#f6c94f", 0) + rc(x - 400, 430, 2600, 80, "#5a5550", 8) + "".join(el(x + i * 110, 392, 8, 8, "#f3c9a2", O, 3) for i in range(20))
    s += rc(-10, 896, 1940, 26, "#a9b0b4", 0)
    for i in range(3): s += wheel(x + 330 + i * 600, 700, 192, a)
    y = 700 + 95 * math.sin(a); xx = 95 * math.cos(a)
    s += pt(f"M{x+330+xx},{y} H{x+1530+xx}", "none", O, 46) + pt(f"M{x+330+xx},{y} H{x+1530+xx}", "none", "#d9d2c4", 34) + "".join(el(x + 330 + i * 600 + xx, y, 20, 20, "#f6c94f") for i in range(3))
    return s + "".join(puff(180 + i * 420 - t * 130, 960 - (t * 70 + i * 23) % 90, 90 + 20 * i, .75) for i in range(5)) + petals(t, 19, 12, 1.4)
# 20 Tựa đề
def b20(): return defs(SKY) + sky(660) + cloud(260, 260, 1.3) + cloud(1650, 220, 1.4) + F("M0,560 L260,420 L520,540 L860,380 L1200,540 L1560,410 L1920,540 V760 H0Z", "#7fb0b0") + bush(20, 0, W, 650, 46, GR, 90) + paddy(690) + rail(868, 1)
def f20(t, u): return g(train(0, 0, 1.0, t * 16, 4), 1330 + t * 260, 868) + g(peachtree(0, 0, 1.45, 141, S(t, .3)), 1810, 1085) + g(branch(151, [(-60, 40), (180, 110), (420, 90), (560, 160)], 20, 26, (22, 36), .9, 60), 0, 0, 1, S(t, .3, .5)) + petals(t, 20, 22, 1.2)


# ===== Phút đầu, phần bài hát: các chuyến đi của phòng =====
def turbine(x, y, k, a):
    s = pt("M-13,0 L-7,-520 H7 L13,0 Z", "#fbfaf4")
    bl_ = "".join(f'<g transform="translate(0,-524) rotate({a + i*120:.1f})">' + pt("M-9,0 Q-20,-70 -4,-270 L4,-270 Q14,-70 9,0 Z", "#fbfaf4") + pt("M-5.5,-236 L-4,-270 L4,-270 L6,-236 Z", "#d8473b", O, 3) + "</g>" for i in range(3))
    return g(s + rc(-16, -540, 40, 30, "#e6e4dc", 8) + bl_ + el(0, -524, 15, 15, "#e6e4dc"), x, y, k)
def goat(x, y, k=1, rot=0, flip=False):
    """Bé dê tự vẽ cho năm Đinh Mùi: dê trắng, sừng vàng, khăn đỏ."""
    s = "".join(rc(i, -40, 20, 40, "#6b4a3a", 6) for i in (-46, -18, 14, 40)) + el(0, -72, 66, 46, "#fffaf0") + "".join(pt(f"M{a},{b} q9,-9 18,0", "none", "#d8c8b0", 4) for a, b in [(-46, -80), (-22, -92), (-30, -62), (0, -74)])
    s += el(-66, -92, 13, 11, "#fffaf0") + pt("M40,-150 Q24,-206 -14,-186 Q-24,-160 -4,-152 M66,-152 Q74,-206 106,-190 Q116,-166 98,-156", "none", O, 21) + pt("M40,-150 Q24,-206 -14,-186 Q-24,-160 -4,-152 M66,-152 Q74,-206 106,-190 Q116,-166 98,-156", "none", "#f0b840", 12)
    s += pt("M14,-122 q-30,-6 -38,12 q22,12 40,2 Z", "#fbe3da") + el(54, -120, 42, 40, "#fffaf0") + el(46, -124, 6, 8, "#3a241b", None) + el(74, -124, 6, 8, "#3a241b", None) + el(48, -127, 2, 2.5, "#fff", None) + el(76, -127, 2, 2.5, "#fff", None) + el(62, -106, 15, 10, "#f7d2c4", O, 3) + el(36, -110, 7, 5, "#ee8f7c", None) + el(86, -110, 7, 5, "#ee8f7c", None)
    return g(s + pt("M20,-88 Q50,-70 84,-88 L82,-74 Q50,-56 22,-74 Z", "#d8473b"), x, y, k, rot, flip)
def gift(x, y, k=1):
    return g(rc(-85, -170, 170, 170, "#6a3fa0", 6) + pt("M-34,-170 Q-34,-226 0,-226 Q34,-226 34,-170", "none", O, 14) + pt("M-34,-170 Q-34,-226 0,-226 Q34,-226 34,-170", "none", "#f0c24a", 7) + rc(-85, -34, 170, 16, "#f0c24a", 0, None) + goat(-8, -48, .55) + flower(-58, -140, 17) + flower(58, -146, 14), x, y, k)
def envelope(x, y, k=1, rot=0):
    return g(rc(-44, -120, 88, 150, "#d8473b", 8) + pt("M-44,-112 Q0,-60 44,-112", "#f0c24a") + f'<text x="0" y="-10" font-family="Montserrat" font-weight="900" font-size="30" fill="#ffe9a8" text-anchor="middle">2027</text>' + flower(0, 12, 12, "#f6c94f", "#fff4dc", "#b98a2a"), x, y, k, rot)

# 21 Trên tàu, nhìn ra cửa sổ
def b21(): return defs([(0, "#f7ead0"), (1, "#e8cfa4")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + rc(0, 0, W, 90, "#8a6fb5", 0, None) + rc(0, 860, W, 230, "#6a4a90", 0, None)
def f21(t, u):
    v = t * 420; x, y, w, h = 560, 140, 1240, 620
    s = f'<clipPath id="tw"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="46"/></clipPath><g clip-path="url(#tw)">' + defs(SKY) + rc(x, y, w, h, "url(#g0)", 0, None)
    s += g(cloud(1300 - t * 40, 250, .9) + cloud(860 - t * 40, 300, .7) + "".join(F(f"M{i*420-v*.15:.0f},620 L{i*420+230-v*.15:.0f},{340+(i%3)*50} L{i*420+470-v*.15:.0f},620 Z", ["#7fb0b0", "#6d9fb0"][i % 2]) for i in range(8)))
    s += rc(x, 580, w, 220, "#a6cb62", 0, None)+ "".join(el(i * 230 - v * .5, 640, 120, 46, ["#86bd59", "#6aa851"][i % 2], None) for i in range(12)) + "".join(turbine(900 + i * 700 - v * .35, 600, .5, t * 90 + i * 30) for i in range(3)) + "".join(peachtree(700 + i * 620 - v, 800, .95, 160 + i) for i in range(5)) + "</g>"
    s += rc(x, y, w, h, "none", 46, O, 34) + rc(x, y, w, h, "none", 46, "#d9d2e6", 22) + pt("M720,170 L640,330 M800,170 L700,370", "none", "#fff", 14, 'opacity=".45"')
    s += pt("M-20,1090 V380 Q-20,300 80,300 H200 Q300,300 300,400 V1090 Z", "#8a6fb5") + rc(20, 330, 250, 130, "#fffaf0", 24)
    s += P(SON, 470, 1330, 2.55, legs=False, look=.95, tilt=4, mood="smile", arms=((-40, -120), (118, -178)), blink=bl(t, .8))
    return s + rc(800, 890, 1140, 34, "#d69c62", 10) + rc(1240, 924, 40, 170, "#a06c42", 0) + gift(1480, 890, 1.05) + goat(1090, 890, 1.15, S(t, 1.6, 2)) + petals(t, 21, 5)
# 22 Cổng thành gạch đỏ (Quảng Bình Quan)
def b22():
    R = random.Random(22); s = defs(SKY) + sky(1080) + cloud(200, 170, 1.0) + cloud(1740, 150, 1.0) + F("M330,860 L390,60 H1530 L1590,860 Z", "#b5573f")
    for r in range(34):
        for c in range(26):
            y = 70 + r * 23; x = 340 + c * 48 + (r % 2) * 24
            if 392 - r * 1.7 < x < 1500 + r * 1.7: s += rc(x, y, 43, 18, R.choice(["#c4654a", "#b5573f", "#cf7455", "#a84c38"]), 0, None)
    s += rc(350, 40, 1220, 46, "#cbbf9f", 0, None) + rc(420, 150, 1080, 30, "#cbbf9f", 0, None) + rc(780, 60, 360, 90, "#dcd2b4", 0, None)
    s += F("M620,860 V560 A340,340 0 0 1 1300,560 V860 Z", "#8d8a86") + F("M670,860 V560 A290,290 0 0 1 1250,560 V860 Z", "#8f3f30") + F("M740,860 V590 A220,220 0 0 1 1180,590 V860 Z", "#74332a") + F("M800,860 V620 A160,160 0 0 1 1120,620 V860 Z", "#fff3cf")
    s += "".join(F(f"M{x},{60+i*9} q{R.uniform(-40,40)},120 {R.uniform(-20,20)},{R.uniform(260,520)} l9,0 q{R.uniform(-30,30)},-200 6,-{R.uniform(260,420)} Z", "#8b7a56") for i, x in enumerate((450, 520, 1380, 1450)))
    s += bush(22, 380, 760, 70, 40, GR, 26) + bush(23, 1180, 1560, 60, 40, GR, 22) + bush(24, -40, 330, 820, 120, GR, 40) + bush(25, 1590, 1960, 820, 120, GR, 40)
    s += F("M620,850 H1300 L1660,1080 H260 Z", "#b9bcc0") + F("M0,900 L620,850 L260,1080 H0 Z", "#6aa851") + F("M1920,900 L1300,850 L1660,1080 H1920 Z", "#6aa851")
    return s + "".join(F(f"M{960+k*85},850 l3,0 L{960+k*180+4},1080 h-6 Z", "#8f949b") for k in range(-3, 4)) + "".join(rc(260, y, 1400, 4, "#9da2a8", 0, None) for y in (885, 930, 990))
def f22(t, u):
    j = lambda i: abs(S(t + i * .15, .8, 1)) * 10
    s = ""
    for i, (w, m, a, kw) in enumerate([(BIG, "happy", ((-60, -112), (110, -300 + j(0))), {}), (NAVY, "smile", ((-60, -112), (56, -132)), {}), (TRIP, "happy", ((-110, -300 + j(2)), (60, -112)), dict(pack="#e08a3c")), (CAPG, "happy", ((-60, -112), (84, -238)), {}), (JER, "happy", ((-60, -112), (112, -300 + j(1))), {}), (BALD, "happy", ((-110, -290), (60, -112)), {})]):
        s += P(w, 480 + i * 194, 1000 - j(i) + (i % 2) * 20, 1.08, mood=m, arms=a, **kw)
    um = g(el(0, 0, 160, 160, "#2f6f58") + "".join(pt(f"M0,0 L{160*math.cos(i*math.pi/4):.0f},{160*math.sin(i*math.pi/4):.0f}", "none", O, 4) for i in range(8)), 170, 985, .85, 20 + S(t, .3, 3))
    return s + f'<g transform="translate(170,985) scale(1,.72) translate(-170,-985)">{um}</g>' + petals(t, 22, 10)
# 23 Động Phong Nha
def b23():
    R = random.Random(23); s = defs([(0, "#4a3a4e"), (.5, "#9a6840"), (1, "#c98a46")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(980, 480, 760, "#ffd98a", .95) + glow(1720, 300, 500, "#8fb4e6", .8)
    for i in range(46):
        x = i * 43 + R.uniform(-15, 15); L = R.uniform(90, 420) * (1.1 - .5 * math.sin(i / 46 * math.pi)); w = R.uniform(26, 60)
        s += F(f"M{x-w},0 Q{x-w*.4},{L*.6} {x},{L} Q{x+w*.4},{L*.6} {x+w},0Z", R.choice(["#7a5236", "#a97443", "#5d4038", "#c08c50"] if x < 1400 else ["#6d7b98", "#55617f", "#8796b0"]))
    s += F("M720,900 Q690,500 820,300 Q900,190 990,300 Q1130,520 1120,900 Z", "#e6a550") + "".join(F(f"M{750+i*32},{900} Q{760+i*27},{520} {840+i*13},{330+abs(5-i)*14} l8,4 Q{780+i*27},540 {764+i*32},900Z", ["#c9843c", "#f4c274"][i % 2]) for i in range(11))
    s += F("M1180,900 Q1190,480 1230,120 H1480 Q1500,560 1510,900 Z", "#d9a867") + "".join(F(f"M{1200+i*30},900 Q{1206+i*28},460 {1240+i*24},130 l10,0 Q{1220+i*28},470 {1214+i*30},900Z", ["#b98247", "#f1d09a"][i % 2]) for i in range(10))
    return s + F("M0,760 Q300,640 640,800 T1920,760 V1080 H0Z", "#8f5c38") + rc(0, 900, W, 190, "#4b3a38", 0, None) + "".join(rc(0, y, W, 5, "#35292a", 0, None) for y in (940, 990, 1045))
def f23(t, u):
    s = "".join(el(x, y, 9 + 3 * S(t + x, .7), 9 + 3 * S(t + x, .7), "#fff3b8", None, 0, 'opacity=".9"') for x, y in [(140, 700), (330, 660), (1640, 690), (1800, 640), (520, 720)])
    s += rc(-10, 760, 1940, 16, "#3a3236", 6) + rc(-10, 836, 1940, 12, "#3a3236", 6) + "".join(rc(x, 742, 20, 190, "#3a3236", 6) for x in range(40, 1920, 300))
    for i, (w, x, k, a, m) in enumerate([(TANK, 470, 1.42, ((-60, -112), (74, -236)), "smile"), (WHT, 690, 1.42, ((-60, -112), (76, -236)), "happy"), (TRIP, 910, 1.5, ((-60, -112), (76, -236)), "happy"), (AD[4] | dict(aodai=False, dress=None, top="#a9c4e6", inner="#fffaf0", pants="#7290b8", cap="#fffaf0"), 1140, 1.42, ((-60, -112), (60, -112)), "happy"), (CAPG, 1360, 1.42, ((-76, -236), (60, -112)), "happy"), (JER | dict(stripes=None, top="#2f3348", shorts="#a9a08e"), 1580, 1.45, ((-60, -112), (70, -200)), "smile")]):
        s += P(w, 500 + i * 186, 1030, k * .76, mood=m, look=[.5, .3, 0, -.2, -.4, -.5][i], arms=a, tilt=S(t + i * .25, .5, 2.5), blink=bl(t, i * .4))
    return s
# 24 Cồn cát, điện gió
def b24(): return defs([(0, "#5b9fd0"), (.6, "#bfe0e6"), (1, "#fdeec4")]) + sky(760) + cloud(360, 200, 1.6) + cloud(1560, 260, 1.7) + cloud(1000, 110, .9) + bush(24, 0, W, 716, 26, ["#5f7f4c", "#7f9a55", "#4f6f48"], 80) + F("M0,730 Q500,650 1000,735 T1920,700 V1080 H0Z", "#f0d79c") + F("M0,860 Q600,790 1200,880 T1920,850 V1080 H0Z", "#e4c17e") + "".join(F(f"M{x},{y} q60,-14 130,0 q-60,8 -130,0Z", "#c9a263") for x, y in [(180, 820), (560, 930), (1040, 990), (1450, 830), (1700, 970), (260, 1020)])
def f24(t, u):
    s = turbine(1500, 730, .55, t * 95 + 20) + turbine(270, 725, .45, t * 110 + 70) + turbine(960, 780, 1.12, t * 80)
    for i, (w, x) in enumerate([(JER, 330), (NAVY, 590), (TRIP, 850), (TANK, 1110), (BALD, 1360), (BIG, 1610)]):
        z = abs(math.sin((t / .625 + i * .5) * math.pi)) ; y = 990 - 90 * z * (1 if i % 2 == 0 else .75)
        s += el(x, 992, 85 - 25 * z, 13, "#3a2f1e", None, 0, 'opacity=".3"') + P(w, x, y, 1.35, mood="happy", shadow=False, arms=((-100, -300 - 12 * z), (100, -300 - 12 * z)))
    return s
# 25 Ngước nhìn cối gió, tạo dáng
def b25(): return defs([(0, "#4f92cc"), (1, "#d4ecec")]) + sky(1080) + cloud(330, 240, 1.7) + cloud(1610, 380, 1.5) + cloud(980, 120, 1.0) + F("M0,940 Q700,860 1920,930 V1080 H0Z", "#d9b877") + bush(26, 0, 300, 930, 50, ["#6f8a4c", "#8aa35a"], 24) + bush(27, 1640, 1920, 930, 50, ["#6f8a4c", "#8aa35a"], 24)
def f25(t, u):
    s = turbine(1100, 1000, 1.65, t * 45 + 15); p = ease(t / .5)
    L = [(JER, 330, 1.75, ((-60, -112), (78, -214)), "happy", .3), (BIG, 1590, 1.85, ((-72, -210), (60, -112)), "smile", -.3), (BALD, 640, 1.7, ((-100, -296), (60, -112)), "happy", .2), (TANK, 1290, 1.75, ((-60, -112), (92, -300)), "smile", -.2), (NAVY, 960, 1.8, ((34, -164), (-34, -158)), "smile", 0)]
    for i, (w, x, k, a, m, l) in enumerate(L): s += P(w, x, 1300 - 120 * k * .5 + 500 * (1 - ease((t - i * .1) / .4)), k * 1.1, mood=m, look=l, arms=a, shadow=False)
    return s
# 26 Bóng đổ trên đường
def b26(): return defs([(0, "#6fb0d8"), (1, "#fdeec4")]) + sky(520) + cloud(420, 160, 1.4) + cloud(1300, 230, 1.0) + bush(28, 0, 860, 505, 30, ["#8a7a4c", "#7f9a55", "#a08a55"], 50) + bush(29, 1060, W, 505, 60, GR, 50) + F("M0,510 H1920 V1080 H0Z", "#cfa468") + F("M930,512 H1000 Q1060,640 1700,1080 H120 Q820,700 930,512Z", "#8d8f98") + "".join(F(f"M{960+i*3},{560+i*i*22} l{6+i*2},0 l{4+i*2},{26+i*9} l{-14-i*5},0Z", "#f4ecd8") for i in range(5))
def peach_none(): return rc(1420, 700, 46, 80, "#f2bd4a", 0, None)
def f26(t, u):
    s = turbine(1330, 520, .8, t * 80) + turbine(760, 515, .4, t * 100 + 30)
    sh = ""
    for i, x in enumerate((-640, -385, -130, 130, 385, 640)):
        w = S(t + i * .2, 1.6, 16); r = lambda a: re_black(a)
        sh += f'<g transform="translate({960+x},1100) scale(1.15,2.05)">{r(person(0, 0, 1, **{**[JER, NAVY, TRIP, TANK, CAPG, BIG][i], "shadow": False, "arms": ((-128, -318 + w), (128, -318 - w))}))}</g>'
    return s + f'<g opacity=".62" transform="translate(960,1100) scale(1,.52) translate(-960,-1100)">{sh}</g>' + petals(t, 26, 8)
def re_black(a):
    a = re.sub(r'fill="#[0-9a-fA-F]+"', 'fill="#3d3c4c"', a); a = re.sub(r'stroke="#[0-9a-fA-F]+"', 'stroke="#3d3c4c"', a); return re.sub(r' opacity="\.\d+"', '', a)
# 27 Gala
def b27():
    s = defs([(0, "#1d2a78"), (.55, "#6a3fa8"), (1, "#f0587a")], [(0, "#e2557e"), (1, "#8f2f66")]) + rc(0, 0, W, 760, "url(#g0)", 0, None) + "".join(F(f"M960,640 L{960+1500*math.cos(a):.0f},{640-1500*math.sin(a):.0f} L{960+1500*math.cos(a+.06):.0f},{640-1500*math.sin(a+.06):.0f}Z", c, .55) for a, c in [(.15 + i * .3, ["#ff8a5c", "#5fb0ff", "#ffc65c"][i % 3]) for i in range(10)])
    s += glow(960, 560, 620, "#ffb36b", .8)
    for x in (200, 1720): s += F(f"M{x-14},760 Q{x+20},560 {x},380 l18,0 Q{x+46},560 {x+18},760Z", "#271c52") + "".join(F(f"M{x},{390} Q{x+math.cos(a)*110:.0f},{390-math.sin(a)*110-40:.0f} {x+math.cos(a)*220:.0f},{390-math.sin(a)*150+30:.0f} Q{x+math.cos(a)*90:.0f},{400-math.sin(a)*80:.0f} {x},400Z", "#271c52") for a in (-.1, .5, 1.1, 2.0, 2.6, 3.2))
    return s + rc(0, 760, W, 330, "url(#g1)", 0, None)
TX = 'font-family="Montserrat" font-weight="900" text-anchor="middle" stroke-linejoin="round" paint-order="stroke"'
def f27(t, u):
    s = f'<text {TX} x="960" y="190" font-size="104" fill="#fff4dc" stroke="#3a2470" stroke-width="18">CÙNG NHAU</text><text {TX} x="960" y="300" font-size="84" fill="#ffc65c" stroke="#3a2470" stroke-width="16">ĐI · CƯỜI · NHỚ</text>'
    row = [BIG, JER | dict(stripes=None, top="#3f8fc7"), WHT, TANK | dict(sleeve="short", shorts=None), AD[1] | dict(aodai=False, dress=-40, sleeve="short", top="#f3a59a"), TRIP | dict(shorts="#c9b48e"), AD[3] | dict(aodai=False, dress=-34, sleeve="none", top="#a8d8c0"), JER | dict(stripes=None, top="#e2452f"), CAPG | dict(cap=None), BALD | dict(top="#2f9e68", shorts=None, pants="#8a7a68")]
    for i, w in enumerate(row):
        b = abs(math.sin((t / .625 + i % 2 * .5) * math.pi)); s += P(w, 150 + i * 180, 950 - 14 * b + (i % 2) * 30, 1.12, mood="happy", arms=((-60, -112), (92, -296 + S(t + i * .13, 1.6, 14))) if i % 2 else ((-92, -296 + S(t + i * .13, 1.6, 14)), (60, -112)))
    R = random.Random(27)
    for i in range(46): s += g(rc(-7, -4, 14, 8, R.choice(["#ffc65c", "#ff7a9a", "#7ad0ff", "#9be08a", "#fff4dc"]), 2, None), R.uniform(0, W), (R.uniform(0, H) + t * R.uniform(120, 260)) % H, 1.2, t * 200 + i * 40)
    return s
# 28 Hoàng hôn, nhớ nhà
def b28(): return defs([(0, "#4a5a8f"), (.45, "#d98a7a"), (.8, "#ffc27a"), (1, "#ffe3a0")]) + sky(760) + glow(620, 560, 520, "#fff0bd", 1) + el(620, 580, 70, 70, "#fff6d2", None) + cloud(300, 180, 1.2, "#f2b0a0", "#b9809a") + cloud(1130, 120, .9, "#f2b0a0", "#b9809a") + bush(30, 0, W, 740, 34, ["#5a5a58", "#6b6455", "#4c5055"], 80) + F("M0,745 Q900,710 1920,750 V1080 H0Z", "#8f7a5c") + F("M880,750 H940 Q1000,880 1300,1080 H500 Q820,880 880,750Z", "#6d6878")
def f28(t, u):
    s = turbine(300, 750, .7, t * 50) + P(SON, 760, 1010, 1.75, look=.55, mood="smile" if u < .4 else "tender", tilt=4, arms=((-58, -116), (84, -178)), blink=bl(t, 1.2)) + g(rc(-22, -40, 44, 76, "#2d2730", 7) + rc(-16, -32, 32, 58, "#ffe9b0", 4, None), 760 + 88 * 1.75, 1010 - 196 * 1.75, 1.1, 10)
    k = ease((t - .35) / .5); m = sky_bubble(t)
    return s + el(1000, 520, 14 * k, 12 * k, "#fffaf0") + el(1050, 478, 24 * k, 20 * k, "#fffaf0") + g(m, 1440, 380 + S(t, .4, 6), max(k, .001))
def sky_bubble(t):
    d = "".join(el(a, b, r1, r2, "#fffaf0") for a, b, r1, r2 in [(-250, 30, 140, 130), (-110, -110, 190, 140), (120, -120, 200, 140), (260, 20, 150, 140), (120, 130, 220, 130), (-130, 130, 200, 120)]) + el(0, 0, 330, 190, "#fffaf0", None)
    return d + house(0, 90, .52) + P(MOM, -80, 165, .66, mood="happy", arms=((-96, -296 + S(t, 1.6, 14)), (60, -112))) + P(DAD, 60, 165, .69, mood="happy", arms=((-60, -112), (96, -296 - S(t, 1.6, 14))))
# 29 Góc bàn làm việc: chợp mắt
def b29(): return office(900) + "".join(rc(x, 180, 14, 480, "#cfd8f4", 0, None) for x in (1180, 1420, 1660)) + rc(1080, 110, 760, 560, "#8f93ae", 0, None) + "".join(rc(x, 150, 16, 480, "#e6ecff", 0, None) for x in (1200, 1450, 1700))
def f29(t, u):
    b = S(t, .5, 5)
    s = P(SONW, 760, 1330 + b, 2.7, legs=False, look=-.1, tilt=-9, mood="tender", arms=((-70, -262), (14, -206)))
    s += limb([(760 + 12 * 2.7, 1330 + b - 214 * 2.7), (760 - 1 * 2.7, 1330 + b - 252 * 2.7)], 26, "#f3c9a2")
    for i in range(3):
        q = (t * .55 + i / 3) % 1; s += f'<text {TX} x="{1010+q*170:.0f}" y="{430-q*250:.0f}" font-size="{50+q*60:.0f}" fill="#fffaf0" stroke="#6a3fa0" stroke-width="10" opacity="{min(1,(1-q)*2.2):.2f}">Z</text>'
    s += desk(60, 985, 1800, "#dcc2a0") + g(rc(-20, -50, 40, 46, "#8d98a0", 3) + rc(-70, -10, 140, 14, "#8d98a0", 6) + rc(-190, -330, 380, 284, "#33343f", 12) + rc(-172, -312, 344, 248, "#4a3f86", 6, O, 3) + '<text x="-150" y="-210" font-family="Montserrat" font-weight="800" font-size="76" fill="#fff">9:57</text>' + "".join(rc(-150 + i * 60, -160, 46, 60, ["#ef7d32", "#f0c24a", "#7cc0e6", "#f59ab0"][i], 6, None) for i in range(4)), 1440, 990, 1.12)
    fan = g(pt("M0,0 V-70", "none", O, 16) + rc(-46, -8, 92, 12, "#fffaf0", 5) + el(0, -130, 66, 66, "#fffaf0") + "".join(f'<g transform="translate(0,-130) rotate({t*500+i*120:.0f})">' + el(0, -30, 15, 28, "#c3b2ea", O, 3) + "</g>" for i in range(3)) + el(0, -130, 10, 10, "#6a3fa0"), 230, 988, 1.35)
    return s + fan + rc(1050, 910, 74, 78, "#b79be0", 10) + pt("M1050,928 q-34,16 0,42", "none") + goat(1750, 988, .95) + rc(420, 962, 190, 24, "#a8d8b0", 4)
# 30 Phòng đào tạo, cả phòng vẫy tay
def b30(): return office(820) + rc(380, 150, 420, 240, "#ffffff", 0, None) + rc(960, 150, 560, 260, "#f8f4ee", 0, None)
def f30(t, u):
    s = rc(380, 150, 420, 240, "none", 4) + rc(960, 150, 560, 260, "none", 4) + rc(950, 136, 580, 20, "#8d98a0", 6) + f'<text {TX} x="1240" y="265" font-size="52" fill="#6a3fa0">LỚP HỌC {TEN["phong_tat"]}</text><text {TX} x="1240" y="335" font-size="40" fill="#ef7d32">Mỗi ngày một điều mới</text>'
    v = lambda i: S(t + i * .17, 1.6, 12)
    back = [TEAM[1], AD[3] | dict(aodai=False, dress=None, top="#3f9a70", pants="#454a5c"), TEAM[4], JER | dict(stripes=None, top="#6a3fa0", collar="#ef7d32"), TEAM[1] | dict(glasses=True, top="#dfe9f4"), TEAM[2], TEAM[3], AD[4] | dict(aodai=False, dress=None, top="#f0b8c4", pants="#454a5c", glasses=True), BIG | dict(shorts=None, pants="#454a5c", top="#c9b79c")]
    front = [TEAM[0] | dict(top="#7a6a5c"), TEAM[5] | dict(wide=1, top="#b9bcc4"), TANK | dict(sleeve="short", shorts=None, pants="#e0d2b4", badge=True), SONW, TEAM[0], TANK | dict(sleeve="long", top="#26303f", shorts=None, glasses=True), TEAM[0] | dict(top="#8fb4dc", sleeve="long")]
    for i, w in enumerate(back): s += P(w, 160 + i * 200, 860, 1.15, mood=["happy", "smile"][i % 2], arms=((-60, -112), (94, -280 + v(i))), blink=bl(t, i * .3))
    for i, w in enumerate(front): s += P(w, 250 + i * 236, 1120, 1.2, mood=["happy", "happy", "smile"][i % 3], shadow=False, arms=((-60, -112), (94, -270 + v(i + 4))) if i % 2 else ((-94, -270 + v(i + 4)), (60, -112)), blink=bl(t, i * .37))
    return s
# 31 Sân khấu công nghệ
def b31(): return defs([(0, "#2a2350"), (1, "#6a49a8")], [(0, "#f4f0fa"), (1, "#c9bfe0")]) + rc(0, 0, W, 780, "url(#g0)", 0, None) + rc(300, 110, 1320, 640, "#46358a", 0, None) + glow(960, 400, 460, "#a98bff", .9) + "".join(F(f"M{x},0 L{x-160},780 H{x+60} Z", c, .22) for x, c in [(200, "#8fd0ff"), (560, "#ffffff"), (1400, "#ffffff"), (1760, "#8fd0ff")]) + rc(0, 780, W, 310, "url(#g1)", 0, None) + "".join(bush(40 + i, x, x + 300, 1040, 60, ["#f7a8bb", "#c3b2ea", "#f48fa9", "#fbd9e0"], 34) for i, x in enumerate((-40, 1660)))
def f31(t, u):
    s = "".join(f'<g transform="translate(960,350) rotate({t*(30 if i%2 else -24):.1f})"><circle r="{170+i*34}" fill="none" stroke="{c}" stroke-width="9" stroke-dasharray="{d}"/></g>' for i, (c, d) in enumerate([("#c9b6ff", "150 60"), ("#7cd0ff", "60 34"), ("#ffc65c", "230 120")])) + f'<text {TX} x="960" y="408" font-size="170" fill="#fff" stroke="#6a3fa0" stroke-width="14">AI</text>'
    row = [TEAM[0] | dict(top="#d8c4a4", sleeve="long"), TANK | dict(sleeve="long", top="#7a2f40", shorts=None, pants="#33343f"), JER | dict(stripes=None, top="#6a3fa0"), WHT, SONW | dict(sleeve="long"), AD[1] | dict(aodai=False, dress=-40, top="#e08a3c"), AD[5] | dict(aodai=False, dress=-34, top="#33343f"), BIG | dict(shorts=None, pants="#454a5c", top="#8f9bd8", sleeve="long"), TEAM[2]]
    for i, w in enumerate(row): s += P(w | dict(badge=False), 200 + i * 190, 960 + (i % 2) * 24, 1.24, mood="happy" if i % 2 else "smile", arms=((-60, -112), (52, -180 + abs(S(t + i * .1, .8, 8)))), blink=bl(t, i * .33)) + thumb(200 + i * 190 + 52 * 1.24, 960 + (i % 2) * 24 + (-180 + abs(S(t + i * .1, .8, 8))) * 1.24)
    return s
def thumb(x, y): return limb([(x, y - 8), (x + 1, y - 26)], 10, "#f3c9a2")
# 32 Quà Tết, hẹn ngày về
def b32(): return office(900) + window(1160, 130, 600, 470, "") + F("M1160,470 Q1400,380 1760,450 V600 H1160Z", "#7f86ab") + bush(33, 1160, 1760, 560, 40, ["#f7a8bb", "#f48fa9", "#fbd9e0"], 30)
def f32(t, u):
    k = ease((t - .2) / .5)
    s = wframe(1160, 130, 600, 470) + P(TEAM[4], 1420, 1320, 2.25, legs=False, look=-.7, mood="happy", arms=((-92, -176), (60, -112)), blink=bl(t))
    s += P(SONW, 700, 1330, 2.5, legs=False, look=.4, mood="happy" if t > .5 else "smile", arms=((-40, -128), (56, -128)), scarf="#d8473b") + gift(730, 1072, 1.6 * (.9 + .1 * k)) + envelope(1190, 940, 1.25, -8 + S(t, .7, 4))
    s += goat(330, 1070, 1.35, S(t, 1.6, 3)) + rc(-10, 1066, 1940, 40, "#dcc2a0", 0) + petals(t, 32, 14)
    return s


# ===== Phút thứ hai =====
def T(x, y, sz, fill, txt, st="#4a2a1a", sw=0, anchor="middle", wt=800):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-family="Montserrat" font-weight="{wt}" font-size="{sz}" fill="{fill}" text-anchor="{anchor}"' + (f' stroke="{st}" stroke-width="{sw}" stroke-linejoin="round" paint-order="stroke"' if sw else "") + f'>{txt}</text>'
def bubble(x, y, w, h, tx, ty, lines, sz=46, k=1, fill="#fffaf0", c="#4a2a1a"):
    if k <= .01: return ""
    s = pt(f"M{-w*.12},{h/2-14} L{tx-x},{ty-y} L{w*.12},{h/2-14} Z", fill) + rc(-w / 2, -h / 2, w, h, fill, 40) + pt(f"M{-w*.12+5},{h/2-8} L{w*.12-5},{h/2-8}", "none", fill, 14)
    n = len(lines); return g(s + "".join(T(0, (i - (n - 1) / 2) * sz * 1.2 + sz * .35, sz, c, l) for i, l in enumerate(lines)), x, y, k)
LAV = "#b9a6e8"
HERO = dict(hair="short", hc="#2b2220", top=LAV, collar="#cfc0f2", pants="#2f2f38", skin="#f6cfa8")
CAPM = dict(hair="short", hc="#2b2220", top="#2f3b58", pants="#2f2f38", cap="#4a5046", glasses=True, badge=True, skin="#efc096")
NURSE = dict(hair="pony", hc="#3a2620", top="#2fb5b5", pants="#2fb5b5", collar="#d8f3f0", sleeve="short", skin="#f8d3b0")
BB = dict(hair="mid", hc="#2a2020", top="#a3263c", trim="#fbeedd", sleeve="short", pants="#3d3a4a", skin="#f8d3b0")
DV = dict(hair="long", hc="#6a4030", top="#2c3a60", inner="#fffaf0", glasses=True, pants="#2c3a60", skin="#f3c79f")
def LS(**k): return dict(top=LAV, collar="#cfc0f2", pants="#2f2f38") | k
def drop(x, y, k=1, face=True, rot=0):
    s = pt("M0,-70 Q46,-10 42,24 Q36,62 0,62 Q-36,62 -42,24 Q-46,-10 0,-70 Z", "#e0404a") + pt("M-24,18 Q-26,40 -8,48", "none", "#fff", 6, 'opacity=".6"')
    if face: s += el(-14, 14, 5, 7, "#3a241b", None) + el(16, 14, 5, 7, "#3a241b", None) + pt("M-9,30 Q1,40 11,30", "none", "#3a241b", 4)
    return g(s, x, y, k, rot)
def heart(x, y, k, c="#e0404a"): return g(pt("M0,40 C-70,-8 -48,-62 0,-26 C48,-62 70,-8 0,40 Z", c), x, y, k)
def bag(x, y, k, lvl, t):
    s = pt("M0,-120 V-82", "none", O, 6) + rc(-46, -86, 92, 128, "#fdf3ee", 16) + rc(-40, 36 - 112 * lvl, 80, 112 * lvl, "#e0404a", 10, None) + rc(-46, -86, 92, 128, "none", 16)
    s += el(-15, -20, 5, 7, "#3a241b", None) + el(15, -20, 5, 7, "#3a241b", None) + pt("M-11,-4 Q0,8 11,-4", "none", "#3a241b", 4) + pt("M-46,-10 q-24,-4 -30,-26 M46,-10 q24,-4 30,-26", "none", O, 7)
    return g(s, x, y, k, S(t, .8, 4))
def armchair(x, y, k, who, look, mood, arms, t, extra="", cross=False, **kw):
    s = el(0, 8, 190, 22, "#22303a", None, 0, 'opacity=".45"') + limb([(-120, 0), (-150, -330)], 12, "#cfd4d8") + limb([(120, 0), (150, -330)], 12, "#cfd4d8")
    s += rc(-108, -520, 216, 380, "#3b3a44", 34) + "".join(pt(f"M{sx*108},{-480+i*44} l{sx*26},14", "none", "#f4f0e6", 5) for i in range(7) for sx in (-1, 1))
    s += person(0, -58, 1.25, **{**who, "legs": False, "look": look, "mood": mood, "arms": arms, **kw}) + rc(-96, -196, 192, 60, "#3b3a44", 20)
    for i, (hx, fx) in enumerate(((-34, -52 if not cross else 34), (34, 52 if not cross else -30))):
        s += limb([(hx, -172), (hx * 1.5, -96), (fx, -34)], 42, who["pants"]) + limb([((hx * 1.5 + 2 * fx) / 3, -56), (fx, -22)], 30, "#ffffff") + el(fx, -6, 34, 16, "#26252b")
    s += rc(-170, -232, 60, 24, "#26252b", 10) + rc(110, -232, 60, 24, "#26252b", 10)
    return g(s + extra, x, y, k)
def sweat(x, y, k, t, n=3): return "".join(g(pt("M0,-16 Q12,2 9,10 Q0,20 -9,10 Q-12,2 0,-16 Z", "#8fd3f0", O, 3), x + [(-1) ** i * (90 + 16 * i)][0] * k, y - 20 * i + ((t * 90 + i * 31) % 70) * k, k * 1.1) for i in range(n))
# Thư viện
def b_lib(): return defs([(0, "#dfeae2"), (1, "#f6ecd2")], [(0, "#c9b79c"), (1, "#a08a6a")]) + rc(0, 0, W, 860, "url(#g0)", 0, None) + rc(0, 860, W, 230, "url(#g1)", 0, None) + "".join(rc(x, 150, 380, 720, "#9a6a48", 0, None) + "".join(rc(x + 18, 178 + j * 172, 344, 140, "#6e4a34", 0, None) + "".join(rc(x + 24 + i * 34, 318 + j * 172 - (90 + (i * 37 + j * 23) % 44), 28, 90 + (i * 37 + j * 23) % 44, ["#d8473b", "#3a9490", "#f2bd4a", "#5a8fc7", "#b48ad0", "#6faa5a", "#ef8468"][(i * 3 + j) % 7], 0, None) for i in range(10)) for j in range(4)) for x in (40, 1500)) + rc(560, 150, 800, 710, "#8fb8a8", 0, None) + rc(600, 270, 340, 590, "#cfe3cf", 0, None) + rc(980, 270, 340, 590, "#cfe3cf", 0, None) + el(600, 330, 60, 60, "#d8473b", None) + el(1320, 330, 60, 60, "#d8473b", None)
def f_lib(t, u):
    s = rc(560, 150, 800, 710, "none", 6) + rc(740, 176, 440, 76, "#fffaf0", 12) + T(960, 232, 50, "#e0652f", "THƯ VIỆN")
    s += P(dict(hair="long", hc="#241f1f", top="#fffaf0", sleeve="short", glasses=True, badge=True, lany="#f0c24a", pants="#5a6a8a", skin="#f8d3b0"), 760, 1010, 1.75, mood="happy" if u > .5 else "smile", look=.3, tilt=5, arms=((30, -150), (-30, -146)), blink=bl(t, .4))
    s += P(dict(hair="long", hc="#1f1b1c", top="#ffffff", collar="#ffffff", pants="#2f2f38", skin="#f8d3b0", badge=True), 1190, 1010, 1.75, mood="smile", look=-.35, arms=((-34, -150), (34, -150)), blink=bl(t)) + g(pt("M-70,-46 L0,-34 L70,-46 V40 L0,52 L-70,40 Z", "#6a3fa0") + pt("M0,-34 V52", "none") + T(-34, 12, 20, "#ffe9a8", "DATA") + T(36, 12, 20, "#ffe9a8", "2026"), 1190, 742, 1.15)
    return s
# Hồ sen và mèo
def lotus(x, y, k, c="#fff6f4"): return g("".join(f'<g transform="rotate({a})">' + pt("M0,0 Q-22,-40 0,-82 Q22,-40 0,0 Z", c, "#d9a0ae", 3) + "</g>" for a in (-68, 68, -44, 44, -20, 20, 0)) + el(0, -12, 12, 9, "#f6d36b", None), x, y, k)
def leaf(x, y, k, rot=0, c="#5fa35a"): return g(pt("M0,150 Q-6,60 0,0", "none", "#4a7a3c", 8) + el(0, 0, 96, 60, c) + "".join(pt(f"M0,0 L{82*math.cos(i*math.pi/4):.0f},{50*math.sin(i*math.pi/4):.0f}", "none", "#3f7a44", 3) for i in range(8)), x, y, k, rot)
def cat(x, y, k, t):
    s = pt(f"M50,-20 Q{130+S(t,.7,14):.0f},-30 {120+S(t,.7,22):.0f},-120", "none", O, 46) + pt(f"M50,-20 Q{130+S(t,.7,14):.0f},-30 {120+S(t,.7,22):.0f},-120", "none", "#a08a80", 34)
    s += pt("M-66,0 Q-84,-130 -34,-176 H34 Q84,-130 66,0 Z", "#fffaf0") + pt("M44,-150 Q78,-90 62,-4 L36,-4 Q52,-90 30,-150 Z", "#c0aa9c", None) + el(-28, -4, 24, 14, "#fffaf0") + el(28, -4, 24, 14, "#fffaf0")
    s += pt("M-64,-230 L-60,-300 L-22,-266 Z M64,-230 L60,-300 L22,-266 Z", "#a08a80") + el(0, -214, 76, 64, "#fffaf0") + pt("M-74,-222 Q-60,-282 -10,-276 L-14,-222 Q-40,-196 -74,-222 Z M74,-222 Q60,-282 10,-276 L14,-222 Q40,-196 74,-222 Z", "#c0aa9c", None)
    q = bl(t, .5); s += "".join(pt(f"M{e-10},-216 q10,8 20,0", "none", "#3a241b", 5) if q else el(e, -218, 12, 14, "#5aa9e0", O, 4) + el(e, -218, 5, 8, "#3a241b", None) + el(e + 3, -223, 3, 3, "#fff", None) for e in (-32, 32))
    s += pt("M-7,-198 H7 L0,-190 Z", "#ee8f9c", O, 3) + pt("M0,-190 Q-10,-178 -18,-186 M0,-190 Q10,-178 18,-186", "none", O, 4) + pt("M-46,-196 l-40,-8 M-46,-188 l-40,4 M46,-196 l40,-8 M46,-188 l40,4", "none", O, 3)
    return g(s, x, y, k)
def b_lotus(): return defs([(0, "#cfe6d0"), (1, "#f7eec4")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + bush(41, 0, W, 330, 130, GR, 90) + bush(42, 300, 1700, 110, 70, ["#f48fa9", "#e0709a", "#f9c2cc", "#6aa851"], 60) + bush(43, 0, W, 620, 110, ["#4f8f4c", "#6aa851", "#3d7a4a"], 60) + F("M700,520 H1220 L1560,1080 H360 Z", "#d6bf9a") + "".join(rc(500 - i * 40, 700 + i * 110, 920 + i * 80, 14, "#a88a62", 0, None) for i in range(4))
def f_lotus(t, u):
    s = "".join(leaf(x, y, k, S(t + x, .3, 4), c) for x, y, k, c in [(140, 520, 1.5, "#6fb35f"), (330, 690, 1.3, "#5fa35a"), (90, 830, 1.7, "#7fbf66"), (1620, 540, 1.4, "#5fa35a"), (1810, 700, 1.7, "#7fbf66"), (1660, 850, 1.3, "#6fb35f")]) + "".join(lotus(x, y, k) for x, y, k in [(240, 520, 1.2), (420, 600, 1.0), (180, 720, 1.1), (1500, 590, 1.1), (1720, 480, 1.3), (1770, 780, 1.1)])
    s += P(dict(hair="long", hc="#1f1b1c", top="#fff3e6", dress=-10, glasses=True, skin="#f8d3b0"), 1080, 1010, 2.0, mood="happy", tilt=-6, look=-.3, arms=((-66, -128), (30, -140))) + pt("M1060,585 l-30,-14 v30 Z M1100,585 l30,-14 v30 Z", "#ffffff")
    return s + cat(720, 1010, 1.5, t) + (heart(850, 560 - 60 * ease((t - .7) / 1.4), .9 * ease((t - .7) / .4), "#f0707e") if t > .7 else "") + petals(t, 41, 12)
# Hiến máu 1: hồi hộp
def b_hm():
    s = defs([(0, "#e8545a"), (1, "#b92c3c")], [(0, "#3f6470"), (1, "#2b4650")]) + rc(0, 0, W, 800, "url(#g0)", 0, None) + F("M620,60 Q960,240 1500,60 Q1920,0 1920,300 V420 Q1500,330 1240,520 Q960,640 620,470 Z", "#f0808a", .6) + rc(0, 790, W, 300, "url(#g1)", 0, None)
    R = random.Random(44)
    for _ in range(16):
        x, y = R.uniform(0, W), R.uniform(850, 1070); s += "".join(F(f"M{x},{y} q{40+i*16},{-26-i*4} {96+i*18},{-10+i*6} q-40,{14} {-96-i*18},{10-i*6}Z", ["#d9ac52", "#7fa3a0"][i % 2], .8) for i in range(2))
    return s
def tag(x, y, k=1, txt=TEN["hien_mau"]): return g(rc(-128, -34, 256, 68, "#6a3fa0", 16, "#ffe9a8", 5) + T(0, 17, 46, "#ffe9a8", txt, wt=900), x, y, k)
def f_hm1(t, u):
    sh = S(t, 9, 2.4); lv = .15 + .2 * u
    s = rc(520, 70, 880, 150, "#fffaf0", 24) + T(960, 138, 58, "#d8343f", "HIẾN MÁU CỨU NGƯỜI") + T(960, 194, 34, "#4a2a1a", "Một nghĩa cử cao đẹp", wt=700) + heart(470, 150, 1.0 + .1 * abs(S(t, .8))) + heart(1450, 150, 1.0 + .1 * abs(S(t, .8)))
    s += armchair(370, 990, 1.1, CAPM, .35, "smile", ((-40, -150), (40, -150)), t, g(rc(-32, -56, 64, 96, "#2d2730", 8) + rc(-25, -48, 50, 78, "#8fd0ec", 4, None), 0, -258, .9) , blink=bl(t))
    s += limb([(1235, 1000), (1235, 330)], 9, "#cfd4d8") + limb([(1180, 330), (1290, 330)], 9, "#cfd4d8") + bag(1190, 470, 1.15, lv, t)
    s += pt(f"M1190,520 Q1180,760 {980+sh},{716}", "none", O, 11) + pt(f"M1190,520 Q1180,760 {980+sh},{716}", "none", "#e0404a", 5)
    s += armchair(850 + sh, 1010, 1.2, HERO, .1, "tense", ((-66, -122), (84, -150)), t, "", cross=True) + rc(962 + sh, 700, 34, 24, "#fffaf0", 5) + sweat(850, 540, .95, t, 4)
    s += P(NURSE, 1500, 1020, 1.75, look=-.7, mood="happy", arms=((-108, -170), (60, -112)), blink=bl(t, .6)) + rc(1650, 760, 230, 20, "#dfe6ea", 4) + rc(1670, 780, 16, 230, "#b9c4ca", 0) + rc(1840, 780, 16, 230, "#b9c4ca", 0) + drop(1720, 712, .7) + g(rc(-26, -62, 52, 62, "#8fd0ec", 6) + T(0, -22, 20, "#fff", "SỮA"), 1810, 760)
    s += tag(850, 1046, .85 + .05 * S(t, .8))
    return s + bubble(560, 292, 390, 92, 770, 440, ["Sợ kim quá đi…"], 40, ease((t - 1.3) / .3))
# Hiến máu 2: tưởng tượng ống tiêm khổng lồ rượt
def b_hm2(): return defs([(0, "#7a4fc0"), (1, "#e06aa8")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + "".join(F(f"M960,560 L{960+1500*math.cos(a):.0f},{560+1500*math.sin(a):.0f} L{960+1500*math.cos(a+.2):.0f},{560+1500*math.sin(a+.2):.0f} Z", "#ffd36b", .45) for a in [i * .4 for i in range(16)]) + F("M0,880 Q480,820 960,880 T1920,870 V1080 H0Z", "#5a3a9a")
def f_hm2(t, u):
    b = abs(math.sin(t / .314 * math.pi / 2)) * 26; x0 = 60 + 60 * S(t, .45)
    s = "".join(pt(f"M{(1900-(t*1500+i*270)%2300):.0f},{180+(i*137)%760} h{120+i*14}", "none", "#fffaf0", 9, 'opacity=".55"') for i in range(9))
    y = 600 - b * .7
    syr = pt("M-90,-120 V120 M-90,0 H20", "none", O, 40) + pt("M-90,-120 V120 M-90,0 H20", "none", "#cfd4d8", 26) + rc(10, -120, 560, 240, "#eaf7fb", 30) + rc(180, -108, 380, 216, "#ff8f9a", 20, None, 0, 'opacity=".85"') + rc(10, -120, 560, 240, "none", 30) + "".join(pt(f"M{240+i*60},-120 v{44 if i%2 else 64}", "none", O, 6) for i in range(6)) + pt("M570,-56 L640,-26 V26 L570,56 Z", "#f0c24a") + pt("M640,0 H800", "none", O, 17) + pt("M640,0 H796", "none", "#e6ecef", 8)
    syr += el(400, -8, 34, 40, "#fff") + el(500, -8, 34, 40, "#fff") + el(412, -4, 12, 16, "#3a241b", None) + el(512, -4, 12, 16, "#3a241b", None) + pt("M362,-66 L430,-46 M538,-66 L472,-46", "none", O, 11) + pt("M396,56 Q450,96 506,56 Z", "#fffaf0")
    s += g(syr, x0 + 60, y, 1.05, S(t, 1.6, 3)) + P(NURSE, x0 + 230, y + 8, 1.15, legs=False, mood="happy", arms=((-104, -300 + S(t, 1.6, 16)), (104, -300 - S(t, 1.6, 16))))
    hx = 1330 + 70 * S(t, .45)
    s += P(HERO, hx, 960 - b, 1.7, mood="scared", look=-.3, walk=t * 17, tilt=S(t, 1.6, 6), arms=((-112, -300 + S(t, 3, 14)), (112, -300 - S(t, 3, 14)))) + sweat(hx, 440, 1.2, t * 2, 4)
    s += tag(hx, 1030, .9)
    s += g(T(0, 0, 110, "#fff36b", "Á Á Á Á!", "#7a2f8f", 20, wt=900), 1540, 210, 1 + .06 * S(t, 3.2), -8) + bubble(720, 150, 460, 100, x0 + 330, y - 330, ["Từ từ đã anh ơi!"], 44, ease((t - 1.2) / .3))
    return s
# Hiến máu 3: xong rồi á?
def b_hm3(): return defs([(0, "#f0787c"), (1, "#c63a48")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(760, 560, 700, "#ffd0c8", .9)
def f_hm3(t, u):
    done = t > 2.0; m = "tense" if t < 1.0 else ("peek" if not done else ("scared" if t < 2.7 else "happy")); sh = S(t, 9, 3) if t < 1 else 0
    s = rc(330, 160, 860, 1000, "#3b3a44", 90) + P(HERO, 760 + sh, 1420, 3.1, legs=False, mood=m, tilt=-4 if t < 1 else 3, look=.5 if t >= 1 else 0, arms=((-66, -120), (92, -166)))
    s += (sweat(760, 520, 2.0, t, 4) if t < 2.7 else "") + g(rc(-46, -18, 92, 36, "#f6d9b8", 16) + heart(0, 0, .3), 760 + 74 * 3.1, 1420 - 176 * 3.1, 1.5, -30)
    s += P(NURSE, 1500, 1330, 2.45, legs=False, look=-.7, mood="happy", arms=((-108, -232 + S(t, 1.6, 8)), (60, -112)))
    s += g(pt("M-60,0 H40", "none", O, 22) + pt("M-60,0 H40", "none", "#8fd0ec", 13) + pt("M40,0 H84", "none", O, 5), 1500 - 108 * 2.45, 1330 - 252 * 2.45, .8, -40)
    s += tag(745, 1020, 1.15)
    return s + bubble(1480, 210, 560, 130, 1500, 420, ["Xong rồi anh ạ!"], 62, ease((t - 1.5) / .3), c="#1f8a8a") + bubble(330, 190, 520, 130, 500, 400, ["Ơ… xong rồi á?"], 58, ease((t - 2.6) / .3))
# Hiến máu 4: người hùng
def b_hm4(): return defs([(0, "#ffd86b"), (1, "#ff9a5c")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + "".join(F(f"M960,620 L{960+1500*math.cos(a):.0f},{620+1500*math.sin(a):.0f} L{960+1500*math.cos(a+.13):.0f},{620+1500*math.sin(a+.13):.0f} Z", "#fff3c0", .75) for a in [i * .262 for i in range(24)]) + F("M0,900 H1920 V1080 H0Z", "#d9704a")
def f_hm4(t, u):
    k = ease(t / .45); y = 832 + 300 * (1 - k) - 8 * abs(S(t, .8)); w = S(t, 1.2, 26)
    s = rc(700, 830, 520, 120, "#fffaf0", 10) + rc(620, 940, 680, 150, "#f6d36b", 10) + T(960, 1040, 84, "#c93328", TEN["hien_mau"], wt=900)
    s += pt(f"M{900},{y-320} Q{640+w},{y-270} {560+w*1.4:.0f},{y-40} Q{760},{y-60} {960},{y-90} Q{1160},{y-60} {1360+w*1.4:.0f},{y-40} Q{1280+w},{y-270} {1020},{y-320} Z", "#d8343f", O, 8)
    s += P(HERO, 960, y, 1.5, mood="happy", arms=((-108, -300), (106, -300)), shadow=False) + heart(960, y - 245, .55)
    s += g(rc(-34, -84, 68, 84, "#8fd0ec", 8) + pt("M-34,-84 L-14,-112 H14 L34,-84 Z", "#fffaf0") + T(0, -34, 25, "#fff", "SỮA") + pt("M10,-106 l14,-44", "none", "#d8343f", 7), 960 + 106 * 1.5, y - 444, 1.15, 8) + g(el(0, 0, 44, 42, "#d9a05a") + "".join(el(a, b, 7, 7, "#6b4030", None) for a, b in [(-14, -10), (12, -16), (16, 12), (-10, 16), (2, 0)]), 960 - 108 * 1.5, y - 486, 1.1)
    for i, (w_, x) in enumerate([(CAPM, 170), (JER, 400), (NAVY, 1520), (NURSE, 1750)]): s += P(w_, x, 1020 - 12 * abs(S(t + i * .2, .8)), 1.4, mood="happy", look=.4 if x < 900 else -.4, arms=((-18, -180 + S(t, 3.2, 9)), (18, -180 - S(t, 3.2, 9))))
    s += drop(640, 560 - 20 * abs(S(t, .8)), 1.05, True, -8) + drop(1290, 540 - 20 * abs(S(t + .3, .8)), 1.05, True, 8)
    s += g(T(0, 0, 96, "#d8343f", "ANH HÙNG GIỌT HỒNG", "#fffaf0", 24, wt=900), 960, 122, .8 + .2 * ease((t - .4) / .3) + .015 * S(t, 1.6))
    R = random.Random(45); return s + "".join(g(rc(-8, -5, 16, 10, R.choice(["#d8343f", "#5a8fc7", "#6faa5a", "#fffaf0", "#b48ad0"]), 2, None), R.uniform(0, W), (R.uniform(0, H) + t * R.uniform(140, 280)) % H, 1.3, t * 220 + i * 40) for i in range(44))
# Bền bỉ vượt khó: đẩy tảng đá "điểm nghẽn"
def b_bb(): return defs([(0, "#54618a"), (.6, "#c98f86"), (1, "#ffd58a")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(1640, 230, 480, "#fff0b8", 1) + cloud(300, 180, 1.7, "#7f88ad", "#666f96") + cloud(860, 120, 1.4, "#8a92b4", "#666f96") + F("M0,900 H1100 V1080 H0Z", "#4f9ab4") + "".join(el(x, y, 90, 6, "#cfeef2", None, 0, 'opacity=".7"') for x, y in [(160, 940), (420, 990), (240, 1040), (640, 960)]) + F("M340,1080 L1560,390 H1920 V1080 Z", "#7c6a5a") + F("M340,1080 L1560,390 H1660 L620,1080 Z", "#9a866f")
def f_bb(t, u):
    q = ease(u * .95); x = 760 + 330 * q; y = 1080 - (x - 340) * .5656; ro = q * 170
    s = "".join(pt(f"M{(i*173+t*90)%1100:.0f},{(i*97+t*620)%860:.0f} l-12,40", "none", "#cfe6f2", 6, 'opacity=".7"') for i in range(18))
    s += limb([(1650, 392), (1650, 190)], 10, "#cfd4d8") + pt(f"M1656,196 Q1740,{180+S(t,1,14):.0f} 1830,214 Q1750,{240+S(t,1,14):.0f} 1656,276 Z", "#f0c24a") + T(1738, 246, 34, "#a3263c", "ĐÍCH") + T(250, 1000, 54, "#fffaf0", "DATA LAKE", "#2f6f8a", 10)
    s += g(el(0, 0, 176, 168, "#8b8478", O, 8) + pt("M-90,-70 l50,34 l-20,50 M70,-100 l-10,54 l46,26 M-40,96 l44,-30", "none", O, 6), x + 250, y - 300, 1, ro) + T(x + 292, y - 318, 42, "#fffaf0", "ĐIỂM", O, 10) + T(x + 292, y - 266, 42, "#fffaf0", "NGHẼN", O, 10)
    return s + P(BB, x + 6, y + 10, 1.5, mood="tense" if u < .55 else "happy", look=.8, tilt=10, walk=t * 8, arms=((96, -196), (112, -226)), shadow=False) + sweat(x + 40, y - 480, .9, t, 3)
def b_card(): return defs([(0, "#0d1f4a"), (1, "#081433")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(470, 560, 640, "#3f6ac0", .9) + F("M0,930 Q500,800 960,960 T1920,820 V880 Q1500,1080 960,1000 T0,990 Z", "#e0a63a") + F("M1920,0 V150 Q1500,60 1250,0 Z", "#e0a63a", .9) + F("M0,0 H380 Q140,60 0,240 Z", "#e0a63a", .9)
def card(who, title, lines, code, t, prop):
    k = ease(t / .4); s = "".join(pt("M0,-16 L4,-4 L16,0 L4,4 L0,16 L-4,4 L-16,0 L-4,-4 Z", "#ffe9a8", None, 0, f'transform="translate({(i*331)%1850+30},{(i*191)%900+50}) scale({.6+1.1*abs(S(t+i*.23,.5)):.2f})"') for i in range(26) if (i*331)%1850 < 860 or (i*191)%900 > 830)
    s += P(who, 470 - 500 * (1 - k), 1300, 2.6, legs=False, mood="happy", arms=((-60, -112), (102, -250 + S(t, .8, 6))), blink=bl(t, .9)) + g(cup(), 470 + 102 * 2.6 - 500 * (1 - k), 1300 - 268 * 2.6 + S(t, .8, 15), 1.25, S(t, .8, 4))
    s += T(1330, 170, 44, "#ffe9a8", TEN["phong"] + " · 2026", wt=700) + rc(1240, 206, 180, 62, "#f0c24a", 30, None) + T(1330, 251, 42, "#0d1f4a", "GIẢI")
    s += g(T(0, 0, 96, "#ffd25a", title, "#6a4312", 12, wt=900), 1330, 385, .7 + .3 * ease((t - .25) / .3)) + rc(960, 420, 740, 6, "#f0c24a", 3, None)
    for i, l in enumerate(lines): s += f'<g opacity="{ease((t-.7-i*.35)/.35):.2f}">' + T(1330, 505 + i * 72, 43, "#fffaf0", l, wt=700) + "</g>"
    return s + rc(1090, 730, 480, 110, "#14306e", 22, "#f0c24a", 5) + T(1330, 806, 62, "#ffd25a", code, wt=900)
def cup(): return pt("M-44,-60 H44 Q44,20 0,26 Q-44,20 -44,-60 Z M-44,-46 Q-86,-46 -70,-8 Q-60,8 -36,2 M44,-46 Q86,-46 70,-8 Q60,8 36,2", "#f0c24a") + pt("M-44,-60 H44 Q44,20 0,26 Q-44,20 -44,-60 Z", "#ffd25a") + rc(-9, 24, 18, 26, "#f0c24a", 0) + rc(-34, 48, 68, 20, "#c98a2a", 5) + pt("M0,-46 L6,-30 L22,-29 L10,-18 L14,-2 L0,-11 L-14,-2 L-10,-18 L-22,-29 L-6,-30 Z", "#fffaf0", None)
def f_bbc(t, u): return card(BB, "BỀN BỈ VƯỢT KHÓ", TEN["ben_bi_tho"], TEN["ben_bi"], t, None)
def f_dvc(t, u): return card(DV, "DỊCH VỤ HOÀN HẢO", TEN["dich_vu_tho"], TEN["dich_vu"], t, None)
# Dịch vụ hoàn hảo: sáu tay lo mọi việc
def b_dv(): return office(900) + glow(960, 480, 620, "#ffe9a8", .9)
def f_dv(t, u):
    X, Y, K = 960, 1260, 2.3; s = ""; c = "#2c3a60"; sk = "#f3c79f"
    P6 = [(-560, 420), (-640, 700), (-420, 210), (560, 420), (640, 700), (420, 210)]; pts = []
    for i, (dx, hy) in enumerate(P6):
        q = S(t + i * .21, 1.2, 26); hx = X + dx; hy += q; sh = (X + (-100 if dx < 0 else 100), Y - 200 * K + 20); m = (X + dx * .62, max(hy, 500) + 90)
        s += pt(f"M{sh[0]},{sh[1]} Q{m[0]:.0f},{m[1]:.0f} {hx},{hy:.0f}", "none", O, 62) + pt(f"M{sh[0]},{sh[1]} Q{m[0]:.0f},{m[1]:.0f} {hx},{hy:.0f}", "none", c, 50) + el(hx, hy, 34, 34, sk); pts.append((hx, hy - 78))
    s += P(DV, X, Y, K, legs=False, mood="happy", look=S(t, .6, .6), arms=(None, None), badge=True)
    ic = [g(rc(-38, -60, 76, 120, "#2d2730", 12) + rc(-29, -48, 58, 88, "#8fd0ec", 4, None) + pt("M-14,-8 l10,12 l20,-26", "none", "#fff", 8), *pts[0], 1.1),
          g(rc(-70, -44, 140, 88, "#7a52ae", 12) + rc(-70, -24, 140, 18, "#2d2730", 0, None) + rc(-54, 8, 34, 22, "#f0c24a", 4, None) + T(26, 30, 22, "#fff", "THẺ"), *pts[1], 1.1, -8),
          g("".join(el(0, 34 - i * 28, 52, 20, ["#5a8fc7", "#7cc0e6", "#a9daf2"][i]) for i in range(3)) + T(0, -14, 20, "#1f3a66", "DWH"), *pts[2], 1.2),
          g(rc(-70, -56, 140, 112, "#fffaf0", 8) + "".join(rc(-54 + i * 30, 40 - h, 22, h, ["#ef8468", "#f2bd4a", "#6faa5a", "#5a8fc7"][i], 2, O, 3) for i, h in enumerate((30, 50, 42, 78))), *pts[3], 1.1, 6),
          g(pt("M-48,10 V-10 A48,48 0 0 1 48,-10 V10", "none", O, 18) + pt("M-48,10 V-10 A48,48 0 0 1 48,-10 V10", "none", "#6a3fa0", 9) + rc(-64, 0, 30, 46, "#6a3fa0", 10) + rc(34, 0, 30, 46, "#6a3fa0", 10), *pts[4], 1.2),
          heart(pts[5][0], pts[5][1], 1.35 + .1 * S(t, 1.6))]
    s += "".join(ic) + desk(60, 1000, 1800, "#dcc2a0")
    return s + g(rc(-300, -52, 600, 104, "#2c3a60", 30, "#f0c24a", 6) + T(0, 20, 54, "#ffd25a", "Có em lo hết!", wt=900), 960, 1010 + S(t, .8, 4), ease((t - .5) / .3))
# Tiệc hoa và bánh
def blinds(): return defs([(0, "#c3c7d2"), (1, "#a9aeba")]) + rc(0, 0, W, 560, "url(#g0)", 0, None) + "".join(rc(x, 0, 26, 560, "#9adcdc", 0, None) for x in (300, 760, 1240, 1700)) + rc(0, 560, W, 260, "#f6f2ec", 0, None) + rc(0, 800, W, 300, "#c98f5a", 0, None) + "".join(rc(0, y, W, 5, "#a97342", 0, None) for y in (860, 930, 1010))
def cake(x, y, k, cream="#fffaf0", fruit="#e0404a", n=6): return g(el(0, 22, 128, 18, "#e6ecef") + rc(-104, -62, 208, 82, cream, 12) + pt("M-104,-40 q17,26 34,0 q17,30 35,0 q17,24 35,0 q17,30 35,0 q17,24 34,0 q17,28 35,0", "none", "#f0b03f", 9) + "".join(el(-84 + i * 34, -72, 15, 16, fruit if i % 2 == 0 else "#f29a3a") for i in range(n)) + "".join(rc(-54 + i * 50, -122, 8, 38, "#7cc0e6", 2, O, 3) + el(-50 + i * 50, -132, 7, 11, "#ffcf4a", O, 2) for i in range(3)), x, y, k)
def basket(x, y, k, seed, cols):
    R = random.Random(seed); s = pt("M-84,0 H84 L62,130 H-62 Z", "#d9ac6a") + "".join(pt(f"M{-80+i*3},{20+i*24} H{80-i*3}", "none", "#a97a3c", 4) for i in range(5)) + "".join(pt(f"M0,0 Q{a*.6},{b*.7} {a},{b}", "none", "#4f8f4c", 9) for a, b in [(-130, -130), (-80, -190), (80, -190), (130, -130), (0, -210)])
    for _ in range(34): s += flower(R.uniform(-118, 118), R.uniform(-150, 6), R.uniform(24, 42), R.choice(cols), rot=R.uniform(0, 70))
    return g(s, x, y, k)
def b_party(): return blinds()
def f_party(t, u):
    L = [(dict(hair="bob", hc="#241f1f", top="#8a2f7a", sleeve="short", pants="#2f2f38", skin="#f8d3b0"), "smile"), (LS(hair="bun", hc="#241f1f", skin="#f8d3b0"), "happy"), (LS(hair="bob", hc="#3a2a26", glasses=True, skin="#f3c79f"), "happy"), (LS(hair="short", hc="#241f1f", skin="#efc096"), "happy"), (LS(hair="pony", hc="#241f1f", skin="#f8d3b0"), "happy"), (dict(hair="short", hc="#241f1f", top="#f4937c", collar="#ffb3a0", sleeve="short", pants="#4a4a55", skin="#efc096"), "happy"), (dict(hair="short", hc="#241f1f", top="#eef2f6", stripes="#cfd9e6", glasses=True, pants="#46587c", skin="#efc096"), "smile")]
    s = "".join(P(w, 180 + i * 260, 985 - 10 * abs(S(t + i * .15, .8)), 1.5, mood=m, arms=((-96, -300 + S(t + i * .2, 1.6, 14)), (60, -112)) if i == 0 else ((-60, -112), (72, -210) if i == 6 else (60, -112)), blink=bl(t, i * .3)) for i, (w, m) in enumerate(L))
    s += basket(570, 780, 1.25, 51, ["#c3a0dc", "#e58ac0", "#f3c0d0", "#d14fb0", "#fffaf0"]) + cake(1090, 800, 1.35) + heart(1845, 640 - 30 * (t % 1.2), .55, "#f0707e")
    return s + g(T(0, 0, 76, "#c93f8a", "CHÚC MỪNG!", "#fffaf0", 20, wt=900), 960, 170, 1 + .03 * S(t, 1.6)) + petals(t, 51, 14)
# Bánh dâu ở pantry
def b_pan(): return defs([(0, "#f4f6f6"), (1, "#dfe6e6")]) + rc(0, 0, W, 800, "url(#g0)", 0, None) + rc(780, 90, 1140, 470, "#2f3550", 0, None) + rc(810, 120, 420, 420, "#bfe6f0", 0, None) + rc(1262, 120, 640, 420, "#e6f3f4", 0, None) + "".join(rc(820 + i * 72, 540 - h, 60, h, "#a9c4d4", 0, None) for i, h in enumerate([90, 150, 70, 190, 120, 0, 160, 90, 210, 130, 80, 170, 110, 140, 90])) + rc(0, 800, W, 290, "#b98a62", 0, None)
def f_pan(t, u):
    s = rc(1180, 720, 760, 40, "#f4f0ea", 6) + rc(1200, 760, 740, 250, "#a9794f", 4) + g(el(0, -50, 52, 46, "#ffffff") + pt("M48,-60 l40,-26 M-50,-66 q-34,20 0,46", "none", O, 8), 1690, 720, 1.1) + "".join(el(1530 + i * 34, 700 - (i % 2) * 16, 19, 20, "#e0404a") for i in range(4)) + g(rc(-52, -150, 104, 150, "#7cc4ea", 26) + rc(-22, -178, 44, 30, "#3f86c0", 6), 120, 985, 1.3)
    s += P(dict(hair="quiff", hc="#241f1f", top="#b9c3dc", collar="#d5dcee", glasses=True, pants="#2f2f38"), 430, 1000, 1.75, mood="happy", look=.3, arms=((-60, -112), (50, -196))) + heart(430 + 50 * 1.75, 1000 - 240 * 1.75 - 14 * abs(S(t, 1)), .55, "#f0707e")
    s += P(dict(hair="bun", hc="#241f1f", top="#5a5c60", glasses=True, pants="#b49a80", skirt="#b49a80", skin="#f8d3b0"), 800, 1000, 1.65, mood="smile", arms=((-52, -140), (52, -140)), blink=bl(t)) + cake(800, 775, 1.15, "#fffaf0", "#e0404a")
    return s + P(dict(hair="short", hc="#241f1f", top="#f8cdd4", collar="#ffe3e6", pants="#4a4a55", skin="#efc096"), 1150, 1000, 1.65, mood="happy") + P(dict(hair="short", hc="#1f1b1c", top="#f3ead2", stripes="#7a746a", pants="#5a5a62", skin="#f3c9a2") | dict(stripes=None), 1480, 1010, 1.8, mood="smile", look=-.4, blink=bl(t, .8)) + "".join(pt(f"M{1480-92},{1010-330-i*0+(i*42)} h184", "none", "#7a746a", 5) for i in range(4))
# Tiệc cua
def crab(x, y, k, t, i=0):
    a = S(t + i * .3, 1.6, 16); s = el(0, 34, 150, 26, "#fffaf0") + "".join(pt(f"M{sx*50},{10+j*8} q{sx*36},-16 {sx*62},{14+j*6}", "none", O, 14) + pt(f"M{sx*50},{10+j*8} q{sx*36},-16 {sx*62},{14+j*6}", "none", "#e8663c", 7) for sx in (-1, 1) for j in range(3))
    s += "".join(f'<g transform="translate({sx*62},-10) rotate({sx*(20+a):.1f})">' + limb([(0, 0), (sx * 22, -44)], 14, "#e8663c") + pt(f"M{sx*22},-44 q{-30},-34 {-4},-62 q4,24 14,26 q12,-6 16,-26 q26,30 -26,62 Z", "#f07a48") + "</g>" for sx in (-1, 1))
    return g(s + el(0, 0, 74, 44, "#e8663c") + el(-22, -46, 9, 10, "#fff") + el(22, -46, 9, 10, "#fff") + el(-20, -45, 4, 5, "#3a241b", None) + el(24, -45, 4, 5, "#3a241b", None) + pt("M-16,4 Q0,18 16,4", "none", O, 5), x, y, k)
def b_crab(): return defs([(0, "#4a4656"), (1, "#8f8590")]) + rc(0, 0, W, 760, "url(#g0)", 0, None) + F("M0,150 Q400,40 900,150 T1920,60 V110 Q1500,240 900,200 T0,210Z", "#fff0c0") + rc(180, 280, 1560, 330, "#d9d2c4", 0, None) + F("M560,610 V440 Q560,330 700,330 H1240 Q1380,330 1380,440 V610 Z", "#6fb3cc") + "".join(F(f"M{200+i*110},290 q50,80 0,160 t0,150 l20,0 q50,-80 0,-160 t0,-150Z", "#bdb4a4", .8) for i in range(3)) + rc(0, 760, W, 330, "#4a3b3c", 0, None)
def f_crab(t, u):
    s = "".join(P(w, x, 1070, 1.75, legs=False, mood=m, look=l, arms=((-70, -190 + S(t + i * .2, 1.6, 10)), (70, -190 - S(t + i * .2, 1.6, 10))), scarf=None) for i, (w, x, m, l) in enumerate([(dict(hair="short", hc="#1f1b1c", top="#2f2d38", collar="#e6ecf6", glasses=True), 250, "happy", .3), (dict(hair="bun", hc="#241f1f", top="#f3d2c0", dots="#e58a7a", sleeve="short", skin="#f8d3b0"), 610, "happy", .2), (SONW | dict(badge=False), 970, "happy", 0), (dict(hair="short", hc="#241f1f", top="#d9c09a", collar="#eadabb", sleeve="short", glasses=True), 1320, "smile", -.2), (dict(hair="bun", hc="#241f1f", top="#dfe6f3", dots="#8fa6d6", sleeve="short", skin="#f8d3b0"), 1670, "happy", -.3)]))
    s += rc(-10, 880, 1940, 220, "#2a2c3a", 20) + "".join(crab(x, y, k, t, i) for i, (x, y, k) in enumerate([(300, 940, 1.15), (790, 960, 1.35), (1290, 950, 1.25), (1700, 940, 1.05)])) + "".join(g(pt("M-24,-90 H24 L18,-30 Q0,-16 -18,-30 Z", "#cfeaf2") + pt("M0,-20 V6 M-20,8 H20", "none", O, 6), x, 960, 1) for x in (540, 1045, 1500))
    return s + bubble(1180, 150, 420, 100, 1010, 400, ["Zô zô zô!"], 56, ease((t - .5) / .25))
# Đường làng
def b_vil(): return defs([(0, "#c9d6dc"), (1, "#f4ead0")]) + sky(1080) + cloud(400, 160, 1.5) + cloud(1280, 110, 1.4) + bush(61, 0, 800, 470, 80, GR, 60) + bush(62, 1100, W, 440, 110, GR, 70) + F("M300,560 L430,450 L560,560 V640 H300Z", "#c9573d") + rc(320, 560, 220, 110, "#f3d489", 0, None) + F("M1340,460 L1560,330 L1800,460Z", "#5a6078") + rc(1380, 460, 380, 150, "#e9e4da", 0, None) + F("M860,600 H1000 L1760,1080 H240 Z", "#dcc49a") + F("M1000,600 H1920 V1080 H1760Z", "#7fb550") + F("M0,640 L860,600 L240,1080 H0Z", "#8fbf59") + F("M0,240 H130 V860 L0,900Z", "#e9d6ac")
def f_vil(t, u):
    def palm(x, y, k): return g(pt("M-10,0 Q8,-160 0,-300 H18 Q30,-150 14,0 Z", "#9a7a56") + "".join(pt(f"M8,-300 Q{8+math.cos(a)*80:.0f},{-300-math.sin(a)*90-40:.0f} {8+math.cos(a)*160:.0f},{-300-math.sin(a)*90+30:.0f} Q{8+math.cos(a)*70:.0f},{-300-math.sin(a)*50:.0f} 8,-292 Z", "#5f9c46") for a in (-.2, .4, 1.0, 1.7, 2.3, 2.9, 3.4)), x, y, k, S(t + x, .3, 1.5))
    s = palm(1300, 690, 1.0) + palm(1480, 720, 1.2) + limb([(1150, 640), (1150, 250)], 10, "#8d8f98") + pt("M1150,270 l-70,-34 v64 Z M1150,300 l72,-30 v64 Z", "#cfd4d8") + gate_fence(1320, 1930, 800, 1.0) + "".join(flower(1330 + i * 60, 690 + (i % 3) * 16, 20, ["#f48fa9", "#7cc0e6", "#fffaf0"][i % 3]) for i in range(10))
    s += "".join(g(limb([(16, 0), (16, -52), (36, -40)], 4, "#6a3fa0", "#6a3fa0") + el(4, 2, 14, 11, "#6a3fa0", None), 1010 + i * 250 + 14 * S(t + i, .6), 200 - i * 40 + S(t + i * .4, 1, 9)) for i in range(2))
    mx = 1000 - 10 * t; s += g(wheel(-26, 0, 24, t * 12) + wheel(40, 0, 24, t * 12) + pt("M-30,-20 Q0,-54 46,-26 Z", "#3f86c0") + person(6, -10, .42, **{**JER, "stripes": None, "top": "#3f86c0", "legs": False, "cap": "#d13a3a", "mode": "back"}), mx, 690 - t * 6, 1)
    L = [(BIG | dict(shorts=None, pants="#2f2f38", top="#3a3a42"), 250), (LS(hair="spike", hc="#241f1f"), 520), (BALD | dict(top="#7cc0e6", shorts=None, pants="#8a8a62"), 790), (SONW | dict(badge=False, trim=None), 1060), (TANK | dict(sleeve="long", top="#3c3f4c", shorts=None), 1330)]
    for i, (w, x) in enumerate(L): s += P(w, x + (960 - x) * .1 * u, 1070 - 24 * u - (i % 2) * 40, 1.45, mode="back", walk=t * 8 + i * 1.3, arms=((-60, -112), (100, -300 + S(t, 1.6, 10))) if i == 3 else ((-60 + S(t * 1.27 + i * .2, 1, 10), -112), (60 + S(t * 1.27 + i * .2, 1, 10), -112)))
    return s
# Bên cửa sổ, tàu chạy ngang
def b_win(): return defs([(0, "#e9d2ae"), (1, "#c99f74")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + rc(620, 110, 1160, 640, "#26356a", 0, None) + rc(620, 430, 1160, 320, "#5a4f86", 0, None) + glow(1500, 250, 260, "#fff3c0", 1) + rc(620, 600, 1160, 150, "#3d4a5a", 0, None) + "".join(rc(640 + i * 92, 600 - h, 74, h, "#1d2852", 0, None) + "".join(rc(652 + i * 92 + (j % 2) * 26, 612 - h + (j // 2) * 40, 16, 20, "#ffd97a", 0, None) for j in range(max(0, h // 40 * 2 - 2))) for i, h in enumerate([120, 200, 90, 240, 160, 110, 210, 140, 250, 100, 180, 130]))
def f_win(t, u):
    s = f'<clipPath id="wn"><rect x="620" y="110" width="1160" height="640"/></clipPath><g clip-path="url(#wn)">' + g(train(0, 0, 1.0, t * 16, 5), 900 + t * 900, 735) + "</g>" + rc(620, 110, 1160, 640, "none", 6, O, 30) + rc(620, 110, 1160, 640, "none", 6, "#f6e7c6", 18) + pt("M1200,110 V750", "none", O, 26) + pt("M1200,110 V750", "none", "#f6e7c6", 14) + rc(580, 752, 1240, 40, "#f6e7c6", 6)
    s += pt("M560,60 H700 Q720,420 600,800 H520 Z M1840,60 H1720 Q1700,420 1800,800 H1880 Z", "#b9566a") + plant(1600, 756, .8) + goat(1420, 754, .85)
    return s + P(SON, 420, 1330, 2.6, legs=False, look=.95, mood="smile" if u < .5 else "tender", tilt=4, arms=((-50, -118), (96, -186)), blink=bl(t, .7))
# Tin nhắn của mẹ
def b_ph(): return defs([(0, "#3a3468"), (1, "#8a5a8a")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(960, 540, 760, "#ffcf8a", .8)
def f_ph(t, u):
    s = g(rc(-250, -470, 500, 940, "#2d2730", 60, O, 8) + rc(-222, -420, 444, 840, "#fff4e2", 34, O, 4), 960, 600, 1, -3 + S(t, .25, 1))
    ins = house(0, 40, .44) + P(MOM, -76, 100, .66, mood="happy", arms=((-96, -296 + S(t, 1.6, 14)), (60, -112))) + P(DAD, 66, 100, .7, mood="happy", arms=((-60, -112), (96, -296 - S(t, 1.6, 14))))
    scr = rc(-204, -400, 408, 330, "#bfe3e8", 24, O, 4) + g(ins, 0, -190, 1.0) + el(0, -16, 0, 0, "#fff", None)
    k = lambda a: ease((t - a) / .3)
    scr += g(rc(-196, -44, 320, 118, "#ffffff", 28, O, 4) + T(-36, 6, 34, "#4a2a1a", "Tết này con có", wt=700) + T(-36, 50, 34, "#4a2a1a", "về không?", wt=700), 0, 0, max(k(.6), .001)) + g(rc(-100, 100, 300, 76, "#8a6fd0", 28, O, 4) + T(50, 150, 34, "#fff", "Con về chứ mẹ!", wt=700), 0, 0, max(k(2.2), .001)) + g(rc(-196, 200, 220, 86, "#ffffff", 28, O, 4) + heart(-120, 240, .5) + heart(-52, 240, .5), 0, 0, max(k(3.3), .001))
    s += g(T(0, -424 + 14, 0.1, "#4a2a1a", "") + scr + T(0, 380, 30, "#a07a5a", "Mẹ", wt=700), 960, 600, 1, -3 + S(t, .25, 1))
    pass
    s += P(SON, 380, 1400, 2.5, legs=False, look=.9, mood="smile" if t < 2.2 else "happy", arms=((-60, -112), (60, -112)), blink=bl(t))
    return s + "".join(heart(1350 + (i * 97) % 440, 900 - ((t - 3.3) * 210 + i * 90) % 800, .5 + .12 * (i % 3), ["#f0707e", "#ffb0a0"][i % 2]) for i in range(8 if t > 3.3 else 0)) + petals(t, 47, 12)


# ===== Thiên nhiên và con người Việt Nam =====
FARM = [dict(hair="short", hc="#2b2422", top="#8a5a3c", pants="#4b4440", non=True, skin="#dfa878"), dict(hair="long", hc="#2f2422", top="#4f9a8a", pants="#3a3440", non=True, skin="#efc096"), dict(hair="bun", hc="#4a4240", top="#c98a3c", pants="#3a3440", non=True, skin="#e8b68b"), dict(hair="short", hc="#2b2422", top="#46669a", shorts="#5a5048", non=True, skin="#d99f70")]
HM = [dict(hair="bun", hc="#241f1f", top="#2f3f7a", dots="#f59ab0", dress=-40, sleeve="long", skin="#efc096", scarf="#e0508a"), dict(hair="long", hc="#241f1f", top="#c93f5a", dots="#f6d36b", dress=-40, skin="#efc096", scarf="#3f9ab0"), dict(hair="short", hc="#241f1f", top="#2a2a3a", collar="#e0508a", pants="#2a2a3a", cap="#2a2a3a", skin="#e8b68b")]
def buffalo(x, y, k, t, flip=False):
    c = "#6b6870"; a = S(t, .8, 8)
    s = "".join(limb([(i, -70), (i + q * a, -8)], 24, c) for i, q in ((-70, 1), (-40, -1), (52, 1), (80, -1))) + pt(f"M-108,-110 q-26,30 {-18+a:.0f},70", "none", O, 9)
    s += pt("M-112,-120 Q-100,-176 0,-170 Q96,-176 112,-126 Q116,-60 80,-52 H-84 Q-120,-60 -112,-120 Z", c)
    hx, hy = 150, -128; hd = pt("M128,-168 Q60,-176 40,-236 Q30,-262 52,-262 Q74,-206 140,-196 Z M172,-168 Q240,-176 260,-236 Q270,-262 248,-262 Q226,-206 160,-196 Z", "#3a3438") + pt("M112,-150 q-40,-8 -46,14 q28,14 52,2 Z M188,-150 q40,-8 46,14 q-28,14 -52,2 Z", "#7a7780") + pt("M108,-160 Q150,-190 192,-160 Q190,-110 180,-84 Q150,-58 120,-84 Q110,-110 108,-160 Z", "#7a7780") + el(150, -84, 34, 24, "#a39aa0") + el(139, -86, 5, 7, "#4a4448", None) + el(161, -86, 5, 7, "#4a4448", None) + el(131, -136, 6, 8, "#1f1a1c", None) + el(169, -136, 6, 8, "#1f1a1c", None) + el(133, -139, 2, 2.5, "#fff", None) + el(171, -139, 2, 2.5, "#fff", None)
    return g(s + hd, x, y, k, 0, flip)
def stork(x, y, k, t):
    w = S(t, 1.6, 46); return g(pt("M-60,6 L-120,14 M-60,10 L-116,24", "none", O, 5) + el(0, 0, 62, 20, "#fffaf0", O, 4) + pt("M50,-6 Q84,-22 96,-8", "none", O, 16) + pt("M50,-6 Q84,-22 96,-8", "none", "#fffaf0", 9) + pt("M96,-8 L138,0", "none", "#e8903c", 8) + pt(f"M-26,-8 Q-10,{-40-w:.0f} -56,{-70-w:.0f} Q30,{-56-w:.0f} 30,-8 Z", "#fffaf0", O, 4) + pt(f"M-56,{-70-w:.0f} l26,14", "none", "#3a3438", 7), x, y, k)
def bikeman(x, y, k, t, who, load=None):
    s = wheel(-62, -40, 40, t * 6) + wheel(72, -40, 40, t * 6) + pt("M-62,-40 L-14,-104 L52,-104 L72,-40 M-14,-104 L4,-40 L-62,-40 M52,-104 L48,-134 L74,-140", "none", O, 9)
    if load: s += rc(-122, -132, 88, 46, "#d9ac6a", 6) + "".join(flower(-116 + i * 19, -146 - (i % 2) * 22, 19, ["#f7a8bb", "#f6c94f", "#fffaf0", "#e0508a"][i % 4]) for i in range(5))
    return g(s + person(-6, -18, .78, **{**who, "legs": False, "look": .7, "arms": ((44, -158), (70, -158))}) + limb([(-8, -104), (24, -66), (4, -30 + 10 * math.sin(t * 6))], 19, who.get("pants") or who.get("shorts")), x, y, k)
def pine(x, y, k): return g(rc(-9, -40, 18, 40, "#6b4a3a", 0) + "".join(pt(f"M{-84+i*17},{-36-i*58} L0,{-150-i*58} L{84-i*17},{-36-i*58} Z", ["#2f5a4c", "#3a6b55", "#46795c"][i]) for i in range(3)), x, y, k)
def star(x, y, r, c="#fff4c4"): return pt("M0,-1 L.24,-.3 L1,0 L.24,.3 L0,1 L-.24,.3 L-1,0 L-.24,-.3 Z", c, None, 0, f'transform="translate({x:.0f},{y:.0f}) scale({r:.1f})"')
def stars(t, n, h, seed=1):
    R = random.Random(seed); return "".join(star(R.uniform(0, W), R.uniform(0, h), R.uniform(4, 13) * (.7 + .4 * abs(S(t + i * .3, .4)))) for i in range(n))
def beat(t, i=0): return abs(math.sin((t / .625 + i * .5) * math.pi))
def confetti(t, n=44, seed=9):
    R = random.Random(seed); return "".join(g(rc(-8, -5, 16, 10, R.choice(["#d8343f", "#5a8fc7", "#6faa5a", "#ffc65c", "#b48ad0", "#fffaf0"]), 2, None), R.uniform(0, W), (R.uniform(0, H) + t * R.uniform(130, 270)) % H, 1.25, t * 210 + i * 40) for i in range(n))
NIGHT = [(0, "#16224f"), (.6, "#3a3f82"), (1, "#7a5a94")]
def scene_title(x, y, txt, c="#c93328", sz=70, t=9): return g(T(0, 0, sz, c, txt, "#fffaf0", 18, wt=900), x, y, .7 + .3 * ease(t / .3))
def clean(d, **k): return {**{a: b for a, b in d.items() if a not in ("stripes",)}, **k}

# Thác nước
def b_fall(): return defs(SKY) + sky(500) + cloud(330, 120, 1.2) + cloud(1560, 140, 1.3) + F("M0,220 Q300,120 620,230 L700,820 H0 Z", "#5f8a5a") + F("M1920,200 Q1620,110 1290,230 L1210,820 H1920 Z", "#578456") + bush(71, 0, 640, 230, 70, GR, 40) + bush(72, 1280, 1920, 220, 70, GR, 40) + bush(73, 0, 560, 560, 120, GR, 40) + bush(74, 1360, 1920, 560, 120, GR, 40) + F("M640,210 H1270 L1230,840 H690 Z", "#d9f1f4") + "".join(F(f"M{660+i*56},212 q{(-1)**i*14},300 {(-1)**i*8},620 h22 q{(-1)**i*10},-320 -4,-620Z", ["#a9dbe4", "#ffffff"][i % 2]) for i in range(11)) + F("M0,800 Q960,740 1920,800 V1080 H0Z", "#5fb7c4") + F("M0,960 Q960,900 1920,960 V1080 H0Z", "#46a0b4") + "".join(el(x, y, 120, 46, "#8b8478", None) for x, y in [(120, 850), (1780, 860), (640, 850), (1290, 850)])
def f_fall(t, u):
    s = "".join(rc(670 + (i * 97) % 560, 220 + (i * 131 + t * 900) % 580, 9, 70, "#ffffff", 4, None, 0, 'opacity=".75"') for i in range(26)) + "".join(puff(720 + i * 100, 820 + 10 * S(t + i * .2, 1.2), 46, .75) for i in range(6))
    s += "".join(pt(f"M{420+i*16},640 A{540-i*16},{540-i*16} 0 0 1 {1500-i*16},640", "none", c, 15, 'opacity=".45"') for i, c in enumerate(["#e0504a", "#f2a03c", "#f6e05a", "#6fbf5a", "#5a9fd8", "#8a6fd0"]))
    for i, (w, x) in enumerate([(TRIP, 600), (WHT, 960), (BIG, 1320)]): s += P(w, x, 1020 - 26 * beat(t, i), 1.12, mood="happy", arms=((-108, -300 + S(t + i * .2, 1.6, 14)), (108, -300 - S(t + i * .2, 1.6, 14))), shadow=False) + el(x, 1022, 110, 18, "#dff4f6", None, 0, 'opacity=".85"')
    return s + "".join(drop_w(700 + (i * 71) % 560, 960 - (t * 420 + i * 53) % 260) for i in range(14))
def drop_w(x, y): return el(x, y, 8, 11, "#e6f8fb", "#5fb7c4", 2)
# Chợ nổi miền Tây
def b_river(): return defs([(0, "#ffcf8f"), (.6, "#ffe9bd"), (1, "#cfe6d0")], [(0, "#c9b27a"), (1, "#8f9a62")]) + sky(520) + glow(960, 330, 460, "#fff6cf", 1) + bush(75, 0, W, 470, 60, GR, 90) + rc(0, 510, W, 580, "url(#g1)", 0, None) + "".join(rc(x, 360, 210, 120, c, 0, None) + F(f"M{x-24},364 L{x+105},290 L{x+234},364Z", "#a9674a") + "".join(rc(x + 16 + j * 58, 480, 10, 60, "#7a5a40", 0, None) for j in range(4)) for x, c in [(120, "#d9b37a"), (420, "#a9c4b0"), (1330, "#e0c48a"), (1620, "#c9a08a")]) + "".join(el(x, y, 100, 6, "#fff2c9", None, 0, 'opacity=".6"') for x, y in [(200, 620), (700, 580), (1200, 640), (1700, 600), (500, 800), (1500, 960), (900, 1000), (200, 1010)])
def sampan(x, y, k, t, ph, inner, c="#8a5a3c"): return g(inner + pt("M-270,-46 Q0,24 270,-46 Q236,46 150,52 H-150 Q-236,46 -270,-46 Z", c) + pt("M-262,-36 Q0,34 262,-36", "none", "#e8c07a", 6), x, y + S(t + ph, .5, 6), k, S(t + ph, .5, 1.4))
def fruits(x, cols, n=9): return "".join(el(x + (i % 5) * 30 + (i // 5) * 14, -34 - (i // 5) * 24, 18, 18, cols[i % len(cols)]) for i in range(n))
def f_river(t, u):
    s = sampan(420 + t * 14, 690, .8, t, 0, P(FARM[1], -130, 84, .95, legs=False, arms=((-60, -112), (90, -190))) + fruits(-20, ["#f2a03c", "#e0504a"])) + sampan(1500 - t * 14, 700, .8, t, .4, P(FARM[2], 130, 84, .95, legs=False, mood="happy", arms=((-90, -190), (60, -112))) + fruits(-170, ["#7fbf5a", "#f6d36b"]), "#5a7a8a")
    s += sampan(960 - t * 22, 940, 1.35, t, .7, P(FARM[3], -170, 84, 1.0, legs=False, mood="happy", arms=((-30, -140), (60, -150))) + limb([(-210, -215), (-90, 80)], 9, "#a9794f") + P(TRIP, 60, 84, 1.05, legs=False, mood="happy", arms=((-36, -160), (36, -160))) + g(el(0, 0, 38, 36, "#6faa5a") + el(0, -22, 24, 9, "#fffaf0") + pt("M6,-24 l20,-46", "none", "#e0504a", 7), 60, -92) + P(CAPG, 185, 84, .95, legs=False, mood="happy", arms=((-60, -112), (96, -290 + S(t, 1.6, 14)))) + fruits(-90, ["#f59ab0", "#f6d36b", "#7fbf5a"], 6))
    return s + limb([(1760, 560), (1760, 330)], 8, "#a9794f") + el(1760, 330, 26, 22, "#f2a03c") + el(1790, 372, 22, 19, "#e0504a") + "".join(stork(200 + i * 180 + t * 60, 170 + (i % 2) * 40, .6, t + i * .2) for i in range(3))
# Cắm trại ngắm sao
def b_camp(): return defs(NIGHT) + sky(1080) + glow(960, 860, 620, "#ffb45c", .75) + F("M0,640 L280,430 L560,610 L880,400 L1240,620 L1560,450 L1920,620 V900 H0Z", "#2c3866") + F("M0,820 Q960,740 1920,820 V1080 H0Z", "#33503f") + F("M0,960 Q960,900 1920,950 V1080 H0Z", "#274234")
def f_camp(t, u):
    s = stars(t, 60, 560, 3) + pt(f"M{1500-u*700:.0f},{90+u*220:.0f} l150,-46", "none", "#fff4c4", 7) + "".join(pine(x, y, k) for x, y, k in [(80, 860, 1.4), (260, 830, 1.0), (1700, 840, 1.1), (1860, 880, 1.5)])
    s += g(pt("M-230,0 L0,-250 L230,0 Z", "#e08a3c") + pt("M-60,0 L0,-250 L60,0 Z", "#7a3a2a"), 520, 880, 1.0) + g(pt("M-230,0 L0,-250 L230,0 Z", "#4f8fb4") + pt("M-60,0 L0,-250 L60,0 Z", "#24465e"), 1440, 880, 1.0)
    fl = "".join(pt(f"M{-46+i*22},0 Q{-60+i*24},{-60-i%2*20} {-22+i*14+S(t+i*.17,3,9):.0f},{-120-(i%3)*34+S(t+i*.21,4,12):.0f} Q{10+i*16},{-50} {-20+i*24},0 Z", ["#f2703c", "#ffc65c", "#ffe9a0"][i % 3], None) for i in range(4))
    s += g(limb([(-70, 0), (70, -18)], 20, "#7a5a40") + limb([(-70, -18), (70, 0)], 20, "#7a5a40") + fl, 960, 960, 1.2)
    s += P(TANK, 640, 1010, 1.35, legs=False, mood="happy", look=.4, arms=((-20, -128), (74, -170 + S(t, 3.2, 8)))) + g(el(0, 0, 48, 40, "#c98a4a") + el(8, 0, 14, 14, "#5a3a24") + rc(40, -9, 130, 18, "#8a5a3c", 4), 636, 855, 1.0, -14) + P(NAVY, 800, 1020, 1.2, legs=False, mood="happy", look=.3, tilt=S(t, .8, 5)) + P(TRIP, 1130, 1020, 1.3, legs=False, mood="tender", look=-.4, tilt=-S(t, .8, 5)) + P(CAPG, 1310, 1010, 1.2, legs=False, mood="happy", look=-.4, arms=((-60, -112), (96, -290 + S(t, 1.6, 12)))) + F("M520,1030 H1430 V1080 H520 Z", "#274234", 0)
    return s
# Phố mưa
def b_rain(): return defs([(0, "#3a4a78"), (1, "#8a7a9c")]) + sky(760) + "".join(rc(x, y, 230, 780 - y, c, 0, None) + "".join(rc(x + 26 + (j % 3) * 66, y + 40 + (j // 3) * 96, 42, 56, "#ffd97a" if (i + j) % 3 else "#5a6288", 0, None) for j in range(12)) for i, (x, y, c) in enumerate([(0, 250, "#4a4a6e"), (240, 170, "#5a5078"), (480, 300, "#3f4468"), (1210, 270, "#4a4a6e"), (1450, 180, "#5a5078"), (1690, 290, "#3f4468")])) + glow(960, 560, 420, "#ffcf8a", .8) + rc(0, 780, W, 310, "#55587c", 0, None) + "".join(el(x, y, 120, 10, c, None, 0, 'opacity=".6"') for x, y, c in [(200, 860, "#ffd97a"), (700, 930, "#f59ab0"), (1300, 870, "#ffd97a"), (1700, 960, "#8fd0ec"), (960, 1020, "#ffd97a")])
def umbrella(x, y, k, c, rot=0): return g(pt("M0,0 V-190", "none", O, 11) + pt("M-150,-150 Q-140,-290 0,-300 Q140,-290 150,-150 Q112,-176 76,-150 Q38,-176 0,-150 Q-38,-176 -76,-150 Q-112,-176 -150,-150 Z", c) + pt("M-76,-150 Q-60,-260 0,-300 Q60,-260 76,-150", "none", O, 4), x, y, k, rot)
def f_rain(t, u):
    s = "".join(P(w, x + d * t * 50, 900, .95, walk=t * 7 + i, look=.6 * d, arms=((-60, -112), (34, -190))) + umbrella(x + d * t * 50 + 30, 716, .95, c) for i, (w, x, d, c) in enumerate([(BB, 330, 1, "#e0504a"), (LS(hair="spike", hc="#241f1f"), 1560, -1, "#5a8fc7"), (DV, 1330, -1, "#f2bd4a")]))
    s += bikeman(700 - t * 60, 960, .95, t, clean(FARM[2]), "flower")
    s += P(SON, 1010, 1040, 1.65, mood="smile", look=-.3, walk=t * 5, arms=((-60, -112), (34, -196)), shadow=False) + umbrella(1064, 730, 1.55, "#8a6fd0", 3)
    return s + "".join(pt(f"M{(i*151+t*120)%1960:.0f},{(i*97+t*1300)%1120-30:.0f} l-10,46", "none", "#d9ecf6", 4, 'opacity=".55"') for i in range(60))
# Cùng một vầng trăng
def b_moon(): return defs(NIGHT) + sky(1080) + glow(960, 300, 520, "#fff3c0", 1) + el(960, 300, 150, 150, "#fff6d2", None) + "".join(rc(x, y, 100, 1080 - y, "#1d2852", 0, None) + "".join(rc(x + 16 + (j % 2) * 40, y + 30 + (j // 2) * 70, 24, 32, "#ffd97a", 0, None) for j in range(8)) for x, y in [(0, 560), (110, 480), (220, 600), (330, 520), (700, 640)]) + F("M960,760 Q1300,640 1920,740 V1080 H960Z", "#2f4a44") + F("M960,900 Q1400,830 1920,900 V1080 H960Z", "#26403a") + rc(0, 930, 958, 160, "#4a4468", 0, None)
def f_moon(t, u):
    s = stars(t, 40, 480, 8) + rc(-10, 900, 950, 22, "#cfc4e0", 4) + "".join(rc(20 + i * 90, 922, 12, 170, "#cfc4e0", 0, O, 3) for i in range(11)) + rc(950, -10, 14, 1110, "#fffaf0", 0, None)
    s += P(SON, 520, 1240, 1.9, legs=False, look=.6, mood="tender" if u > .45 else "smile", tilt=5, arms=((-60, -112), (60, -112)))
    s += house(1660, 880, .62) + peachtree(1870, 900, .9, 77, S(t, .3)) + P(MOM, 1230, 1050, 1.35, look=-.6, mood="tender", tilt=-4, arms=((-34, -160), (34, -160))) + P(DAD, 1440, 1050, 1.4, look=-.6, mood="smile", arms=((-118, -200), (60, -112)))
    return s + heart(960, 640 - 30 * abs(S(t, .4)), .9 + .12 * beat(t), "#f0707e") + "".join(star(600 + i * 66, 690 - 60 * math.sin(i / 11 * math.pi), 7) for i in range(12))
# Đá bóng bãi biển
def b_foot(): return defs([(0, "#ff9e7a"), (.6, "#ffd59a"), (1, "#ffeec0")], [(0, "#4fa8b8"), (1, "#7fcfd0")]) + sky(520) + glow(1450, 380, 420, "#fff6cf", 1) + cloud(380, 140, 1.4, "#ffe3cf", "#f2b0a0") + rc(0, 470, W, 190, "url(#g1)", 0, None) + F("M0,640 Q500,610 960,650 T1920,630 V1080 H0Z", "#f0d79c") + F("M0,630 Q500,600 960,640 T1920,620 V648 Q1400,650 960,664 T0,654Z", "#fffaf0")
def f_foot(t, u):
    q = min(1, max(0, (t - .55) / .9)); bx = 700 + 830 * q; by = 900 - 420 * math.sin(q * math.pi) * 1.0 - 120 * q
    s = limb([(1500, 930), (1500, 560), (1890, 560), (1890, 930)], 14, "#fffaf0") + "".join(pt(f"M{1510+i*42},566 V926", "none", "#fffaf0", 3, 'opacity=".7"') for i in range(10)) + "".join(pt(f"M1504,{590+i*42} H1886", "none", "#fffaf0", 3, 'opacity=".7"') for i in range(8))
    s += P(TANK, 250, 960, 1.25, mood="happy", look=.6, walk=t * 9, arms=((-100, -290), (60, -112))) + P(JER, 560 + 40 * min(1, t), 990, 1.5, mood="happy" if t > .5 else "tense", look=.7, walk=(1.2 if t > .55 else t * 6), tilt=-8, arms=((-110, -250), (112, -230)))
    s += g(P(BALD, 0, 0, 1.35, mood="scared", arms=((-104, -320), (104, -320)), shadow=False), 1250 + 150 * ease(q * 1.3), 880 - 90 * math.sin(min(1, q * 1.2) * math.pi), 1, 66 * ease(q * 1.3)) + P(CAPG, 1090, 860, 1.05, mood="happy", arms=((-100, -300 + S(t, 3, 14)), (100, -300 - S(t, 3, 14))))
    s += g(el(0, 0, 40, 40, "#fffaf0") + pt("M0,-16 L15,-5 L9,13 L-9,13 L-15,-5 Z", "#2d2730") + pt("M0,-16 V-38 M15,-5 L36,-12 M9,13 L22,33 M-9,13 L-22,33 M-15,-5 L-36,-12", "none", "#2d2730", 4), bx, by, 1.1, t * 420)
    return s + (scene_title(960, 190, "VÀOOO!", "#d8343f", 130, t - 1.45) if t > 1.45 else "")
# Thuyền thúng
def b_fish(): return defs([(0, "#f7a07e"), (.55, "#ffd79a"), (1, "#fff0c4")], [(0, "#7fc4c4"), (1, "#2f8fa3")]) + sky(560) + glow(960, 500, 520, "#fff6cf", 1) + el(960, 520, 90, 90, "#fff8dc", None) + F("M0,540 Q200,440 420,540 Z M1500,540 Q1700,420 1920,520 V560 H1500Z", "#7f86ab") + rc(0, 535, W, 560, "url(#g1)", 0, None) + "".join(el(R0.uniform(0, W), R0.uniform(570, 1070), R0.uniform(30, 90), 5, c, None, 0, 'opacity=".7"') for R0 in [random.Random(83)] for c in ["#fff1c4", "#d9f3e6", "#5fb3bb"] * 24)
def f_fish(t, u):
    def bask(x, y, k, inner, ph, rot=0): return g(el(0, -40, 150, 28, "#6b4a30") + inner + pt("M-150,-40 Q-140,60 0,64 Q140,60 150,-40 Q0,0 -150,-40 Z", "#a9794f") + el(0, -40, 150, 26, "none") + "".join(pt(f"M{-120+i*40},{-18+abs(3-i)*-4} l24,60", "none", O, 3, 'opacity=".5"') for i in range(7)), x, y + S(t + ph, .6, 8), k, rot + S(t + ph, .6, 3))
    net = "".join(pt(f"M560,640 Q{760+i*30},{430-i*10+S(t,.8,20):.0f} {980+i*16},{640+i*24}", "none", "#fffaf0", 4, 'opacity=".85"') for i in range(8)) + "".join(pt(f"M{640+j*52},{590-j*22+j*j*5} l{26+j*6},{70+j*8}", "none", "#fffaf0", 3, 'opacity=".7"') for j in range(7))
    s = bask(1660, 660, .75, P(FARM[2], 0, 40, 1.0, legs=False, mood="happy"), .3) + bask(430, 760, 1.25, P(FARM[3], 0, 40, 1.05, legs=False, mood="happy", look=.6, arms=((60, -190), (112, -210))), 0) + net
    a = 26 * math.sin(t * 5); s += bask(1290, 900, 1.45, P(SON, 0, 40, 1.05, legs=False, mood="scared", tilt=a * .6, arms=((-112, -270), (112, -270))), .6, a * .5) + "".join(pt(f"M{1290-250-i*40},{900+i*18} q250,{90+i*20} {500+i*80},0", "none", "#fffaf0", 7, 'opacity=".7"') for i in range(3)) + g("".join(star(140 * math.cos(t * 5 + i * 1.57), 26 * math.sin(t * 5 + i * 1.57), 18, "#ffd25a") for i in range(4)), 1290, 420)
    return s + "".join(stork(300 + i * 200 + t * 60, 200 + (i % 2) * 60, .6, t + i * .3) for i in range(4))
# Chợ vùng cao, hoa tam giác mạch
def b_high():
    R = random.Random(84); s = defs(SKY) + sky(560) + cloud(320, 130, 1.2) + F("M0,480 L200,180 L330,360 L520,120 L720,400 L900,200 L1100,420 L1340,140 L1560,400 L1740,220 L1920,430 V760 H0Z", "#6d8fa8") + F("M0,620 Q400,500 900,600 T1920,560 V800 H0Z", "#8a9f6a") + F("M0,690 Q500,620 1000,690 T1920,660 V1080 H0Z", "#d58ab0")
    return s + "".join(el(R.uniform(0, W), y, 14 + (y - 690) / 26, 9 + (y - 690) / 40, R.choice(["#f5b4d0", "#fbd6e4", "#c9709c", "#e79ac0"]), None) for _ in range(260) for y in [R.uniform(690, 900)]) + F("M0,900 Q900,850 1920,900 V1080 H0Z", "#c9a67a")
def horse(x, y, k, t): return g("".join(limb([(i, -90), (i + S(t + i, .8, 5), -6)], 20, "#a9693c") for i in (-74, -46, 40, 66)) + pt("M-100,-140 Q-90,-190 0,-180 H70 Q100,-250 126,-290 Q170,-280 196,-232 Q190,-206 164,-214 Q140,-216 116,-140 Q110,-76 60,-78 H-70 Q-108,-80 -100,-140 Z", "#b9774a") + pt("M60,-184 Q92,-262 118,-300 Q132,-262 104,-190 Z M-98,-140 Q-150,-120 -132,-50 Q-108,-80 -92,-104 Z", "#4a3024") + el(158, -252, 5, 7, "#1f1a1c", None) + rc(-50, -196, 84, 50, "#d8485a", 10), x, y, k)
def f_high(t, u):
    s = P(HM[2], 1560, 980, 1.25, mood="happy", look=-.4, arms=((-60, -112), (70, -190))) + horse(1640, 1000, 1.15, t) + g(rc(-190, -20, 380, 20, "#a9794f", 4) + rc(-170, 0, 16, 110, "#8a5a3c", 0) + rc(154, 0, 16, 110, "#8a5a3c", 0) + pt("M-220,-250 H220 L180,-320 H-180 Z", "#d8485a") + limb([(-190, -20), (-190, -250)], 9, "#8a5a3c") + limb([(190, -20), (190, -250)], 9, "#8a5a3c") + "".join(rc(-160 + i * 70, -76, 56, 56, ["#5a8fc7", "#f2bd4a", "#6faa5a", "#e0508a", "#b48ad0"][i], 6) for i in range(5)), 420, 900, 1.25)
    s += P(HM[0], 400, 1000, 1.25, mood="happy", look=.4, arms=((-60, -112), (92, -200)), blink=bl(t)) if False else P(HM[0], 230, 1010, 1.4, mood="happy", look=.4)
    s += P(NAVY, 800, 1010, 1.45, mood="happy", look=-.4, arms=((-100, -210 + S(t, 1.2, 6)), (60, -112))) + P(HM[1], 1060, 1020, 1.4, mood="happy", arms=((-96, -290 + S(t, 1.6, 12)), (60, -112))) + P(TRIP, 1300, 1015, 1.45, mood="happy", look=.4, arms=((-60, -112), (110, -190)))
    return s + petals(t, 84, 10)
# Mùa gặt
def b_harv(): return defs([(0, "#8fc4d8"), (.7, "#ffe6b0"), (1, "#ffd58a")]) + sky(560) + cloud(420, 130, 1.4) + cloud(1450, 170, 1.2) + F("M0,540 Q300,400 700,510 T1500,470 T1920,520 V640 H0Z", "#7fa890") + bush(85, 0, W, 560, 40, GR, 70) + F("M0,590 H1920 V1080 H0Z", "#e8b93f") + "".join(F(f"M{(i*83)%1940},{620+(i*47)%440} q6,-40 -8,-66 q18,20 16,66 Z", ["#f6d35a", "#cf9a2c", "#ffe58a"][i % 3]) for i in range(260)) + F("M700,590 H760 L1240,1080 H620 Z", "#c9a05a")
def f_harv(t, u):
    s = "".join(stork(260 + i * 210 + t * 70, 210 + (i % 3) * 60, .75, t + i * .25) for i in range(5)) + bikeman(720 + t * 26, 720, .5, t, FARM[1])
    s += buffalo(1430, 960, 1.6, t) + P(BIG, 1420, 800, 1.15, legs=False, mood="happy", arms=((-104, -290 + S(t, 1.6, 14)), (96, -210)))
    for i, (w, x, y, k) in enumerate([(FARM[0], 250, 1000, 1.35), (FARM[2], 520, 1020, 1.3), (TRIP | dict(non=True), 860, 1030, 1.4)]): s += P(w, x, y, k, mood="happy", tilt=6, look=.4, arms=((-40, -120 + 12 * beat(t, i)), (92, -150 - 24 * beat(t, i)))) + g("".join(pt(f"M{j*9-20},0 q{j*5-14},-60 {j*14-34},-110", "none", "#e8b93f", 7) for j in range(6)) + rc(-26, -14, 52, 14, "#a9794f", 4, O, 3), x + 92 * k, y - (150 + 24 * beat(t, i)) * k, .9)
    return s
# Phố đèn lồng
def b_hoian(): return defs(NIGHT) + sky(620) + "".join(rc(x, 250 + (i % 2) * 40, 300, 420, c, 0, None) + F(f"M{x-20},{256+(i%2)*40} L{x+40},{170+(i%2)*40} H{x+260} L{x+320},{256+(i%2)*40}Z", "#8a4a3a") + "".join(rc(x + 34 + j * 84, 360 + (i % 2) * 40, 58, 92, "#ffe08a", 0, None) for j in range(3)) + rc(x + 100, 520, 100, 150, "#5a3a2c", 0, None) for i, (x, c) in enumerate([(-30, "#e0b04a"), (290, "#d9983c"), (610, "#e8bf5c"), (930, "#d9a544"), (1250, "#e0b04a"), (1570, "#d9983c")])) + rc(0, 670, W, 420, "#2a3a6a", 0, None) + "".join(el(100 + i * 96, 720 + (i * 53) % 320, 60, 7, ["#ffb45c", "#f0707e", "#ffe08a"][i % 3], None, 0, 'opacity=".75"') for i in range(20))
def f_hoian(t, u):
    s = "".join(pt(f"M{-20+r*980},{120+r*30} Q{470+r*980},{250+r*20} {960+r*980},{120}", "none", O, 4) for r in (0, 1)) + "".join(g(lantern(0, 0, 1) if i % 3 == 0 else re_lan(["#f2bd4a", "#6faa5a", "#b48ad0", "#e0708a"][i % 4]), 70 + i * 128, 196 + 60 * math.sin(((i * 128 + 90) % 980) / 980 * math.pi) , 1.15, S(t + i * .2, .5, 6)) for i in range(15))
    s += sampan(960 + t * 18, 900, 1.5, t, 0, P(FARM[2], -190, 84, .9, legs=False, arms=((-50, -150), (50, -170))) + P(AD[1] | dict(aodai=False, dress=None), 20, 84, 1.0, legs=False, mood="happy", arms=((-60, -112), (50, -170))) + P(SON, 160, 84, 1.05, legs=False, mood="tender", look=-.4), "#5a3a2c")
    return s + "".join(g(pt("M-30,0 L-20,18 H20 L30,0 Z", "#f59ab0") + pt("M0,0 Q-10,-16 0,-34 Q10,-16 0,0 Z", "#ffc65c", None), 130 + i * 240 + t * 16, 800 + (i * 97) % 220 + S(t + i * .3, .6, 6), 1.0) for i in range(8)) + P(MOM | dict(non=True), 180, 740, .8, mood="happy") + P(FARM[1], 1720, 740, .8, mood="happy", arms=((-96, -290 + S(t, 1.6, 12)), (60, -112)))
def re_lan(c): return lantern(0, 0, 1).replace("#dd4433", c)
# ===== Vượt thử thách =====
def b_srv(): return defs([(0, "#1c2550"), (1, "#3a3f7a")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + "".join(rc(x, 130, 250, 700, "#2d3566", 0, None) + "".join(rc(x + 20, 160 + j * 82, 210, 58, "#465094", 0, None) + "".join(el(x + 44 + m * 26, 189 + j * 82, 7, 7, ["#6fe08a", "#ffc65c", "#f0707e"][(j + m + i) % 3], None) for m in range(4)) for j in range(8)) for i, x in enumerate((40, 330, 620, 1050, 1340, 1630))) + rc(0, 830, W, 260, "#4a4f8a", 0, None)
def bug(x, y, k, t, c="#e0504a"):
    s = "".join(pt(f"M{sx*44},{-10+j*16} l{sx*(34+S(t+j*.2,3,6)):.0f},{-14+j*16}", "none", O, 8) for sx in (-1, 1) for j in range(3)) + el(0, 0, 62, 52, c) + pt("M0,-50 V50", "none", O, 4) + "".join(el(a, b, 9, 9, "#3a2020", None) for a, b in [(-30, 18), (30, 18), (-34, -10), (34, -10)]) + el(-20, -26, 16, 18, "#fff", O, 4) + el(20, -26, 16, 18, "#fff", O, 4) + el(-17, -24, 6, 8, "#3a241b", None) + el(17, -24, 6, 8, "#3a241b", None) + pt("M-40,-52 L-8,-40 M40,-52 L8,-40", "none", O, 7) + pt("M-20,-50 q-8,-34 -28,-40 M20,-50 q8,-34 28,-40", "none", O, 6)
    return g(s + T(0, 36, 30, "#fffaf0", "BUG", wt=900), x, y, k)
def f_bug(t, u):
    s = "".join(bug(x + S(t + i * .3, 1.6, 22), y - 60 * beat(t, i) + (900 * max(0, t - 1.7 - i * .08)), k, t + i, c) for i, (x, y, k, c) in enumerate([(700, 420, 1.3, "#e0504a"), (1130, 250, 1.6, "#8a5ac0"), (1330, 440, 1.2, "#5aa06a"), (930, 640, 1.0, "#e0904a")]))
    s += P(JER, 300, 1010, 1.55, mood="tense" if t < 1.7 else "happy", look=.6, arms=((-60, -112), (108, -230))) + g(rc(-26, -120, 52, 130, "#d8343f", 14) + rc(-12, -142, 24, 24, "#3a3440", 4) + pt("M8,-136 Q50,-150 60,-110", "none", O, 11), 440, 740, 1.0) + "".join(puff(520 + i * 74 + S(t + i, 2, 8), 640 - i * 30, 46 + i * 9, .85) for i in range(5 if t < 1.9 else 0))
    s += P(BB, 1590, 1010, 1.55, mood="tense" if t < 1.7 else "happy", look=-.6, arms=((-112, -270 + 50 * beat(t)), (60, -112))) + g(limb([(0, 0), (-60, -130)], 11, "#8a5a3c") + rc(-120, -210, 110, 92, "#6faa5a", 12), 1590 - 112 * 1.55, 1010 - (270 - 50 * beat(t)) * 1.55, 1.0, -10 + 20 * beat(t)) + P(SONW, 960, 1040, 1.6, mood="scared" if t < 1.7 else "happy", arms=((-44, -140 + S(t, 6, 6)), (44, -140 - S(t, 6, 6)))) + g(rc(-90, -14, 180, 18, "#8d98a0", 5) + rc(-74, -110, 148, 98, "#b9c4ca", 8), 960, 850, 1.0)
    return s + (scene_title(960, 200, "HẾT BUG!", "#2f9e68", 130, t - 1.8) if t > 1.8 else scene_title(960, 110, "2 GIỜ SÁNG…", "#6a3fa0", 70, t))
# Đua thuyền KPI
def b_row(): return defs(SKY, [(0, "#8fd0cc"), (1, "#3a94a8")]) + sky(520) + cloud(400, 130, 1.4) + cloud(1400, 160, 1.3) + F("M0,500 Q500,380 1000,480 T1920,450 V600 H0Z", "#7fb0a0") + bush(88, 0, W, 540, 40, GR, 80) + rc(0, 565, W, 530, "url(#g1)", 0, None) + "".join(el((i * 211) % 1920, 600 + (i * 83) % 470, 80, 6, "#e6f6f2", None, 0, 'opacity=".7"') for i in range(34))
def f_row(t, u):
    q = beat(t); x = 860 + 90 * u + 20 * q; y = 850 + S(t, .8, 6); s = limb([(1800, 900), (1800, 430)], 10, "#fffaf0") + rc(1640, 420, 166, 100, "#d8343f", 4) + T(1722, 488, 50, "#fffaf0", "KPI", wt=900)
    crew = [TEAM[0], BB, TANK | dict(sleeve="short"), SONW, DV, JER]; body = ""
    for i, w in enumerate(crew): body += P(w, -470 + i * 170, 60, 1.05, legs=False, badge=False, mood="happy" if i % 2 else "tense", look=.5, tilt=10 * q, arms=((30 + 40 * q, -130 - 40 * q), (62 + 40 * q, -150 - 30 * q)))
    body += P(BALD, 600, 40, .95, legs=False, mood="happy", look=-.5, arms=((-70, -190 - 60 * q), (-10, -190 - 60 * (1 - q)))) + el(520, -70, 46, 20, "#fffaf0") + rc(474, -70, 92, 60, "#d8343f", 8)
    hull = pt("M-640,-40 Q0,40 660,-40 Q760,-150 840,-120 Q800,-10 660,70 H-560 Q-640,40 -640,-40 Z", "#d8343f") + pt("M-630,-24 Q0,56 670,-26", "none", "#ffc65c", 9) + pt("M780,-140 Q870,-200 930,-140 L900,-110 L936,-96 Q880,-60 820,-90 Z", "#ffc65c") + el(868, -146, 10, 11, "#3a241b", None) + "".join(limb([(-430 + i * 170 + 46 * q, -110), (-470 + i * 170 - 80 * q, 110)], 12, "#e8c07a") for i in range(6))
    return s + g(body + hull, x, y, 1.0) + "".join(puff(220 + i * 160 + 40 * q, 960, 34, .8) for i in range(6)) + scene_title(960, 200, "DÔ TA NÀO!", "#d8343f", 100, t)
# Phóng tên lửa GO LIVE
def b_live(): return defs([(0, "#2a2f6e"), (.6, "#a8628f"), (1, "#ffbf7a")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + F("M0,860 Q960,790 1920,860 V1080 H0Z", "#5a4a7a") + rc(760, 850, 400, 40, "#8d98a0", 0, None)
def f_live(t, u):
    y = 850 - (0 if t < .9 else 700 * ((t - .9) / 1.2) ** 2); s = stars(t, 24, 400, 5)
    fl = "".join(pt(f"M{-40+i*26},0 Q{-46+i*28},{70+S(t+i*.1,5,18):.0f} {-14+i*13},{150+S(t+i*.13,6,26):.0f} Q{8+i*14},{70} {-14+i*26},0 Z", ["#f2703c", "#ffc65c", "#ffe9a0"][i], None) for i in range(3)) if t > .55 else ""
    s += g(fl + pt("M-62,-120 L-130,-10 H-50 Z M62,-120 L130,-10 H50 Z", "#d8343f") + pt("M-66,0 V-280 Q-60,-420 0,-490 Q60,-420 66,-280 V0 Z", "#fffaf0") + pt("M-52,-360 Q-34,-440 0,-490 Q34,-440 52,-360 Z", "#6a3fa0") + el(0, -270, 40, 40, "#8fd0ec") + g(el(-12, 0, 5, 7, "#3a241b", None) + el(12, 0, 5, 7, "#3a241b", None) + pt("M-10,12 Q0,22 10,12", "none", "#3a241b", 4), 0, -272) + T(0, -150, 40, "#d8343f", "GO") + T(0, -104, 40, "#d8343f", "LIVE"), 960 + (S(t, 8, 4) if .4 < t < 1 else 0), y, 1.0)
    s += "".join(puff(960 + (i - 4) * 90 * min(1, max(0, t - .5) * 1.6), 900 + (i % 2) * 20, 90, .9) for i in range(9) if t > .55)
    for i, (w, x) in enumerate([(TEAM[1], 170), (SONW, 400), (TEAM[4], 630), (TEAM[0], 1300), (DV, 1530), (TEAM[5], 1760)]): s += P(w, x, 1050 - (30 * beat(t, i) if t > .9 else 0), 1.35, mood="happy" if t > .9 else "tense", look=.4 if x < 960 else -.4, arms=((-104, -296), (104, -296)) if t > .9 else ((-30, -150), (30, -150)))
    n = "3" if t < .3 else "2" if t < .6 else "1" if t < .9 else ""
    return s + (T(960, 260, 200, "#ffd25a", n, "#3a2470", 24, wt=900) if n else "")
# Săn mây trên đỉnh núi
def b_cloud():
    R = random.Random(120); s = defs([(0, "#5f8fc8"), (.45, "#f5b48a"), (.75, "#ffe0a0"), (1, "#fff4d8")]) + sky(1080) + glow(1300, 430, 560, "#fff8dc", 1) + el(1300, 440, 84, 84, "#fffbe6", None) + F("M0,560 L240,400 L460,560 Z M520,580 L820,360 L1100,580 Z M1380,580 L1640,390 L1920,560 V640 H1380Z", "#7f86b4")
    s += "".join(el(R.uniform(-60, W), y, R.uniform(150, 280), R.uniform(36, 64), c, None) for y, c in [(590 + i * 9, ["#ffe9d8", "#fff6ea", "#f6d6cc"][i % 3]) for i in range(34)])
    return s + F("M420,1080 Q560,900 760,850 Q960,800 1180,850 Q1400,910 1540,1080 Z", "#6a9a4e") + F("M560,1080 Q700,930 960,880 Q1240,930 1400,1080 Z", "#86b85c")
def f_cloud(t, u):
    s = "".join(cloud(((i * 520 + t * 46) % 2500) - 250, 720 + (i % 2) * 60, 1.0 + .2 * (i % 3), "#fffaf0", "#ffe0d0") for i in range(5)) + "".join(stork(240 + i * 170 + t * 60, 200 + (i % 2) * 60, .7, t + i * .25) for i in range(4))
    s += F("M420,1090 Q560,900 760,850 Q960,800 1180,850 Q1400,910 1540,1090 Z", "#6a9a4e") + limb([(960, 850), (960, 330)], 11, "#8a5a3c") + pt(f"M966,340 Q1050,{318+S(t,1,14):.0f} 1150,350 Q1060,{384+S(t,1,14):.0f} 966,440 Z", "#d8343f") + heart(1040, 384, .5, "#ffd25a")
    for i, (w, x, y) in enumerate([(BB, 640, 1010), (JER, 800, 985), (SONW | dict(badge=False), 960, 975), (DV, 1120, 985), (BALD, 1285, 1010)]): s += P(w, x, y - 14 * beat(t, i), 1.05, mood="happy", arms=((-108, -300 + S(t + i * .12, 1.6, 12)), (108, -300 - S(t + i * .12, 1.6, 12))))
    return s + cloud(180 + t * 20, 1010, 1.7, "#fffaf0", "#ffe0d0") + cloud(1760 - t * 20, 1020, 1.8, "#fffaf0", "#ffe0d0")
# Cả phòng nâng cúp (hình cuối phim)
def b_cup(): return defs([(0, "#ffd86b"), (1, "#ff9f6b")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + "".join(F(f"M960,560 L{960+1500*math.cos(a):.0f},{560+1500*math.sin(a):.0f} L{960+1500*math.cos(a+.13):.0f},{560+1500*math.sin(a+.13):.0f} Z", "#fff3c0", .7) for a in [i * .262 for i in range(24)]) + F("M0,880 H1920 V1080 H0Z", "#8a5ac0")
def f_cup(t, u):
    s = "".join(P(w, 170 + i * 226, 940 - 24 * beat(t, i), 1.2, mood="happy", arms=((-100, -300), (100, -300)), badge=False) for i, w in enumerate([TEAM[1], TANK | dict(sleeve="short", shorts=None), TEAM[4], TEAM[2], WHT, JER | dict(stripes=None, top="#3f8fc7"), TEAM[3], TEAM[5]]))
    s += "".join(P(w, x, 1060 - 18 * beat(t, i + 1), 1.5, mood="happy", arms=a) for i, (w, x, a) in enumerate([(BB, 480, ((-60, -112), (90, -300))), (HERO, 760, ((-60, -112), (100, -300))), (SONW, 1150, ((-100, -300), (60, -112))), (DV, 1440, ((-90, -300), (60, -112)))]))
    return s + g(cup(), 955, 520 - 24 * beat(t), 3.0, S(t, .8, 5)) + scene_title(960, 190, "CẢM ƠN MỌI NGƯỜI!", "#d8343f", 112, t) + robot(1800, 1050, .85, t, "happy", ((-120, -260 + S(t, 1.6, 18)), (120, -260 - S(t, 1.6, 18)))) + goat(110, 1050, 1.2, S(t, 1.6, 5)) + confetti(t)
# ===== Đường về =====
def b_cal(): return room("#f3e3c4", "#a9764f", 880) + window(120, 130, 520, 420, bush(91, 120, 640, 500, 50, ["#f7a8bb", "#f48fa9", "#fbd9e0"], 26))
def f_cal(t, u):
    pg = [("27", "12"), ("28", "12"), ("29", "12"), ("TẾT", "")]; i = min(3, int(t / .625)); f = (t % .625) / .625
    def leaf_(p, rot=0, dy=0, dx=0, op=1):
        big = p[0]; return g(rc(-210, 0, 420, 470, "#fffaf0", 8) + rc(-210, 0, 420, 90, "#d8343f", 8) + T(0, 62, 46, "#fffaf0", "THÁNG CHẠP" if p[1] else "MỒNG 1") + T(0, 330, 210 if p[1] else 170, "#d8343f" if not p[1] else "#4a2a1a", big, wt=900) + flower(-150, 420, 24) + flower(150, 420, 24), 1420 + dx, 160 + dy, 1, rot, False, op)
    s = wframe(120, 130, 520, 420) + rc(1190, 140, 460, 30, "#8a5a3c", 6) + leaf_(pg[i]) + (leaf_(pg[i - 1], -70 * f, 700 * f * f, -420 * f, 1 - f * .6) if i and f < 1 else "")
    return s + P(SON, 860, 1330, 2.4, legs=False, mood="happy" if i == 3 else "smile", look=.8, arms=((-60, -112), (110, -240)) if i < 3 else ((-112, -300 + S(t, 3.2, 12)), (112, -300 - S(t, 3.2, 12)))) + goat(260, 1040, 1.3, S(t, 1.6, 5)) + (confetti(t, 26) if i == 3 else "") + desk(-20, 1040, 640, "#dca56a")
def kumquat(x, y, k):
    R = random.Random(92); return g(pt("M-50,-70 H50 L40,0 H-40 Z", "#c9573d") + limb([(0, -70), (0, -120)], 13, "#8a5a40") + pt("M-110,-110 Q-90,-300 0,-370 Q90,-300 110,-110 Q0,-80 -110,-110 Z", "#4f8f4c") + "".join(el(R.uniform(-78, 78) * (1 - i / 34), -120 - i * 9, 12, 12, "#f29a2e") for i in range(24)), x, y, k)
def b_fm(): return defs(SKY) + sky(520) + "".join(rc(x, 190 + (i % 2) * 60, 330, 460, c, 0, None) + "".join(rc(x + 40 + j * 96, 270 + (i % 2) * 60, 56, 90, "#8fb8c4", 0, None) for j in range(3)) for i, (x, c) in enumerate([(0, "#e8c98a"), (330, "#d9a07a"), (660, "#e6d6b0"), (990, "#c9b08a"), (1320, "#e0b48a"), (1650, "#e8c98a")])) + rc(0, 640, W, 450, "#b8b0a8", 0, None)
def f_fm(t, u):
    s = "".join(pt(f"M{i*200-20},150 q100,60 200,0", "none", O, 4) + "".join(pt(f"M{i*200+10+j*56},{168+[10,16,4][j]} l18,40 l18,-40 Z", ["#d8343f", "#ffc65c", "#6faa5a"][(i + j) % 3], O, 3) for j in range(3)) for i in range(10))
    s += "".join(peachtree(x, y, k, 180 + i, S(t + i, .3)) for i, (x, y, k) in enumerate([(160, 850, 1.1), (520, 830, .95), (1500, 850, 1.1), (1800, 860, 1.2)])) + kumquat(330, 860, 1.0) + kumquat(1330, 850, .95) + kumquat(1660, 870, 1.0)
    s += P(FARM[2], 420, 1010, 1.4, mood="talk", look=.4, arms=((-60, -112), (100, -230 + S(t, 1.6, 8)))) + P(FARM[0], 1560, 1020, 1.35, mood="happy", look=-.4) + P(WHT, 1250, 1010, 1.25, mood="happy", look=.4) + bikeman(150 + t * 60, 1040, 1.0, t, FARM[1], "flower")
    return s + P(SON, 880, 1040, 1.7, mood="happy", look=-.3, arms=((-60, -112), (78, -170))) + g(branch(188, [(0, 60), (20, -80), (90, -220)], 13, 24, (18, 28), .9, 46), 1016, 740, 1.0, S(t, .8, 4)) + petals(t, 93, 16)
def b_pack(): return office(900) + window(1240, 130, 520, 420, bush(94, 1240, 1760, 500, 50, ["#f7a8bb", "#f48fa9", "#fbd9e0"], 24))
def f_pack(t, u):
    a = ease((t - .15) / .4); back, front = openbag(1330, 900, 1.15, "#d9764a"); j = ease((t - 1.1) / .5)
    s = wframe(1240, 130, 520, 420) + desk(-20, 990, 1960, "#dcc2a0") + back + goat(1110 + 220 * j, 900 - 330 * math.sin(j * math.pi) + 60 * j, 1.0, 20 * math.sin(j * 6)) + front + gift(1650, 1000, 1.0)
    s += P(SONW, 640, 1330, 2.4, legs=False, mood="happy", look=.5, scarf="#d8473b" if t > .7 else None, arms=((-70, -140 - 30 * (1 - a)), (90, -140 - 30 * (1 - a))))
    s += g(rc(-190, -12, 380, 24, "#8d98a0", 8) + f'<g transform="scale(1,{max(.08,1-a):.2f})">' + rc(-180, -250, 360, 240, "#4f5b66", 12) + rc(-162, -234, 324, 206, "#8fd0ec", 6, O, 3) + "</g>", 660, 1000, 1.0)
    return s + (scene_title(660, 200, "TẮT MÁY, VỀ QUÊ!", "#6a3fa0", 84, t - .55) if t > .55 else "")
def b_leave(): return office(860) + rc(1420, 180, 380, 690, "#bfe6f0", 0, None) + F("M1420,560 Q1600,480 1800,560 V870 H1420Z", "#8fbf59")
def f_leave(t, u):
    s = rc(1420, 180, 380, 690, "none", 4, O, 20) + rc(1420, 180, 380, 690, "none", 4, "#8a6fb5", 12) + pt("M1610,180 V870", "none") + rc(1500, 110, 220, 56, "#d8343f", 10) + T(1610, 152, 38, "#fffaf0", "VỀ QUÊ")
    for i, w in enumerate([TEAM[1], HERO, BB, TEAM[2], DV]): s += P(w, 140 + i * 200, 980 - 12 * beat(t, i), 1.35, mood="happy" if i % 2 else "tender", look=.6, arms=((-60, -112), (92, -296 + S(t + i * .13, 1.6, 15))))
    x = 1230 + t * 70; return s + suitcase(x - 170, 1012, 1.25) + P(SON, x, 1010, 1.55, look=.9, mood="happy", walk=t * 9, pack="#e08a3c", arms=((-88, -128), (100, -300 + S(t, 1.6, 12)))) + bubble(560, 290, 700, 110, 500, 500, ["Về ăn Tết vui nha!"], 58, ease((t - .3) / .3))
def b_moto(): return b_fm()
def f_moto(t, u):
    def moto(x, y, k, who, load, c, ph=0):
        b = abs(S(t + ph, 3.2, 4)); s = load + wheel(-82, -36, 36, t * 14) + wheel(92, -36, 36, t * 14) + pt("M-104,-62 Q-60,-112 -10,-94 L34,-62 Q56,-140 78,-150 L100,-62 L92,-44 H-86 Z", c) + el(106, -100, 13, 13, "#fff3b8") + pt("M78,-150 l-28,-16", "none", O, 9)
        return g(s + P(who, -20, -26, .92, legs=False, look=.7, cap="#d8343f" if ph else "#5a8fc7", arms=((40, -160), (66, -160))) + limb([(-20, -110), (30, -84), (24, -34)], 22, "#46587c"), x, y - b, k)
    s = "".join(pt(f"M{i*200-20},150 q100,60 200,0", "none", O, 4) for i in range(10)) + kumquat(90, 760, .8) + kumquat(1830, 760, .8)
    s += moto((200 + t * 230), 800, .95, FARM[0] | dict(non=False), g(peachtree(0, 0, .95, 201, -8), -120, -50), "#5a8fc7") + moto(960 + t * 250, 790, .95, JER, g(kumquat(0, 0, .9), -118, -60), "#d8343f", .2)
    fish = pt("M-60,0 Q0,-60 70,0 Q0,60 -60,0 L-110,-36 V36 Z", "#f2803c") + el(36, -8, 8, 9, "#fff") + el(39, -8, 4, 5, "#3a241b", None)
    s += moto(-160 + t * 300, 1020, 1.35, CAPM, "".join(pt(f"M-90,-110 L{-240+i*70},{-430-(i%2)*70}", "none", O, 4) + g(fish.replace("#f2803c", ["#f2803c", "#5aa9e0", "#f0c24a", "#e0708a"][i]), -240 + i * 70, -470 - (i % 2) * 90, .8, S(t + i, .8, 8)) for i in range(4)), "#6faa5a", .4)
    s += moto(700 + t * 310, 1040, 1.35, BIG, g(suitcase(0, 0, 1.0), -112, -70, 1, -8) + g(gift(0, 0, .7), -110, -190) + g(banhchung(0, 0, .6), -110, -320 - 0), "#f2bd4a", .3) + "".join(puff(520 + t * 310 - i * 60, 1020 - i * 14, 30 + i * 12, .7) for i in range(3))
    return s + g(T(0, 0, 60, "#d8343f", "Bíp bíp!", "#fffaf0", 14, wt=900), 1500, 560, 1 + .1 * beat(t), 8) + petals(t, 95, 8)
def station_bg(seed=96): return defs(SKY) + sky(620) + cloud(320, 130, 1.3) + cloud(1500, 100, 1.2) + F("M0,520 Q500,400 1000,500 T1920,460 V700 H0Z", "#7fb0a0") + bush(seed, 0, W, 590, 46, GR, 80) + rc(0, 610, W, 260, "#8fbf59", 0, None) + rc(0, 860, W, 230, "#d9cdb8", 0, None) + rc(0, 852, W, 18, "#f2bd4a", 0, None) + rc(0, 760, W, 92, "#a98f74", 0, None)
def b_board(): return station_bg()
def roof(sign): return rc(-20, 60, 1960, 40, "#a9452f", 0) + "".join(limb([(x, 100), (x, 860)], 18, "#e9dcc0") for x in (180, 1740)) + "".join(lantern(x, 178, 1.0) for x in (420, 700, 1220, 1500)) + rc(740, 104, 440, 86, "#2f5a7a", 10) + T(960, 164, 50, "#fffaf0", sign)
def f_board(t, u):
    s = g(train(0, 0, 1.75, 0, 4), 2650, 850) + roof("GA HÀ NỘI")
    s += "".join(P(w, x, 1010, 1.15, look=l, mood="happy", walk=t * 7 + i if l else None) + (suitcase(x - 90 * l, 1012, .9, c) if l else "") for i, (w, x, l, c) in enumerate([(FARM[2] | dict(non=False), 260 + t * 40, 1, "#5a8fc7"), (AD[3], 1560 - t * 40, -1, "#6faa5a"), (clean(FARM[3], non=False, shorts="#5a5048"), 1800 - t * 30, -1, "#b48ad0")]))
    x = 640 + t * 130; return s + P(SON, x, 1040, 1.7, look=.8, mood="happy", walk=t * 9, pack="#e08a3c", arms=((-88, -128), (108, -300 + S(t, 1.6, 12)))) + suitcase(x - 180, 1044, 1.35) + gift(x + 60, 1010, .55)
# ===== Bridge =====
def b_pano(): return defs([(0, "#7fc0d4"), (.6, "#d9ecc8"), (1, "#ffe9b0")]) + sky(620) + glow(1480, 240, 420, "#fff6cf", 1) + cloud(380, 150, 1.4) + cloud(1050, 100, 1.0) + F("M0,520 L260,300 L520,480 L860,250 L1200,500 L1540,290 L1920,480 V680 H0Z", "#7fb0b8") + F("M0,600 Q500,500 960,580 T1920,560 V700 H0Z", "#8fbf7a") + F("M0,650 H1920 V1080 H0Z", "#a6cb62") + rail(880, 1)
def f_pano(t, u):
    v = t * 260; s = "".join(peachtree(((i * 470 - v * .8) % 2350) - 200, 740, .62, 210 + i) for i in range(5))
    s += "".join(stork(200 + i * 230 + t * 46, 260 + (i % 3) * 60, .8, t + i * .24) for i in range(6)) + g(train(0, 0, 1.45, t * 13, 4, True), 1700 + 30 * u, 884 + abs(S(t, 1.6, 2)))
    s += f'<clipPath id="tw2"><rect x="{594+30*u:.0f}" y="623" width="70" height="76" rx="8"/></clipPath><g clip-path="url(#tw2)">' + P(SON, 629 + 30 * u, 794, .42, legs=False, mood="happy") + "</g>"
    return s + "".join(P(FARM[i % 4], ((i * 820 + 1500 - v * 1.3) % 2460) - 250, 1050, .95, mood="happy", mode="front", arms=((-60, -112), (104, -300 + S(t + i * .3, 1.6, 14)))) for i in range(3)) + buffalo(((1050 - v * 1.3) % 2460) - 250, 1056, .9, t) + "".join(peachtree(((i * 1230 + 300 - v * 1.3) % 2460) - 250, 1090, .7, 220 + i) for i in range(2)) + "".join(puff(1500 - i * 130 - t * 60 % 130, 560 - i * 30, 40 + i * 12, .55) for i in range(4)) + petals(t, 211, 22, 1.2)
def b_ga(): return station_bg(97)
def f_ga(t, u):
    x = 2900 - 1500 * ease(u * 1.05); s = g(train(0, 0, 1.5, 0, 3), 0, 0) if False else f'<g transform="translate({x-1100:.0f},850) scale(-1.5,1.5)">' + train(0, 0, 1, (1 - ease(u * 1.05)) * 40, 3) + "</g>"
    s += roof("GA QUÊ NHÀ") + peachtree(1880, 880, 1.3, 231, S(t, .3)) + P(MOM, 420, 1040, 1.75, look=.9, mood="smile", arms=((-40, -170), (30, -176)), blink=bl(t)) + P(DAD, 690, 1045, 1.85, look=.9, mood="smile", arms=((-60, -112), (34, -150)), blink=bl(t, .9)) + g(rc(-58, -20, 116, 84, "#5a7a8a", 14) + pt("M-40,-18 Q0,-46 40,-18", "#7a9aaa"), 740, 800, 1.0)
    return s + "".join(puff(900 + i * 140, 830 - i * 10, 50, .7) for i in range(4)) + petals(t, 232, 16)
def b_step(): return station_bg(98)
def f_step(t, u):
    s = f'<g transform="translate(-500,850) scale(-1.95,1.95)">' + train(0, 0, 1, 0, 3) + "</g>" + rc(840, 390, 250, 450, "#4a4440", 10) + rc(820, 838, 290, 24, "#8d98a0", 4)
    q = ease(t / .9); s += roof("GA QUÊ NHÀ") + P(SON, 965 + 60 * q, 850 + 190 * q, 1.35 + .4 * q, look=.6 * q, mood="smile" if t < 1.3 else "happy", walk=t * 8 if t < 1 else None, pack="#e08a3c", arms=((-88, -128), (66, -150))) + suitcase(860 + 20 * q, 850 + 194 * q, 1.0 + .35 * q) + gift(1150, 1020, .85)
    return s + petals(t, 233, 16)
def b_par(): return defs([(0, "#ffe3a8"), (1, "#ffb98a")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(960, 420, 760, "#fff8dc", 1) + bush(99, 0, 520, 200, 110, ["#f7a8bb", "#f9c2cc", "#e9909f"], 30) + bush(100, 1420, 1920, 220, 110, ["#f7a8bb", "#f9c2cc", "#e9909f"], 30)
def tear(x, y, t): return g(pt("M0,-14 Q10,2 8,9 Q0,17 -8,9 Q-10,2 0,-14 Z", "#9ad8f0", O, 3), x, y + (t * 26) % 40, 1.1)
def f_par(t, u): return P(MOM, 640, 1420, 2.9, legs=False, look=.7, mood="happy", tilt=4, arms=((-60, -112), (110, -300 + S(t, 1.6, 14)))) + P(DAD, 1270, 1430, 3.0, legs=False, look=-.2, mood="tender" if u < .5 else "happy", arms=((-116, -196), (60, -112))) + tear(560, 520, t) + petals(t, 234, 16, 1.4)
def f_sonc(t, u): return P(SON, 960, 1470, 3.4, legs=False, look=-.5, mood="smile" if u < .4 else "happy", tilt=-4, pack="#e08a3c", arms=((-60, -112), (60, -112)) if u < .6 else ((-112, -300 + S(t, 2, 14)), (60, -112))) + tear(1050, 500, t) + petals(t, 235, 16, 1.4)
# ===== Đoàn viên =====
def b_run(): return station_bg(101) + glow(960, 500, 700, "#fff3c0", .8)
def f_run(t, u):
    q = ease(u); return roof("GA QUÊ NHÀ") + suitcase(1650, 1010, 1.3) + P(SON, 1560 - 430 * q, 1040 - 30 * beat(t * 2), 1.75, look=-.9, mood="happy", walk=t * 16, tilt=-8, arms=((-112, -270), (112, -240))) + P(DAD, 330 + 160 * q, 1040, 1.8, look=.9, mood="happy", walk=t * 8, arms=((-60, -112), (110, -240))) + P(MOM, 560 + 260 * q, 1040 - 14 * beat(t * 2), 1.7, look=.9, mood="happy", walk=t * 13, tilt=8, arms=((-104, -230), (112, -262))) + petals(t, 236, 26)
def b_hug(): return defs([(0, "#ffd79a"), (1, "#ffb08a")]) + sky(1080) + glow(960, 480, 900, "#fff8dc", 1) + bush(102, 0, 600, 300, 150, ["#f7a8bb", "#f9c2cc", "#e9909f", "#fbd9e0"], 50) + bush(103, 1320, 1920, 300, 150, ["#f7a8bb", "#f9c2cc", "#e9909f", "#fbd9e0"], 50) + F("M0,900 Q960,840 1920,900 V1080 H0Z", "#a6cb62")
def hug(x, y, k, t):
    b = S(t, .4, 1.6); s = P(DAD, 92, -6, 1.06, look=-.5, mood="tender", tilt=-7 + b, arms=(None, (60, -112))) + P(MOM, -96, 0, 1.0, look=.5, mood="tender", tilt=8 - b, arms=((-60, -112), None)) + P(SON, 0, 4, 1.03, mood="tender", tilt=b, arms=((-60, -124), (60, -124)))
    for sh, el_, hd, c, sk in [((136, -210), (96, -132), (-70, -168), "#a9713f", "#e9b78d"), ((-140, -200), (-88, -150), (40, -190), "#c4586e", "#f0c39b")]: s += limb([sh, el_, hd], 26, c) + el(*hd, 15, 15, sk)
    return g(s, x, y, k)
def f_hug(t, u): return peachtree(210, 1040, 1.9, 241, S(t, .3)) + peachtree(1740, 1040, 1.9, 252, S(t + 1, .3)) + hug(960, 1030, 1.95, t) + "".join(heart(960 + (i - 3.5) * 190, 640 - (t * 90 + i * 77) % 560, .34 + .1 * (i % 3), ["#f0707e", "#ffb0a0"][i % 2]) for i in range(8) if t > .8) + petals(t, 242, 40, 1.3)
def b_home(): return defs(SKY) + sky(600) + cloud(420, 140, 1.4) + cloud(1400, 180, 1.2) + F("M0,520 Q500,400 1000,500 T1920,470 V700 H0Z", "#8fbf9a") + bush(104, 0, W, 590, 50, GR, 80) + F("M0,620 H1920 V1080 H0Z", "#9cc85a") + F("M900,620 H1010 L1700,1080 H260 Z", "#ecd2a0")
def f_home(t, u):
    s = house(960, 700, .72) + "".join(peachtree(x, y, k, 260 + i, S(t + i, .3)) for i, (x, y, k) in enumerate([(560, 760, .8), (1370, 760, .8), (340, 900, 1.15), (1600, 900, 1.15), (110, 1080, 1.6), (1830, 1080, 1.6)])) + P(FARM[1], 420, 800, .62, mood="happy", arms=((-60, -112), (96, -296 + S(t, 1.6, 14)))) + buffalo(1500, 790, .6, t)
    z = 1.75 - .28 * u; y = 1080 - 60 * u; return s + P(DAD, 960 - 170 * z / 1.2, y, z * 1.04, mode="back", walk=t * 8, arms=((-60, -112), (92, -170))) + P(SON, 960, y, z, mode="back", walk=t * 8 + 2, pack="#e08a3c", arms=((-88, -186), (88, -186))) + P(MOM, 960 + 170 * z / 1.2, y, z * .97, mode="back", walk=t * 8 + 4, arms=((-92, -170), (60, -112))) + petals(t, 261, 30, 1.2)
def b_chung(): return defs(NIGHT) + sky(1080) + glow(960, 800, 760, "#ffa85c", .9) + F("M0,820 Q960,770 1920,820 V1080 H0Z", "#6b4a3a")
def f_chung(t, u):
    s = stars(t, 40, 420, 12) + house(1500, 830, .85) + peachtree(210, 860, 1.25, 271, S(t, .3))
    fl = "".join(pt(f"M{-130+i*50},0 Q{-140+i*52},-50 {-108+i*46+S(t+i*.2,3,9):.0f},{-104-(i%3)*24+S(t+i*.3,4,12):.0f} Q{-86+i*50},-46 {-94+i*52},0 Z", ["#f2703c", "#ffc65c", "#ffe9a0"][i % 3], None) for i in range(6))
    s += g(rc(-190, -8, 380, 20, "#4a3a34", 6) + fl + pt("M-150,-330 H150 L138,-90 H-138 Z", "#8d98a0") + el(0, -330, 154, 30, "#b9c4ca") + "".join(banhchung(-90 + i * 60, -352 + S(t + i * .3, .8, 6), .5) for i in range(4)), 960, 980, 1.0) + "".join(puff(900 + i * 50 + S(t + i, .6, 12), 560 - (t * 70 + i * 80) % 330, 46, .5) for i in range(4))
    return s + P(DAD, 470, 1040, 1.7, look=.6, mood="happy", arms=((-60, -112), (118, -170))) + limb([(670, 750), (850, 880)], 10, "#a9794f") + P(SON, 1290, 1040, 1.65, look=-.6, mood="happy", arms=((-60, -150), (40, -150))) + P(MOM, 1580, 1040, 1.6, look=-.6, mood="tender", tilt=-6)
def b_meal(): return room("#ffdf9e", "#a9643f", 780) + window(700, 110, 520, 380, "") + F("M700,110 H1220 V490 H700Z", "#2a3568") + bush(105, 700, 1220, 470, 46, ["#f7a8bb", "#f48fa9"], 24) + rc(160, 130, 260, 330, "#cf3b31", 0, None) + rc(1500, 130, 260, 330, "#cf3b31", 0, None)
def f_meal(t, u):
    s = wframe(700, 110, 520, 380) + T(290, 330, 130, "#ffd25a", "PHÚC", wt=900).replace('font-size="130"', 'font-size="72"') + T(1630, 320, 72, "#ffd25a", "LỘC", wt=900) + rc(160, 130, 260, 330, "none", 4) + rc(1500, 130, 260, 330, "none", 4) + "".join(lantern(x, 150, 1.2, S(t + x, .4, 4)) for x in (570, 1350)) + g(rc(-46, -90, 92, 90, "#5a8fc7", 20) + branch(95, [(0, -80), (-20, -190), (-90, -280)], 9, 16, (15, 24), .9, 36) + branch(96, [(6, -80), (40, -190), (100, -260)], 9, 14, (15, 24), .9, 36), 1780, 860, 1.3) + kumquat(130, 880, 1.1)
    s += P(MOM, 520, 1090, 1.9, legs=False, mood="happy", look=.5, arms=((-60, -112), (110, -180 + S(t, .8, 6)))) + P(DAD, 1400, 1090, 2.0, legs=False, mood="happy", look=-.5, arms=((-96, -230 - 16 * beat(t / 2)), (60, -112))) + P(SON, 960, 1060, 1.95, legs=False, mood="happy", look=S(t, .4, .5), arms=((-70, -170 + S(t, 1.6, 8)), (70, -170 - S(t, 1.6, 8))))
    s += el(960, 985, 720, 120, "#a9643f") + el(960, 968, 690, 104, "#d98a54") + "".join(el(x, y, r, r * .36, "#fffaf0") for x, y, r in [(520, 950, 92), (760, 1010, 100), (1000, 936, 92), (1210, 1010, 100), (1420, 950, 92)])
    s += banhchung(520, 920, .8) + g(pt("M-70,0 Q-70,-70 0,-76 Q80,-70 76,0 Z", "#d98a3c") + limb([(60, -30), (104, -60)], 15, "#d98a3c"), 1000, 936, .9) + "".join(el(712 + i * 32, 994 - (i % 2) * 10, 20, 15, "#e8a04a") for i in range(4)) + "".join(el(1160 + i * 32, 996, 20, 18, ["#6faa5a", "#e0504a", "#f2bd4a", "#6faa5a"][i]) for i in range(4)) + el(1420, 938, 60, 20, "#f2d27a") + "".join(puff(520 + i * 300 + S(t + i, .5, 8), 870 - (t * 40 + i * 30) % 90, 26, .5) for i in range(4))
    return s + goat(1690, 1070, 1.0, S(t, 1.6, 5))
def b_fire(): return defs(NIGHT) + sky(1080) + F("M0,760 Q500,640 1000,740 T1920,700 V1080 H0Z", "#24305e") + F("M0,900 Q960,840 1920,900 V1080 H0Z", "#2f4a44")
def burst(x, y, r, c, p):
    if not 0 < p < 1: return ""
    e = 1 - (1 - p) ** 3; return "".join(pt(f"M{x+math.cos(a)*r*e*.45:.0f},{y+math.sin(a)*r*e*.45+40*p*p:.0f} L{x+math.cos(a)*r*e:.0f},{y+math.sin(a)*r*e+70*p*p:.0f}", "none", c, 9 * (1 - p) + 2, f'opacity="{1-p*p:.2f}"') + el(x + math.cos(a) * r * e, y + math.sin(a) * r * e + 70 * p * p, 9 * (1 - p) + 3, 9 * (1 - p) + 3, "#fff6d2", None, 0, f'opacity="{1-p*p:.2f}"') for a in [i * math.pi / 8 for i in range(16)])
def fireworks(t, n=5, seed=1, h=420):
    R = random.Random(seed); s = ""
    for i in range(int(t / .3125) + 2):
        t0 = i * .3125; x, y, r, c = R.uniform(180, 1740), R.uniform(130, h), R.uniform(160, 280), R.choice(["#ff7a8a", "#ffd25a", "#7ad0ff", "#9be08a", "#d9a0ff", "#ff9f5c"]); s += burst(x, y, r, c, (t - t0) / 1.25)
    return s
def f_fire(t, u): return stars(t, 40, 600, 14) + fireworks(t + .5, 5, 7) + house(430, 940, .95) + peachtree(150, 960, 1.2, 281) + peachtree(760, 950, 1.0, 282) + P(MOM, 1130, 1050, 1.5, mode="back", arms=((-60, -112), (92, -200))) + P(SON, 1340, 1055, 1.55, mode="back", arms=((-60, -112), (110, -320 + S(t, 1.6, 8)))) + P(DAD, 1560, 1055, 1.6, mode="back", arms=((-104, -200), (60, -112)))
def b_lion(): return b_home()
def f_lion(t, u):
    q = beat(t); s = house(960, 700, .72) + "".join(peachtree(x, y, k, 290 + i, S(t + i, .3)) for i, (x, y, k) in enumerate([(500, 780, .9), (1430, 780, .9)]))
    s += "".join(P(w, x, y, .95, mood="happy", arms=((-24, -176 + S(t, 3.2, 8)), (24, -176 - S(t, 3.2, 8)))) for w, x, y in [(FARM[1], 250, 880), (AD[0], 430, 860), (FARM[2], 1500, 860), (AD[5], 1690, 880), (clean(FARM[0], non=False), 90, 910), (AD[6], 1850, 910)])
    y = 940 - 70 * q; body = "".join(P(dict(hair="short", hc="#2b2422", top="#f2bd4a", pants="#d8343f"), x, 1040 - 30 * beat(t, i), .92, mode="back", arms=(None, None), hs=.01) for i, x in enumerate((820, 1010)))
    s += body + pt(f"M700,{y-20} Q800,{y-190} 1000,{y-160} Q1160,{y-150} 1190,{y-20} Q1080,{y+20} 960,{y-6} Q820,{y+26} 700,{y-20} Z", "#d8343f") + "".join(el(800 + i * 80, y - 86 - (i % 2) * 20, 22, 20, "#ffc65c") for i in range(5))
    hd = el(0, 0, 150, 130, "#f2bd4a", O, 7) + "".join(el(-120 + i * 40, -112 + abs(3 - i) * 12, 26, 26, "#fffaf0") for i in range(7)) + el(-56, -30, 42, 44, "#fffaf0") + el(56, -30, 42, 44, "#fffaf0") + el(-48, -24, 17, 20, "#2d2730", None) + el(64, -24, 17, 20, "#2d2730", None) + el(0, 18, 28, 20, "#d8343f") + "".join(pt(f"M{sx*18},-84 Q{sx*56},-104 {sx*100},-78", "none", "#2f9e68", 16) + el(sx * 104, 26, 22, 22, "#e0708a") for sx in (-1, 1)) + pt(f"M-90,54 Q0,{80+46*q:.0f} 90,54 Q0,{96+70*q:.0f} -90,54 Z", "#5a1f24") + pt("M-34,-128 L0,-196 L34,-128 Z", "#d8343f")
    return s + g(hd, 640, y - 60, 1.15, -8 + 16 * q) + P(BALD | dict(top="#d8343f", shorts=None, pants="#2f2f38"), 1330, 1030, 1.4, mood="happy", arms=((-60, -190 - 50 * q), (20, -190 - 50 * (1 - q)))) + el(1290, 850, 74, 28, "#fffaf0") + rc(1216, 850, 148, 100, "#d8343f", 12) + confetti(t, 26)
def b_ph2(): return defs([(0, "#ffcf9a"), (1, "#f2a07a")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(960, 480, 760, "#fff6d2", 1)
def groupshot(t, y=1000, n=2):
    back = [TEAM[1], TEAM[2], TEAM[4], BIG | dict(shorts=None, pants="#454a5c"), AD[0], AD[2], JER, WHT, LS(hair="bun", hc="#241f1f", skin="#f8d3b0")]; front = [CAPM, BB, HERO, TEAM[0], DV, NAVY, TEAM[5], TANK | dict(sleeve="short", shorts=None)]
    return "".join(P(w, 180 + i * 195, y - 130 - 10 * beat(t, i), 1.12, mood="happy", arms=((-100, -296 + S(t + i * .1, 1.6, 12)), (60, -112)) if i % 2 else ((-60, -112), (100, -296 + S(t + i * .1, 1.6, 12)))) for i, w in enumerate(back)) + "".join(P(w, 260 + i * 200, y + 40 - 10 * beat(t, i + 1), 1.28, mood="happy", arms=((-60, -112), (60, -112))) for i, w in enumerate(front))
def f_ph2(t, u):
    q = ease((t - 1.5) / .8); gs = office_fg() + groupshot(t)
    if q >= 1: return gs + scene_title(960, 300, f"Nhớ cả nhà {TEN['phong_tat']} quá!", "#6a3fa0", 92, t - 2.3)
    k = .30 + .70 * q; w, h = 1920 * k, 1080 * k; x = 1250 * (1 - q); y = 330 * (1 - q); s = P(SON, 560, 1400, 2.9, legs=False, look=.8, mood="smile" if t < 1 else "happy", arms=((-60, -112), (112, -190)))
    return s + f'<g transform="translate({x-20*(1-q):.0f},{y:.0f}) rotate({4*(1-q):.1f})">' + rc(-26 * (1 - q) - 2, -26 * (1 - q) - 2, w + 52 * (1 - q) + 4, h + 52 * (1 - q) + 4, "#2d2730", 34 * (1 - q)) + f'<clipPath id="ph2"><rect width="{w:.0f}" height="{h:.0f}"/></clipPath><g clip-path="url(#ph2)"><g transform="scale({k:.3f})">{gs}</g></g></g>'
def office_fg(): return rc(-10, -10, 1940, 800, "#f1ecf2", 0, None) + rc(-10, 690, 1940, 90, "#7a52ae", 0, None) + rc(-10, 780, 1940, 320, "#a9a3b4", 0, None) + rc(700, 60, 520, 100, "#6a3fa0", 12) + T(960, 128, 46, "#ffe9a8", TEN["phong_tat"] + " 2026", wt=900)
# ===== Một năm cùng nhau: các hội nhảy =====
def dance(row, y, k, t, st):
    s = ""; n = len(row); dx = 1760 / n
    for i, w in enumerate(row):
        q = beat(t, i % 2); a = S(t + (i % 2) * .31, .8); A = {0: ((-104, -296 + 40 * a), (104, -296 - 40 * a)), 1: ((-60, -112), (108, -300)) if a > 0 else ((-108, -300), (60, -112)), 2: ((-112, -200 - 40 * a), (112, -200 + 40 * a)), 3: ((-60 + 70 * a, -260), (60 + 70 * a, -260))}[st]
        s += P(w, 80 + dx * (i + .5) + 22 * a, y - 34 * q, k, mood="happy", tilt=8 * a, arms=A)
    return s
def b_d(c1, c2, seed):
    return lambda: defs([(0, c1), (1, c2)]) + rc(0, 0, W, H, "url(#g0)", 0, None) + "".join(F(f"M960,1300 L{960+1700*math.cos(a):.0f},{1300-1700*math.sin(a):.0f} L{960+1700*math.cos(a+.1):.0f},{1300-1700*math.sin(a+.1):.0f}Z", "#ffffff", .22) for a in [.2 + i * .28 for i in range(10)]) + F("M0,880 Q960,840 1920,880 V1080 H0Z", "#fffaf0", .35)
b_d1, b_d2, b_d3, b_d4 = b_d("#c3b2ea", "#f7b9c6", 1), b_d("#7cc8e0", "#ffe3a0", 2), b_d("#ffb07a", "#e8663c", 3), b_d("#f0787c", "#c63a48", 4)
def f_d1(t, u): return dance(AD, 1000, 1.45, t, 0) + scene_title(960, 200, "HỘI ÁO DÀI", "#8a4ac0", 120, t) + petals(t, 301, 26)
def f_d2(t, u): return turbine(180, 900, 1.0, t * 90) + turbine(1740, 900, 1.0, t * 90 + 30) + dance([JER, NAVY, TRIP, TANK, CAPG, BALD, BIG], 1010, 1.42, t, 1) + scene_title(960, 200, "HỘI MÊ PHƯỢT", "#1f7a9a", 120, t) + confetti(t, 24)
def f_d3(t, u): return dance([dict(hair="short", hc="#1f1b1c", top="#2f2d38", collar="#e6ecf6", glasses=True), dict(hair="bun", hc="#241f1f", top="#f3d2c0", dots="#e58a7a", sleeve="short", skin="#f8d3b0"), SONW, dict(hair="short", hc="#241f1f", top="#d9c09a", sleeve="short", glasses=True), dict(hair="bun", hc="#241f1f", top="#dfe6f3", dots="#8fa6d6", sleeve="short", skin="#f8d3b0")], 960, 1.4, t, 3) + "".join(crab(180 + i * 312 + 26 * S(t, .8), 1010 - 30 * beat(t, i), 1.0, t * 2, i) for i in range(6)) + scene_title(960, 200, "HỘI ĂN CUA", "#c93328", 120, t)
def f_d4(t, u): return "".join(drop(200 + i * 304, 340 - 50 * beat(t, i), 1.2, True, S(t + i * .3, .8, 12)) for i in range(6)) + dance([CAPM, NURSE, HERO, NURSE | dict(hair="bun"), LS(hair="spike", hc="#241f1f")], 1020, 1.55, t, 2) + tag(960, 1046, .9) + scene_title(960, 200, "HỘI GIỌT HỒNG", "#c93328", 120, t)
# ===== Ảnh kỷ niệm ghép thành mái nhà =====
MEMO = [4, 5, 9, 13, 22, 23, 24, 25, 27, 29, 30, 34, 36, 41, 44, 45, 46, 48, 49, 50, 51, 52, 53, 54, 58, 60, 62, 63, 70, 72, 74]
@functools.lru_cache(None)
def thumb_(i):
    f = ANH_DIR / f"{i:03d}.png"
    if not f.exists(): return ""
    im = cv2.imdecode(np.fromfile(f, np.uint8), 1)
    return base64.b64encode(cv2.imencode(".jpg", cv2.resize(im, (384, 216), interpolation=cv2.INTER_AREA), [1, 86])[1]).decode()
def pola(i, x, y, w, rot=0):
    h = w * .5625; return g(rc(-w / 2 + 6, -h / 2 + 8, w, h + w * .1, "#3a2f1e", 4, None, 0, 'opacity=".25"') + rc(-w / 2 - w * .04, -h / 2 - w * .04, w * 1.08, h + w * .16, "#fffaf0", 5, "#b79b7c", 3) + f'<image x="{-w/2:.0f}" y="{-h/2:.0f}" width="{w:.0f}" height="{h:.0f}" href="data:image/jpeg;base64,{thumb_(i)}"/>', x, y, 1, rot)
def b_pol(): return defs([(0, "#e7b87a"), (1, "#c98d5a")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + "".join(rc(0, i * 180, W, 7, "#a06c42", 0, None) for i in range(1, 6))
PP = [(330, 300, -8), (960, 250, 4), (1590, 310, 7), (560, 690, 6), (1330, 700, -6), (260, 820, -5), (960, 610, -3), (1660, 830, 5), (640, 330, -4), (1290, 330, 8), (430, 560, 5), (1500, 560, -7), (960, 850, 3)]
def f_pol(t, u):
    s = ""
    for j, (x, y, r) in enumerate(PP):
        q = ease((t - j * .5) / .28)
        if q > 0: s += pola(MEMO[(j * 2 + 1) % len(MEMO)], x, y - 900 * (1 - q), 620 - 90 * (1 - q), r + 40 * (1 - q))
    return s + g(branch(61, [(1980, 1090), (1780, 960), (1600, 930)], 18, 16, (24, 38), .85, 60)) + petals(t, 302, 10) + scene_title(960, 130, "NĂM 2026 CỦA CHÚNG MÌNH", "#c93328", 80, t)
def b_mai(): return defs([(0, "#ffd9a0"), (.6, "#ffc0b0"), (1, "#d9a0c8")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(960, 560, 800, "#fff8dc", .9) + F("M0,950 Q960,900 1920,950 V1080 H0Z", "#9cc85a")
def _slots():
    o = []; pw, ph = 176, 110
    for r, n in enumerate((1, 3, 5, 7)): o += [(960 + (c - (n - 1) / 2) * pw, 226 + r * ph) for c in range(n)]
    for r in range(3): o += [(960 + (c - 2) * pw, 226 + (4 + r) * ph) for c in range(5)]
    return o
def f_mai(t, u):
    R = random.Random(303); s = ""
    for j, (x, y) in enumerate(_slots()):
        a = R.uniform(0, 6.28); q = ease((t - .1 - j * .075) / .7); s += pola(MEMO[j % len(MEMO)], x + math.cos(a) * 1500 * (1 - q), y + math.sin(a) * 1100 * (1 - q), 158, (1 - q) * 220)
    if t > 3.2: s += pt("M260,620 L960,120 L1660,620", "none", O, 34, f'opacity="{ease((t-3.2)/.3):.2f}"') + pt("M260,620 L960,120 L1660,620", "none", "#d8573d", 22, f'opacity="{ease((t-3.2)/.3):.2f}"') + heart(960, 118, 1.1 * ease((t - 3.4) / .3) * (1 + .08 * beat(t)))
    return s + peachtree(180, 1010, 1.5, 304, S(t, .3)) + peachtree(1750, 1010, 1.5, 305, S(t, .3)) + (scene_title(960, 1046, "MỘT MÁI NHÀ CHUNG", "#c93328", 92, t - 3.6) if t > 3.6 else "") + petals(t, 306, 20)
# ===== Ảnh tập thể cuối =====
def b_fin(): return defs([(0, "#6fb4cc"), (.55, "#ffe3b0"), (1, "#ffc9a0")]) + sky(760) + glow(960, 420, 640, "#fff6d2", 1) + cloud(300, 210, 1.3) + cloud(1640, 230, 1.2) + F("M0,640 L260,500 L520,620 L860,460 L1200,620 L1560,490 L1920,620 V800 H0Z", "#8fb8b8") + bush(110, 0, W, 700, 46, GR, 80) + rail(800, 1) + F("M0,850 H1920 V1080 H0Z", "#a6cb62")
def f_fin(t, u):
    back = [TEAM[1], TEAM[2], TEAM[4], BIG | dict(shorts=None, pants="#454a5c"), AD[0], AD[2], JER, WHT, NAVY, TANK | dict(sleeve="short", shorts=None)]; front = [CAPM, BB, HERO, MOM, SON, DAD, DV, NURSE, TEAM[0]]
    s = g(train(0, 0, 1.3, t * 9, 4), 1560 + t * 24, 806) + peachtree(90, 1070, 1.7, 311, S(t, .3)) + peachtree(1840, 1070, 1.7, 312, S(t, .3))
    s += "".join(P(w, 210 + i * 166, 905 - 12 * beat(t, i), .98, mood="happy", arms=((-60, -112), (92, -290 + S(t + i * .1, 1.6, 12)))) for i, w in enumerate(back)) + "".join(P(w, 290 + i * 168, 1072 - 12 * beat(t, i + 1), 1.04, mood="happy", arms=((-92, -290 + S(t + i * .1, 1.6, 12)), (60, -112)) if i % 2 else None) for i, w in enumerate(front))
    s += (fireworks(t - 5, 5, 21, 330) if t > 5 else "") + g(T(0, 0, 170, "#d8342b", "ĐI ĐỂ TRỞ VỀ", "#fff6dc", 28, wt=900), 960, 210, .8 + .2 * ease(t / .4))
    s += (scene_title(960, 312, "Đi qua một năm, trở về yêu thương.", "#a8482f", 60, t - 1.6) if t > 1.6 else "") + (scene_title(960, 402, TEN["phong"], "#6a3fa0", 66, t - 3.6) if t > 3.6 else "") + (scene_title(960, 470, "Tổng kết 2026 | Chào xuân 2027", "#4a2a1a", 44, t - 4.6) if t > 4.6 else "")
    return s + petals(t, 313, 34, 1.2)
# ===== After credit =====
def robot(x, y, k, t, mood="happy", arms=((-120, -120), (120, -120)), tilt=0, extra=""):
    b = 6 * beat(t); s = el(0, 4, 110, 16, "#000", None, 0, 'opacity=".3"')
    s += limb([(-34, -50), (-38, -10)], 24, "#8d98a0") + limb([(34, -50), (38, -10)], 24, "#8d98a0") + el(-44, -6, 32, 14, "#5a5f70") + el(44, -6, 32, 14, "#5a5f70") + rc(-78, -190, 156, 142, "#8a6fd0", 34) + rc(-44, -156, 88, 56, "#fffaf0", 12, O, 4) + heart(0, -128, .36, "#f0707e")
    h = limb([(0, -350), (0, -400)], 8, "#8d98a0") + el(0, -410, 16, 16, "#ffc65c" if beat(t) > .5 else "#f0707e") + rc(-118, -356, 236, 164, "#a98be0", 44) + rc(-94, -334, 188, 118, "#2a2350", 28, O, 4) + rc(-136, -304, 24, 60, "#ffc65c", 8) + rc(112, -304, 24, 60, "#ffc65c", 8)
    if mood == "happy": h += pt("M-62,-268 Q-44,-296 -26,-268 M26,-268 Q44,-296 62,-268", "none", "#8ff0e0", 9) + pt("M-24,-246 Q0,-226 24,-246", "none", "#8ff0e0", 7)
    elif mood == "wow": h += el(-42, -278, 19, 21, "#8ff0e0", None) + el(42, -278, 19, 21, "#8ff0e0", None) + el(0, -240, 11, 12, "#8ff0e0", None)
    elif mood == "dizzy": h += pt("M-60,-294 l30,30 m0,-30 l-30,30 M30,-294 l30,30 m0,-30 l-30,30", "none", "#8ff0e0", 8) + pt("M-24,-238 q8,-10 16,0 q8,10 16,0 q8,-10 16,0", "none", "#8ff0e0", 6)
    else: h += el(-42, -274, 15, 18, "#8ff0e0", None) + el(42, -274, 15, 18, "#8ff0e0", None) + pt("M-20,-240 H20", "none", "#8ff0e0", 7)
    s += f'<g transform="translate(0,{-b:.1f}) rotate({tilt} 0 -200)">{h}{extra}</g>'
    for sx, a in zip((-1, 1), arms): e = ik((sx * 78, -160), a, 74, 74, 1 if sx < 0 else -1); s += limb([(sx * 78, -160), e, a], 22, "#8d98a0") + el(a[0], a[1], 19, 19, "#ffc65c")
    return g(s, x, y, k)
def b_cr(): return defs([(0, "#1f1a44"), (1, "#4a2f6e")]) + rc(0, 0, W, H, "url(#g0)", 0, None) + glow(480, 620, 560, "#8a6fd0", .8) + rc(0, 0, W, 74, "#120f2a", 0, None) + rc(0, 1006, W, 74, "#120f2a", 0, None)
def film(t): return "".join(rc((i * 96 - t * 120) % 2016 - 90, y, 52, 38, "#fff4dc", 8, None) for i in range(21) for y in (18, 1024))
def cred(n, role, quip, gag, t, who="Claude Code"):
    k = ease(t / .22); s = film(t) + gag
    s += f'<g transform="translate({(1-k)*260:.0f},0)" opacity="{k:.2f}">' + T(1000, 330, 40, "#b9a6e8", f"{n:02d} / 10", anchor="start", wt=700) + T(996, 440, 84, "#fffaf0", role, anchor="start", wt=900) + T(1000, 560, 66, "#ffc65c", who, anchor="start", wt=900) + "</g>"
    return s + "".join(f'<g opacity="{ease((t-.45-i*.12)/.25):.2f}">' + T(1000, 660 + i * 58, 42, "#e6dcff", q, anchor="start", wt=600) + "</g>" for i, q in enumerate(quip))
def f_c0(t, u):
    s = film(t) + "".join(P(w, 250 + i * 236, 1130 - 60 * ease((t - .3 - i * .06) / .3) - 16 * beat(t, i), 1.3, mood="happy", shadow=False, arms=((-100, -296 + S(t + i * .1, 1.6, 12)), (100, -296 - S(t + i * .1, 1.6, 12)))) for i, w in enumerate([BB, TEAM[0], TEAM[4], SONW, DV, HERO, TEAM[2]]))
    s += rc(-10, 1006, 1940, 84, "#120f2a", 0, None) + "".join(rc((i * 96 - t * 120) % 2016 - 90, 1024, 52, 38, "#fff4dc", 8, None) for i in range(21))
    s += g(el(0, -40, 62, 62, "#ffe08a") + rc(-28, 14, 56, 40, "#b9c4ca", 8) + "".join(limb([(math.cos(a) * 82, -40 + math.sin(a) * 82), (math.cos(a) * 112, -40 + math.sin(a) * 112)], 8, "#ffc65c") for a in [math.pi + i * math.pi / 5 for i in range(6)]), 960, 230, 1 + .08 * beat(t))
    s += f'<g opacity="{1-ease((t-2.6)/.2):.2f}">' + T(960, 380, 56, "#b9a6e8", "Idea by", wt=700) + T(960, 510, 140, "#ffc65c", TEN["y_tuong"], "#3a2470", 20, wt=900) + "</g>"
    return s + (f'<g opacity="{ease((t-2.7)/.25):.2f}">' + T(960, 400, 62, "#fffaf0", "Còn ê-kíp làm phim?", wt=800) + "</g>" if t > 2.6 else "") + (scene_title(960, 520, "2 người và 1 robot!", "#6a3fa0", 92, t - 3.4) if t > 3.4 else "") + (robot(1690, 590, .85, t, "wow", ((-110, -270), (110, -270))) if t > 3.4 else "")
def reel(x, y, k, a): return g(el(0, 0, 100, 100, "#cfd4d8", O, 7) + "".join(el(58 * math.cos(a + i * 1.2566), 58 * math.sin(a + i * 1.2566), 24, 24, "#2a2350") for i in range(5)) + el(0, 0, 13, 13, "#2a2350"), x, y, k)
def f_h1(t, u):
    s = limb([(560, 900), (420, 985)], 12, "#5a5f70") + limb([(600, 900), (740, 985)], 12, "#5a5f70") + limb([(580, 880), (580, 985)], 12, "#5a5f70") + reel(500, 540, 1.0, t * 3) + reel(690, 560, .85, t * 3) + rc(440, 640, 290, 200, "#6a3fa0", 20) + pt("M730,690 L820,650 V830 L730,790 Z", "#8a6fd0") + rc(470, 670, 130, 60, "#ffc65c", 8) + T(535, 714, 34, "#4a2a1a", "2027", wt=900)
    return cred(1, "Nhà sản xuất", ["Chốt phim gọn trong", "ba chữ: “ok hay đó”"], s + robot(230, 980, 1.0, t, "happy", ((-110, -120), (120, -250 + S(t, 1.6, 14)))) + "".join(star(330 + i * 110, 300 + (i % 2) * 70, 18 + 12 * beat(t, i), "#ffd25a") for i in range(5)), t, TEN["san_xuat"])
def f_h2(t, u):
    q = beat(t * 2); s = rc(300, 760, 420, 170, "#c93f5a", 26) + rc(340, 720, 340, 60, "#8a2f45", 14) + g(rc(-120, -230, 240, 240, "#fffaf0", 6) + "".join(rc(-96, -206 + j * 30, (190 - (j % 3) * 40) * min(1, max(0, t * 2.2 - j * .7)), 12, "#8a6fd0", 5, None) for j in range(6)), 510 + 8 * S(t, 3.2), 720) + "".join(el(350 + (i % 8) * 46, 812 + (i // 8) * 44 + (7 * q if i % 3 == int(t * 6) % 3 else 0), 17, 14, "#fffaf0") for i in range(16)) + rc(200, 930, 640, 26, "#a9794f", 6)
    s += g(rc(-34, -76, 68, 76, "#ffc65c", 9) + pt("M34,-60 q34,14 0,42", "none") + puff(0, -104 + S(t, .8, 6), 18, .6), 790, 930) + "".join(g(rc(-50, -64, 100, 128, "#fffaf0", 5) + heart(0, 0, .5), 170 + i * 330, 330 - (t * 130 + i * 70) % 170, .8, 16 * S(t + i, .8)) for i in range(3))
    return cred(2, "Biên kịch", ["Viết cho cả phòng cười,", "rồi rưng rưng ở phút thứ ba"], s, t, TEN["bien_kich"])
def f_h3(t, u):
    s = limb([(420, 960), (690, 660)], 17, "#a9794f") + limb([(690, 960), (420, 660)], 17, "#a9794f") + rc(390, 640, 330, 34, "#2a2350", 6) + limb([(410, 660), (410, 440)], 15, "#a9794f") + limb([(700, 660), (700, 440)], 15, "#a9794f") + rc(396, 420, 318, 100, "#2a2350", 8) + T(555, 488, 50, "#ffc65c", "ĐẠO DIỄN", wt=900)
    c = 24 * (1 - beat(t)); s += g(rc(-120, -20, 240, 150, "#2d2730", 8) + T(0, 76, 40, "#fffaf0", "CẢNH 102") + f'<g transform="rotate({-c:.1f} -118 -24)">' + rc(-120, -66, 240, 42, "#fffaf0", 5) + "".join(pt(f"M{-96+i*60},-66 h30 l-18,42 h-30 Z", "#2d2730", None) for i in range(4)) + "</g>", 555, 270) + g(pt("M0,-16 L100,-58 V58 L0,16 Z", "#e0504a") + rc(-34, -18, 38, 36, "#fffaf0", 6), 560, 610, .9, -8)
    return cred(3, "Đạo diễn", ["Hô “diễn” một tiếng", "là robot chạy liền"], s + robot(200 + 30 * S(t, .8), 985, .95, t, "wow", ((-120, -240), (120, -240)), 6 * S(t, 1.6)) + "".join(pt(f"M{90-i*22},{900+i*24} h-46", "none", "#fffaf0", 7) for i in range(3)), t, TEN["dao_dien"])
def f_c2(t, u): q = 1.15 + .5 * abs(math.sin(t / .625 * math.pi / 2)); return cred(4, "Thiết kế nhân vật", ["Ai cũng được bơm đầu to", "cho công bằng"], P(SONW, 620, 960, 1.5, hs=q, mood="scared" if q > 1.45 else "happy", arms=((-60, -112), (60, -112))) + pt("M250,850 Q360,960 480,820 Q520,700 560,640", "none", O, 18) + pt("M250,850 Q360,960 480,820 Q520,700 560,640", "none", "#e0504a", 9) + robot(250, 960, 1.05, t, "happy", ((-60, -230 + 60 * beat(t)), (60, -230 + 60 * beat(t)))) + rc(210, 850, 80, 110, "#8d98a0", 10), t)
def f_c3(t, u): return cred(5, "Vẽ bối cảnh", ["Quét hàng nghìn nét cọ,", "áo vẫn không dính sơn"], rc(420, 250, 420, 480, "#fffaf0", 8, O, 10) + F("M440,560 Q560,420 640,520 T820,480 V710 H440Z", "#86bd59") + el(720, 350, 46, 46, "#ffc65c", None) + "".join(el(120 + (i * 173) % 760, 180 + (i * 97) % 700, 26 + i % 3 * 12, 22 + i % 3 * 10, ["#e0504a", "#5aa9e0", "#f2bd4a", "#6faa5a", "#e0709a"][i % 5], None) for i in range(int(4 + t * 6))) + robot(330, 960, 1.25, t, "happy", ((-110, -120), (150, -300 + S(t, 1.6, 46)))) + g(limb([(0, 0), (56, -70)], 12, "#a9794f") + pt("M46,-64 L92,-112 L76,-44 Z", "#e0504a"), 330 + 150 * 1.25, 960 + (-300 + S(t, 1.6, 46)) * 1.25), t)
def f_c4(t, u):
    a = S(t, .8); return cred(6, "Diễn hoạt", ["Cả phòng nhảy đúng nhịp", "mà chưa ai phải đi tập"], robot(480, 560, 1.0, t, "happy", ((-140, -190 + 40 * a), (140, -190 - 40 * a))) + "".join(pt(f"M{480+sx*140},{370+sx*-40*a:.0f} L{x+d},{730-30*beat(t,i)+e:.0f}", "none", "#fffaf0", 3) for sx, x, i in ((-1, 280, 0), (1, 690, 1)) for d, e in ((-130, -60 + 40 * a), (0, -90), (130, -60 - 40 * a))) + "".join(P(w, x, 985 - 30 * beat(t, i), 1.2, mood="happy", tilt=8 * a, arms=((-106, -290 + 40 * a), (106, -290 - 40 * a))) for w, x, i in ((BALD, 280, 0), (WHT, 690, 1))), t)
def f_c6(t, u):
    m = int(t / .8334) % 3; wig = [el(0, -400, 46, 40, "#4a3a35") + pt("M-122,-300 C-130,-392 130,-392 122,-300 Q60,-350 0,-352 Q-60,-350 -122,-300 Z", "#4a3a35"), pt("M-120,-316 C-126,-392 126,-392 120,-316 Q60,-344 0,-346 Q-60,-344 -120,-316 Z", "#9a9794") + pt("M-44,-236 Q-20,-262 0,-248 Q20,-262 44,-236 Q0,-226 -44,-236 Z", "#8b8784"), pt("M-120,-316 C-126,-400 126,-400 120,-316 Q40,-350 -40,-340 Z", "#2b2220")][m]
    return cred(7, "Lồng tiếng", ["Một mình đóng cả bố, cả mẹ,", "cả người dẫn chuyện"], robot(460, 960, 1.4, t, "ok" if m == 2 else "happy", ((-110, -120), (90, -170)), 0, wig) + g(limb([(0, 0), (0, 300)], 10, "#8d98a0") + rc(-34, -80, 68, 100, "#5a5f70", 34) + pt("M-30,-50 H30 M-30,-30 H30 M-30,-10 H30", "none", "#b9c4ca", 4), 700, 660, 1.0) + bubble(620, 250, 560, 100, 540, 420, [["Con ơi!", "Về nhà thôi!", "Có những chuyến đi…"][m]], 38, 1), t)
def f_c7(t, u): return cred(8, "Tiếng động", ["Tự hú còi tàu,", "tự hót tiếng chim"], robot(400, 960, 1.35, t, "wow", ((-110, -120), (100, -236))) + g(rc(-10, -18, 90, 36, "#ffc65c", 8) + rc(18, -44, 22, 30, "#ffc65c", 4), 560, 640, 1.0, -10) + "".join(puff(690 + i * 60, 610 - i * 34 - S(t + i, 2, 6), 26 + i * 12, .85) for i in range(3)) + T(760, 420, 80, "#ffc65c", "TU TU!", "#3a2470", 14, wt=900) + "".join(g(el(0, 0, 30, 24, c) + pt("M26,-4 L48,2 L26,10 Z", "#f29a2e") + el(12, -8, 5, 6, "#2d2730", None) + pt(f"M-10,-2 q-20,{-26*beat(t*2,i)-6:.0f} -38,-6 q14,16 34,14 Z", c), 300 + i * 100, 372 - 26 * beat(t, i), 1.0) for i, c in enumerate(["#5aa9e0", "#f0707e", "#ffd25a"])), t)
def f_c9(t, u):
    q = beat(t); return cred(9, "Dựng phim", ["Cắt đúng phách,", "không cắt trúng ai"], g("".join(rc(-420 + i * 150 + (40 * (1 if i > 2 else -1)) * q, -56, 140, 112, "#2d2730", 4) + rc(-404 + i * 150 + (40 * (1 if i > 2 else -1)) * q, -34, 108, 68, ["#f7a8bb", "#8fd0ec", "#ffd25a", "#6faa5a", "#b48ad0", "#ef8468"][i], 4, O, 3) for i in range(6)), 480, 420, .9, -4) + robot(480, 980, 1.3, t, "happy", ((-46, -330), (46, -330))) + g("".join(f'<g transform="rotate({sx*(8+22*q):.1f})">' + pt(f"M{-10*sx},0 L{sx*4},-200 L{14*sx},0 Z", "#cfd4d8") + el(sx * 26, 46, 30, 36, "none", "#e0504a", 14) + "</g>" for sx in (-1, 1)), 480, 520, 1.0), t)
def f_c10(t, u):
    s = f'<clipPath id="qa"><rect x="60" y="150" width="860" height="400" rx="20"/></clipPath><g clip-path="url(#qa)">' + rc(60, 150, 860, 400, "#a6cb62", 0, None) + rc(60, 150, 860, 230, "#a9d8dc", 0, None) + P(SON, 560, 545, .95, mood="scared") + g(train(0, 0, .75, t * 14, 3), 420 + t * 190, 470) + "</g>" + rc(60, 150, 860, 400, "none", 20, "#fffaf0", 10)
    return cred(10, "Soát lỗi", ["Phát hiện tàu chạy xuyên", "qua người. Đã sửa!"], s + robot(330, 975, 1.1, t, "wow", ((-110, -120), (130, -280))) + g(limb([(0, 0), (-40, 80)], 15, "#a9643f") + el(24, -50, 66, 66, "#cfeef6", O, 11, 'fill-opacity=".55"'), 330 + 130 * 1.1, 975 - 290 * 1.1, 1.05) + (g(rc(-90, -40, 180, 80, "#2f9e68", 14) + T(0, 22, 56, "#fff", "ĐÃ SỬA", wt=900).replace('font-size="56"', 'font-size="42"'), 760, 520, ease((t - 1.3) / .25), -8) if t > 1.3 else ""), t)
def b_end(): return b_hm3()
def f_end(t, u):
    s = rc(230, 200, 760, 1000, "#3b3a44", 90) + P(HERO, 610, 1420, 2.9, legs=False, mood="wow" if False else ("scared" if t < 1.4 else "happy"), look=.4, tilt=3, arms=((-66, -120), (60, -112))) + tag(600, 1024, 1.0) + P(NURSE, 1330, 1350, 2.5, legs=False, look=-.6, mood="happy", arms=((-60, -112), (100, -290 + S(t, 1.6, 12)))) + robot(1760, 780, .95, t, "happy", ((-120, -260 + S(t, 1.6, 20)), (110, -120)))
    s += bubble(420, 170, 560, 130, 520, 400, ["Ơ… hết rồi á?"], 64, ease((t - .15) / .25)) + bubble(1240, 200, 560, 130, 1290, 420, ["Hết rồi anh ạ!"], 62, ease((t - 1.2) / .25), c="#1f8a8a")
    return s + (g(rc(-740, -70, 1480, 140, "#fffaf0", 34, "#d8343f", 8) + T(0, 26, 74, "#d8343f", "HẸN GẶP LẠI! CHÚC MỪNG NĂM MỚI 2027", wt=900).replace('font-size="74"', 'font-size="62"'), 960, 890, ease((t - 2.1) / .3)) + confetti(t, 40) if t > 2.1 else "")

A0, B0, C0 = 30.0, 175.0, 195.603
def _add(t0, step, items):
    k = 0
    for n, b, f, z0, z1, d in items: SHOTS.append((round(t0 + k * step, 3), round(t0 + (k + n) * step, 3), b, f, z0, z1, "", d)); k += n
    return k
def _timeline():
    n = _add(A0, 2.5, [(1, b21, f21, 1, 1.04, "Trên tàu, nhìn ra cửa sổ"), (1, b22, f22, 1, 1.05, "Cổng thành gạch đỏ Quảng Bình"), (1, b23, f23, 1, 1.05, "Động Phong Nha"), (1, b_fall, f_fall, 1, 1.05, "Tắm thác"), (1, b24, f24, 1.03, 1, "Cồn cát, điện gió"), (1, b25, f25, 1, 1.05, "Tạo dáng dưới cối gió"), (1, b_river, f_river, 1, 1.05, "Chợ nổi miền Tây"), (1, b_camp, f_camp, 1, 1.05, "Cắm trại ngắm sao"),
     (1, b29, f29, 1, 1.04, "9:57, chợp mắt một chút"), (1, b30, f30, 1, 1.03, "Lớp học của phòng"), (1, b_srv, f_bug, 1, 1.03, "Cả nhóm diệt bug lúc 2 giờ sáng"), (1, b31, f31, 1, 1.04, "Sân khấu công nghệ"), (1, b_lib, f_lib, 1, 1.05, "Hai cô gái ở thư viện"), (1, b_live, f_live, 1, 1.02, "Phóng dự án lên sóng"), (2, b_hm, f_hm1, 1, 1.08, TEN["hien_mau"] + " hiến máu: hồi hộp"),
     (2, b_hm2, f_hm2, 1, 1.03, TEN["hien_mau"] + ": ống tiêm khổng lồ"), (2, b_hm3, f_hm3, 1, 1.05, TEN["hien_mau"] + ": ơ, xong rồi á?"), (2, b_hm4, f_hm4, 1, 1.04, TEN["hien_mau"] + ": anh hùng giọt hồng"), (1, b_party, f_party, 1, 1.04, "Hoa và bánh chúc mừng"), (1, b_pan, f_pan, 1, 1.04, "Bánh dâu ở pantry"), (1, b_crab, f_crab, 1, 1.04, "Tiệc cua cả phòng"), (1, b27, f27, 1, 1.05, "Đêm gala của phòng"), (2, b28, f28, 1, 1.06, "Hoàng hôn, nhớ nhà"), (2, b_win, f_win, 1, 1.05, "Đoàn tàu ngang cửa sổ"), (1, b_rain, f_rain, 1, 1.05, "Phố mưa"), (1, b_moon, f_moon, 1, 1.04, "Cùng một vầng trăng"),
     (1, b_lotus, f_lotus, 1, 1.05, "Hồ sen và bé mèo"), (1, b_vil, f_vil, 1, 1.05, "Dạo đường làng"), (1, b_foot, f_foot, 1, 1.03, "Đá bóng bãi biển"), (1, b26, f26, 1.04, 1, "Bóng đổ trên đường"), (1, b_fish, f_fish, 1, 1.04, "Quay thuyền thúng"), (1, b_high, f_high, 1, 1.05, "Chợ vùng cao mùa hoa"), (1, b_harv, f_harv, 1, 1.05, "Mùa gặt lúa chín"), (1, b_hoian, f_hoian, 1, 1.05, "Phố đèn lồng"),
     (1, b_row, f_row, 1, 1.03, "Đua thuyền về đích KPI"), (1, b_bb, f_bb, 1, 1.03, "Đẩy tảng đá điểm nghẽn"), (2, b_card, f_bbc, 1, 1.02, "Giải Bền bỉ vượt khó"), (1, b_dv, f_dv, 1, 1.04, "Sáu tay lo mọi việc"), (2, b_card, f_dvc, 1, 1.02, "Giải Dịch vụ hoàn hảo"), (1, b_cloud, f_cloud, 1, 1.05, "Săn mây trên đỉnh núi"),
     (1, b32, f32, 1, 1.05, "Quà Tết, hẹn ngày về"), (1, b_cal, f_cal, 1, 1.03, "Bóc lịch đón Tết"), (2, b_ph, f_ph, 1, 1.04, "Tin nhắn của mẹ"), (1, b_fm, f_fm, 1, 1.05, "Chợ hoa ngày Tết"), (1, b_pack, f_pack, 1, 1.03, "Tắt máy, về quê"), (1, b_leave, f_leave, 1, 1.03, "Đồng nghiệp tiễn về"), (1, b_moto, f_moto, 1, 1.02, "Phố xe chở đào, chở quất"), (1, b_board, f_board, 1, 1.03, "Lên tàu về quê"), (1, b21, f21, 1.02, 1.07, "Ngồi tàu ngắm quê")])
    assert n == 58 - 0, n
    n = _add(B0, (C0 - B0) / 8, [(3, b_pano, f_pano, 1, 1.05, "Tàu qua cánh đồng xuân"), (2, b_ga, f_ga, 1, 1.05, "Tàu vào ga, bố mẹ chờ"), (1, b_step, f_step, 1, 1.04, "Con bước xuống tàu"), (1, b_par, f_par, 1, 1.05, "Mẹ vẫy tay, bố mỉm cười"), (1, b_par, f_sonc, 1, 1.05, "Con nhìn thấy bố mẹ")]); assert n == 8
    n = _add(C0, 2.5, [(1, b_run, f_run, 1, 1.03, "Chạy đến bên nhau"), (3, b_hug, f_hug, 1.28, 1, "Cái ôm đoàn viên"), (2, b_home, f_home, 1, 1.05, "Cùng về trên đường quê"), (1, b_chung, f_chung, 1, 1.05, "Nồi bánh chưng đêm Tết"), (2, b_meal, f_meal, 1, 1.05, "Mâm cơm Tết"), (1, b_fire, f_fire, 1, 1.04, "Giao thừa"), (1, b_lion, f_lion, 1, 1.03, "Múa lân đầu làng"), (2, b_ph2, f_ph2, 1, 1, "Nhớ về đồng đội"),
     (1, b_d1, f_d1, 1, 1.03, "Hội áo dài"), (1, b_d2, f_d2, 1, 1.03, "Hội mê phượt"), (1, b_d3, f_d3, 1, 1.03, "Hội ăn cua"), (1, b_d4, f_d4, 1, 1.03, "Hội giọt hồng"), (3, b_pol, f_pol, 1, 1.03, "Năm 2026 của chúng mình"), (3, b_mai, f_mai, 1, 1.02, "Một mái nhà chung"), (4, b_fin, f_fin, 1.06, 1, "Ảnh tập thể mùa xuân"),
     (2, b_cr, f_c0, 1, 1, "Idea by " + TEN["y_tuong"])] + [(1, b_cr, f, 1, 1, "After credit " + d) for f, d in ((f_h1, "1: Nhà sản xuất"), (f_h2, "2: Biên kịch"), (f_h3, "3: Đạo diễn"), (f_c2, "4: Nhân vật"), (f_c3, "5: Bối cảnh"), (f_c4, "6: Diễn hoạt"), (f_c6, "7: Lồng tiếng"), (f_c7, "8: Tiếng động"), (f_c9, "9: Dựng phim"), (f_c10, "10: Soát lỗi"))] + [(2, b_end, f_end, 1, 1.03, "Ơ… hết rồi á?")]); assert n == 41, n
    SHOTS.append((round(C0 + 41 * 2.5, 3), 302.6, b_cup, f_cup, 1, 1.05, "", "Cảm ơn mọi người"))
# (bắt đầu, kết thúc, nền, hình, zoom đầu, zoom cuối, lời dẫn, mô tả)
C1 = "Có những chuyến đi… đưa ta đến những chân trời mới."; C2 = "Có những hành trình… giúp ta lớn lên từng ngày."
C3 = "Nhưng dù đi xa đến đâu… quê nhà vẫn là nơi bắt đầu."; C4 = "Và gia đình… mãi là nơi ta muốn trở về."
SHOTS = [(0, 2, b1, f1, 1, 1.05, "", "Bình minh trên làng quê"), (2, 4, b2, f2, 1.02, 1.08, "", "Cành đào hé nở"),
 (4, 5.7, b3, f3, 1, 1.06, C1, "Con đường và chuyến tàu"), (5.7, 7.4, b4, f4, 1.06, 1, C1, "Núi non, ruộng bậc thang"), (7.4, 9, b5, f5, 1, 1.05, C1, "Biển cả"),
 (9, 10.3, b6, f6, 1, 1.05, "", "Văn phòng " + TEN["phong_tat"]), (10.3, 12, b7, f7, 1, 1.05, C2, "Đồng nghiệp trao đổi"), (12, 13.6, b8, f8, 1.05, 1, C2, "Họp nhóm"), (13.6, 15, b9, f9, 1, 1.04, C2, "Áo dài và hoa ở sảnh"),
 (15, 17, b10, f10, 1, 1.08, C3, "Ngôi nhà ngày Tết"), (17, 18.8, b11, f11, 1, 1.05, C3, "Mẹ gấp áo vào vali"), (18.8, 20.4, b12, f12, 1.05, 1, C3, "Bố gói quà quê"), (20.4, 22, b13, f13, 1, 1.05, C3, "Cả nhà bên vali"),
 (22, 23.2, b14, f14, 1, 1.05, "", "Bàn tay mẹ trên vai con"), (23.2, 24.6, b15, f15, 1, 1.04, C4, "Con chào bố mẹ"), (24.6, 26, b16, f16, 1.04, 1, C4, "Kéo vali lên đường"), (26, 27, b17, f17, 1, 1.05, C4, "Con ngoái lại vẫy tay"), (27, 28, b18, f18, 1.04, 1, C4, "Bố mẹ đứng nhìn theo"),
 (28, 28.8, b19, f19, 1, 1.03, "", "Bánh tàu chuyển động"), (28.8, 30, b20, f20, 1, 1.03, "", "Tựa đề: Đi để trở về")]
_timeline()
