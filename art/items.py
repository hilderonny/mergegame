"""Models of all board items. Each function builds one item around the origin. ITEMS maps sprite id -> builder."""
from lib import *

DARK = dict(color='#2b2f3a', rough=0.5)
CHOC = dict(color='#6b3a1e', rough=0.3, coat=0.5)
CHOC2 = dict(color='#8a4d28', rough=0.32, coat=0.5)
CREME = dict(color='#fff6e6', rough=0.5, sss=0.2)
OAK = lambda ax='x': woodm('#cf8d4c', '#a5652e', ax)
BARK = dict(color='#7d5233', color2='#583620', rough=0.85, bump=0.9, bscale=6, stretch=(1, 1, 0.3))
ENDW = dict(color='#f0c98c', rough=0.6)


# ------------------------------------------------------------ Mechanik
def screw():
    with group((0, 0, 0), (0, 48, -20)):
        cyl(0.62, 0.34, BRASS, (0, 0, 2.1), bev=0.1)
        box((0.95, 0.17, 0.08), DARK, (0, 0, 2.40), bev=0.01)
        box((0.17, 0.95, 0.08), DARK, (0, 0, 2.40), bev=0.01)
        cyl(0.26, 1.9, BRASS, (0, 0, 0.25), r2=0.27)
        cyl(0.02, 0.35, BRASS, (0, 0, -0.08), r2=0.26, bev=0)
        for i in range(9):
            torus(0.29, 0.06, BRASS, (0, 0, 0.3 + i * 0.19), (7, 0, 0))


def hexr(r):
    return lambda a: r * math.cos(math.pi / 6) / math.cos((a % (math.pi / 3)) - math.pi / 6)


def nut():
    with group((0, 0, 1), (62, 0, -18)):
        ring(hexr(1.05), 0.52, 0.62, STEEL, n=48, bev=0.07)
        for i in range(4):
            torus(0.52, 0.045, STEEL, (0, 0, 0.1 + i * 0.14))
        torus(0.72, 0.035, STEEL, (0, 0, 0.62))


def spring():
    n = 130
    pts = [(0.62 * math.cos(i / n * TAU * 5.5), 0.62 * math.sin(i / n * TAU * 5.5), 0.15 + 1.75 * i / n) for i in range(n + 1)]
    with group((0, 0, 0), (0, 14, 0)):
        tube(pts, 0.125, COPPER)
        cyl(0.82, 0.14, IRON, (0, 0, -0.08), bev=0.05)
        cyl(0.82, 0.14, IRON, (0, 0, 1.98), bev=0.05)


def bearing():
    with group((0, 0, 1), (58, 0, -22)):
        ring(1.12, 0.86, 0.5, STEEL, bev=0.06)
        ring(0.58, 0.34, 0.5, STEEL, bev=0.06)
        ring(0.88, 0.56, 0.12, dict(color='#1c7f86', rough=0.5), (0, 0, 0.12))
        for i in range(9):
            a = TAU * i / 9
            ball(0.17, dict(color='#ffffff', rough=0.08, metal=0.9), (0.72 * math.cos(a), 0.72 * math.sin(a), 0.36))


def gear1():
    with group((0, 0, 1.1), (62, 0, -20)):
        gear(0.95, 0.34, 11, BRASS, hole=0.2)


def gearbox():
    with group((0, 0, 0.1), (0, 0, 0)):
        poly(rrect(3.0, 2.0, 0.35), 0.22, TEAL, rot=(68, 0, -12), loc=(0, 0.35, 1.0))
        with group((0, 0.0, 1.0), (68, 0, -12)):
            gear(0.66, 0.26, 11, BRASS, (-0.68, 0.12, 0.34), hole=0.2)
            gear(0.42, 0.26, 7, COPPER, (0.55, 0.42, 0.34), (0, 0, 8), hole=0.24)
            gear(0.36, 0.26, 6, STEEL, (0.42, -0.52, 0.36), (0, 0, 20), hole=0.26)
            for x, y in ((-1.28, .78), (1.28, .78), (-1.28, -.78), (1.28, -.78)):
                cyl(0.11, 0.12, STEEL, (x, y, 0.2), n=6)
            for x, y in ((-0.68, .12), (.55, .42), (.42, -.52)):
                cyl(0.1, 0.52, STEEL, (x, y, 0.2))


def pulley():
    prof = [(0.2, -0.28), (0.98, -0.28), (1.06, -0.2), (0.8, 0), (1.06, 0.2), (0.98, 0.28), (0.2, 0.28)]
    with group((0, 0, 1.15), (90, 0, -18)):
        lathe(prof, RED, bev=0.03)
        ring(0.62, 0.42, 0.62, dict(color='#fbeed2', rough=0.4), (0, 0, -0.31))
        cyl(0.24, 0.86, STEEL, (0, 0, -0.43), bev=0.06)
        rope = dict(color='#d8b47a', rough=0.8, bump=0.8, bscale=20)
        pts = [(-0.93, -1.1, 0)] + [(0.93 * math.cos(a), 0.93 * math.sin(a), 0) for a in [math.pi - math.pi * i / 14 for i in range(15)]] + [(0.93, -0.75, 0)]
        tube(pts, 0.13, rope)
        poly(rrect(0.5, 1.95, 0.24), 0.09, IRON, (0, 0.62, -0.44))
        poly(rrect(0.34, 1.75, 0.16), 0.09, BRASS, (0, 0.7, 0.36))
        torus(0.3, 0.1, STEEL, (0, 1.72, 0), (0, 90, 0))


def motor():
    with group((0, 0, 0.35), (0, 0, 12)):
        box((2.1, 1.5, 0.2), IRON, (0, 0, -0.35))
        for x in (-0.6, 0.6):
            box((0.3, 1.2, 0.4), IRON, (x, 0, -0.2))
        with group((-1.0, 0, 0.75), (0, 90, 0)):
            cyl(0.78, 1.7, TEAL, bev=0.08)
            for i in range(7):
                ring(0.88, 0.7, 0.09, TEAL, (0, 0, 0.3 + i * 0.18))
            cyl(0.6, 0.22, BRASS, (0, 0, -0.16), bev=0.07)
            cyl(0.62, 0.2, STEEL, (0, 0, 1.68), bev=0.06)
            cyl(0.14, 0.7, STEEL, (0, 0, 1.8))
            gear(0.42, 0.24, 9, BRASS, (0, 0, 2.05), hole=0.25)
        box((0.7, 0.55, 0.4), RED, (0, 0, 1.45), bev=0.08)
        cyl(0.1, 0.2, BRASS, (0.12, 0, 1.82))
        ball(0.12, dict(color='#ffd35a', emit=2.5), (-0.18, 0, 1.88))


# ------------------------------------------------------------ Holz
def cone():
    m = dict(color='#a86a38', color2='#7c4722', rough=0.6, bscale=3)
    with group((0, 0, 0.2), (0, 16, 0)):
        ball((0.55, 0.55, 1.0), '#5f3419', (0, 0, 0.95))
        for row in range(11):
            t = row / 10
            r = 0.72 * math.sin(math.pi * (0.16 + 0.78 * t)) + 0.06
            k = max(4, int(11 * r / 0.7))
            for i in range(k):
                a = 360 * (i + (row % 2) * 0.5) / k
                ra = math.radians(a)
                ball((0.23, 0.2, 0.075), m, (r * math.cos(ra), r * math.sin(ra), 0.1 + 1.85 * t), (0, -28 - 35 * t, a), n=16)


def twig():
    g = dict(color='#3f9a56', rough=0.55)
    g2 = dict(color='#69b95f', rough=0.55)
    with group((0, 0, 0.3), (52, 0, -32)):
        tube([(0, -1.4, 0), (0.05, -0.4, 0.05), (0, 0.6, 0), (0.05, 1.5, 0)], 0.09, BARK, radii=[1.4, 1.1, .9, .5])
        for sx, y0, ln in ((1, -0.5, 1.0), (-1, -0.2, 1.05), (1, 0.35, 0.8), (-1, 0.55, 0.7)):
            tube([(0, y0, 0), (sx * ln * .5, y0 + ln * 0.35, .05), (sx * ln, y0 + ln * 0.75, 0)], 0.05, BARK)
        stems = [((0, -0.7), (0.05, 1.6), 26)] + [((0, y0), (sx * ln, y0 + ln * .75), 13) for sx, y0, ln in ((1, -0.5, 1.0), (-1, -0.2, 1.05), (1, 0.35, 0.8), (-1, 0.55, 0.7))]
        for (x0, y0), (x1, y1), n in stems:
            ang = math.atan2(y1 - y0, x1 - x0)
            for i in range(n):
                t = (i + 0.5) / n
                for s in (-1, 1):
                    a = ang + s * 0.75
                    L = 0.4 * (1.15 - 0.5 * t)
                    x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                    tube([(x, y, 0.03), (x + L * math.cos(a), y + L * math.sin(a), random.uniform(0.02, 0.2))], 0.045, random.choice((g, g2)), smooth=False, radii=[1, .35])
        cone_at = ((-0.25, -0.65, 0.2), (0.28, -0.8, 0.2))
        for p in cone_at:
            ball(0.17, RED, p)


def _log(loc, rot, r=0.42, L=2.1):
    with group(loc, rot):
        cyl(r, L, BARK, (0, 0, -L / 2), bev=0.04)
        for z, s in ((L / 2 - 0.005, 1), (-L / 2 - 0.025, -1)):
            cyl(r * 0.86, 0.03, ENDW, (0, 0, z), bev=0.01)
            for k in (0.62, 0.38, 0.16):
                torus(r * k, 0.014, '#b9793f', (0, 0, z + (0.03 if s > 0 else 0)))


def logs():
    _log((-0.46, 0, 0.42), (90, 0, 24))
    _log((0.46, 0.2, 0.42), (90, 0, 24))
    _log((0, 0.1, 1.12), (90, 0, 24))


def planks():
    for i, (dx, r) in enumerate(((0, 0), (0.08, 5), (-0.06, -4))):
        for y in (-0.38, 0.38):
            box((2.7, 0.7, 0.24), woodm('#dda05c' if i % 2 else '#cf8d4c', '#b0703a'), (dx, y, i * 0.27), (0, 0, r), bev=0.05)
            for x in (-1.15, 1.15):
                cyl(0.05, 0.03, IRON, (x + dx, y, i * 0.27 + 0.235), bev=0.01)


def crate():
    w = OAK()
    box((1.7, 1.7, 1.6), woodm('#a5652e', '#83491f'), (0, 0, 0.06), bev=0.02)
    for z in (0.05, 0.6, 1.15):
        box((1.9, 1.9, 0.44), w, (0, 0, z), bev=0.05)
    for x in (-0.88, 0.88):
        for y in (-0.88, 0.88):
            box((0.34, 0.34, 1.68), woodm('#b9793f', '#8a5226', 'z'), (x, y, 0), bev=0.05)
    box((2.05, 2.05, 0.16), OAK(), (0, 0, 1.62), bev=0.05)
    for y in (-0.55, 0, 0.55):
        box((2.12, 0.42, 0.1), woodm('#dda05c', '#b0703a'), (0, y, 1.76), bev=0.04)
    poly(heart(0.42), 0.06, RED, (0, -1.0, 0.86), (90, 0, 0), bev=0.02)


def bench():
    for y in (-0.4, 0, 0.4):
        box((2.9, 0.34, 0.16), OAK(), (0, y, 0.92), bev=0.05)
    for x in (-1.1, 1.1):
        box((0.2, 1.0, 0.95), dict(TEAL), (x, 0, 0), bev=0.05)
        box((0.16, 0.16, 1.3), dict(TEAL), (x, 0.6, 0.95), (-10, 0, 0), bev=0.04)
    for z in (1.3, 1.74):
        box((2.9, 0.12, 0.34), OAK(), (0, 0.52 + (z - 1.2) * 0.17, z), (-10, 0, 0), bev=0.05)


def door():
    with group((0, 0, 0), (0, 0, 8)):
        fr = woodm('#8a5226', '#66391a', 'z')
        box((2.3, 0.3, 3.2), fr, (0, 0.05, 0), bev=0.06)
        for i, x in enumerate((-0.72, -0.24, 0.24, 0.72)):
            box((0.46, 0.2, 2.8), woodm('#36a08f', '#2a8778', 'z'), (x, -0.12, 0.12), bev=0.04)
        for z in (0.45, 2.3):
            box((1.8, 0.1, 0.26), woodm('#f0d9ae', '#dcbf8c'), (0, -0.26, z), bev=0.03)
        poly(heart(0.62), 0.08, dict(color='#ffd66b', emit=0.7), (0, -0.22, 1.75), (90, 0, 0), bev=0.02)
        ball(0.12, BRASS, (0.72, -0.36, 1.3))
        box((2.7, 0.6, 0.18), fr, (0, -0.05, 3.18), bev=0.05)
        poly([(-1.3, 0), (1.3, 0), (1.1, 0.26), (0.5, 0.34), (0, 0.28), (-0.6, 0.36), (-1.1, 0.24)], 0.55, SNOW, (0, 0.24, 3.34), (90, 0, 0), bev=0.12)
        box((2.6, 0.9, 0.12), mat('#8d97a8', 0.8, bump=.4), (0, -0.3, -0.1), bev=0.04)


# ------------------------------------------------------------ Kristall
def crystal(h, r, c, loc=(0, 0, 0), rot=(0, 0, 0), emit=0.35):
    m = mat(c, 0.1, coat=1, emit=emit * 0.55, sss=0.3)
    prof = [(0.0, 0), (r * 0.82, 0), (r, h * 0.68), (r * 0.0, h)]
    o = lathe(prof, m, loc, rot, n=6)
    for p in o.data.polygons:
        p.use_smooth = False
    b = o.modifiers.new('b', 'BEVEL')
    b.width = r * 0.06
    b.segments = 2
    return o


VIO, CYA, PINK = '#8d6bff', '#46c8f5', '#ff7fc4'
ROCK = dict(color='#7c8599', color2='#626b80', rough=0.85, bump=0.6, bscale=3)


def rock(r, loc=(0, 0, 0), m=ROCK, seed=0, squash=0.6):
    rnd = random.Random(seed)

    def f(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        for v in bm.verts:
            v.co *= rnd.uniform(0.86, 1.1)
            v.co = Vector((v.co.x * r, v.co.y * r, v.co.z * r * squash))
    o = add(_bm(f), m, loc)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


from lib import _bm  # noqa: E402


def shard():
    crystal(1.9, 0.55, CYA, (-0.6, 0, 0.5), (0, 58, -25))
    crystal(0.9, 0.3, CYA, (0.3, -0.9, 0.25), (0, 70, 40))


def crystal1():
    rock(0.85, (0, 0, 0.15), squash=0.4)
    crystal(2.3, 0.55, VIO, (0, 0, 0.2), (0, 7, 15))
    crystal(1.0, 0.27, VIO, (0.5, -0.25, 0.2), (0, 28, 0))


def crystal3():
    rock(1.25, (0, 0, 0.15), squash=0.4, seed=3)
    crystal(2.5, 0.52, VIO, (0, 0.1, 0.2), (0, 4, 15))
    crystal(1.8, 0.4, CYA, (0.6, 0, 0.2), (0, 26, -10))
    crystal(1.7, 0.4, PINK, (-0.6, -0.05, 0.2), (0, -26, 10))
    crystal(1.1, 0.3, CYA, (-0.15, -0.65, 0.2), (28, -4, 0))
    crystal(0.9, 0.26, VIO, (0.55, -0.6, 0.2), (30, 24, 0))


def orb():
    lathe([(0, 0), (0.85, 0), (0.9, 0.12), (0.5, 0.35), (0.42, 0.5), (0.62, 0.68), (0.5, 0.72), (0, 0.6)], BRASS, bev=0.02)
    ball(0.95, dict(color='#cbbdff', rough=0.03, trans=0.85, ior=1.12), (0, 0, 1.5))
    crystal(1.1, 0.34, VIO, (0, 0, 0.95), emit=1.6)
    crystal(0.7, 0.2, CYA, (0.25, -0.1, 0.95), (0, 25, 0), emit=1.6)
    crystal(0.7, 0.2, PINK, (-0.25, -0.1, 0.95), (0, -25, 0), emit=1.6)
    torus(0.66, 0.07, BRASS, (0, 0, 0.72))


def lantern():
    box((1.5, 1.5, 0.22), IRON, bev=0.06)
    box((1.2, 1.2, 0.14), BRASS, (0, 0, 0.2))
    for x in (-0.55, 0.55):
        for y in (-0.55, 0.55):
            box((0.12, 0.12, 1.5), IRON, (x, y, 0.3), bev=0.02)
    box((1.0, 1.0, 1.4), dict(color='#d9ceff', rough=0.05, trans=0.92, ior=1.05), (0, 0, 0.34), bev=0.02)
    crystal(1.15, 0.33, VIO, (0, 0, 0.36), (0, 0, 15), emit=2.4)
    lathe([(0, 0.75), (0.2, 0.7), (1.15, 0.05), (1.15, 0), (0, 0)], IRON, (0, 0, 1.78), (0, 0, 45), n=4, bev=0.04)
    torus(0.32, 0.07, BRASS, (0, 0, 2.75), (90, 0, 0))


def signal():
    cyl(0.8, 0.2, IRON, bev=0.06)
    cyl(0.16, 1.1, dict(color='#fbeed2', rough=0.4), (0, 0, 0.2))
    cyl(0.17, 0.3, RED, (0, 0, 0.6))
    poly(rrect(1.35, 2.3, 0.62, 10), 0.3, dict(color='#1f3a5f', rough=0.35, coat=0.7), (0, 0.15, 2.35), (90, 0, 0), bev=0.07)
    for z, c in ((2.95, VIO), (1.8, CYA)):
        cyl(0.44, 0.16, IRON, (0, -0.1, z), (90, 0, 0), bev=0.03)
        ball((0.36, 0.2, 0.36), dict(color=c, rough=0.1, emit=2.2, coat=1), (0, -0.26, z))
        lathe([(0.46, 0), (0.5, 0.55), (0.46, 0.55), (0.42, 0)], IRON, (0, -0.2, z), (90, 0, 0), n=40)


def chandelier():
    cyl(0.07, 0.9, BRASS, (0, 0, 2.3))
    torus(0.2, 0.06, BRASS, (0, 0, 3.3), (90, 0, 0))
    lathe([(0, 2.4), (0.35, 2.3), (0.2, 1.9), (0.42, 1.5), (0.2, 1.1), (0, 1.0)], BRASS)
    torus(1.35, 0.09, BRASS, (0, 0, 1.45))
    for i in range(6):
        a = TAU * i / 6
        c, s = math.cos(a), math.sin(a)
        tube([(0.2 * c, 0.2 * s, 1.5), (0.8 * c, 0.8 * s, 1.15), (1.35 * c, 1.35 * s, 1.45)], 0.055, BRASS)
        cyl(0.17, 0.1, BRASS, (1.35 * c, 1.35 * s, 1.5))
        crystal(0.75, 0.17, (VIO, CYA, PINK)[i % 3], (1.35 * c, 1.35 * s, 1.58), emit=1.8)
        crystal(0.62, 0.13, (CYA, PINK, VIO)[i % 3], (1.35 * c, 1.35 * s, 1.38), (180, 0, 0), emit=0.6)
    crystal(1.1, 0.27, VIO, (0, 0, 1.12), (180, 0, 0), emit=0.8)


# ------------------------------------------------------------ Kakao
def bean():
    def one(loc, rot, s=1):
        with group(loc, rot, s):
            ball((0.62, 1.0, 0.45), dict(color='#7a4222', rough=0.35, coat=0.4), n=40)
            tube([(0, -0.92, 0.12), (0.1, -0.45, 0.42), (-0.06, 0.1, 0.48), (0.05, 0.6, 0.38), (0, 0.92, 0.12)], 0.06, '#3e1e0d')
    one((-0.45, 0, 0.45), (0, -10, 35))
    one((0.75, -0.35, 0.36), (0, 14, -28), 0.78)


def choc():
    with group((0, 0, 0.15), (28, 0, -24)):
        box((1.9, 2.7, 0.18), CHOC, bev=0.05)
        for i in range(3):
            for j in range(4):
                if (i, j) == (2, 3):
                    continue
                box((0.52, 0.56, 0.17), CHOC2, (-0.6 + i * 0.6, -0.97 + j * 0.65, 0.17), bev=0.07)
        box((2.02, 1.25, 0.32), dict(color='#e8493f', rough=0.35, coat=0.3), (0, -0.8, -0.04), bev=0.03)
        box((2.04, 0.18, 0.34), BRASS, (0, -0.2, -0.05), bev=0.03)
        poly(star(0.34, 0.15, 6), 0.05, CREAM, (0, -0.85, 0.28), bev=0.015)


def _mug(m, s=1.0, h=1.5):
    lathe([(0, 0), (0.75, 0), (0.86, 0.08), (0.92, h), (0.86, h + 0.05), (0.8, h), (0.76, 0.2), (0, 0.15)], m)
    tube([(0.86, 0, h * 0.82), (1.3, 0, h * 0.85), (1.45, 0, h * 0.5), (1.25, 0, h * 0.2), (0.84, 0, h * 0.24)], 0.11, m)


def mug():
    m = mat('#e8493f', 0.25, coat=0.8)
    _mug(m)
    cyl(0.81, 0.04, dict(color='#7a4222', rough=0.4), (0, 0, 1.36), bev=0)
    ring(0.925, 0.87, 0.2, CREAM, (0, 0, 0.55), bev=0.02)
    for x, y in ((-0.25, -0.2), (0.25, 0.05), (-0.1, 0.35)):
        cyl(0.18, 0.2, CREME, (x, y, 1.36), (8, 5, 0), bev=0.06)


def swirl(r, z, m=CREME, turns=3):
    pts, rad = [], []
    n = 60
    for i in range(n + 1):
        t = i / n
        pts.append((r * (1 - t) * math.cos(t * TAU * turns), r * (1 - t) * math.sin(t * TAU * turns), z + t * r * 1.5))
        rad.append(1.15 - 0.8 * t)
    tube(pts, r * 0.42, m, radii=rad)


def creammug():
    lathe([(0, 0), (0.7, 0), (0.72, 0.1), (0.25, 0.25), (0.22, 0.45), (0.5, 0.62), (0, 0.62)], dict(color='#cfeaf7', rough=0.1, coat=1))
    lathe([(0, 0.55), (0.55, 0.62), (0.74, 0.82), (0.84, 1.5)], dict(color='#6b3a1e', rough=0.15, coat=1))
    lathe([(0.84, 1.5), (0.88, 1.95), (0.9, 2.2), (0.8, 2.2), (0, 2.1)], dict(color='#b27a4e', rough=0.15, coat=1))
    swirl(0.72, 2.15)
    cyl(0.1, 1.5, dict(color='#e8493f', rough=0.4), (0.3, 0.2, 2.2), (0, 18, 0))
    for i in range(12):
        a = random.uniform(0, TAU)
        ball(0.05, CHOC, (0.55 * math.cos(a), 0.55 * math.sin(a), 2.55 + random.uniform(0, 0.15)), n=10)
    ball(0.17, RED, (0, 0, 3.32))


def jug():
    m = mat('#fbeed2', 0.25, coat=0.8)
    lathe([(0, 0), (0.95, 0), (1.15, 0.5), (1.1, 1.2), (0.72, 1.9), (0.68, 2.1), (0.62, 2.1), (0.6, 1.8), (0, 1.7)], m)
    ring(1.16, 0.95, 0.26, RED, (0, 0, 0.6), bev=0.03)
    for i in range(10):
        a = TAU * i / 10
        poly(heart(0.13), 0.03, CREAM, (1.155 * math.cos(a), 1.155 * math.sin(a), 0.73), (90, 0, math.degrees(a) + 90), bev=0.005)
    tube([(-1.0, 0, 0.9), (-1.45, 0, 1.25), (-1.6, 0, 1.85)], 0.2, m, radii=[1.4, 1, 0.75])
    tube([(0.75, 0, 1.75), (1.55, 0, 1.8), (1.65, 0, 0.9), (1.1, 0, 0.6)], 0.12, m)
    lathe([(0.74, 0), (0.7, 0.12), (0.2, 0.35), (0, 0.36)], RED, (0, 0, 2.08))
    ball(0.16, BRASS, (0, 0, 2.55))


def cake():
    cyl(1.55, 0.1, CREAM, bev=0.04)
    cyl(1.25, 0.42, CHOC2, (0, 0, 0.1), bev=0.06)
    cyl(1.27, 0.12, CREME, (0, 0, 0.5), bev=0.05)
    cyl(1.25, 0.42, CHOC2, (0, 0, 0.62), bev=0.06)
    cyl(1.3, 0.2, CHOC, (0, 0, 1.0), bev=0.09)
    for i in range(16):
        a = TAU * i / 16
        L = random.uniform(0.25, 0.6)
        tube([(1.27 * math.cos(a), 1.27 * math.sin(a), 1.1), (1.31 * math.cos(a), 1.31 * math.sin(a), 1.1 - L)], 0.1, CHOC)
    for i in range(8):
        a = TAU * i / 8
        with group((0.95 * math.cos(a), 0.95 * math.sin(a), 1.2), scale=0.36):
            swirl(0.6, 0.1)
        ball(0.12, RED, (0.95 * math.cos(a), 0.95 * math.sin(a), 1.62))
    poly(star(0.42, 0.19, 5), 0.12, BRASS, (0, 0, 1.25), (70, 0, -20), bev=0.03)


def fountain():
    cyl(1.35, 0.35, IRON, bev=0.1)
    cyl(1.38, 0.12, BRASS, (0, 0, 0.3), bev=0.04)
    c = dict(color='#7a4222', rough=0.12, coat=1)
    lathe([(0, 0.4), (1.25, 0.42), (1.4, 0.75), (1.3, 0.75), (1.2, 0.62), (0, 0.6)], STEEL)
    cyl(1.24, 0.06, c, (0, 0, 0.62), bev=0.02)
    cyl(0.2, 2.6, STEEL, (0, 0, 0.5))
    for z, r in ((1.35, 0.95), (2.1, 0.68), (2.75, 0.42)):
        lathe([(0.1, z + 0.18), (r * 0.7, z + 0.13), (r, z), (r * 1.06, z - 0.12), (r * 1.02, z - 0.66), (r * 0.98, z - 0.66), (r * 0.96, z - 0.1), (0.1, z)], c)
    ball((0.26, 0.26, 0.22), c, (0, 0, 3.05))
    for i in range(5):
        a = TAU * i / 5 - 1.2
        ball(0.17, RED, (1.62 * math.cos(a), 1.62 * math.sin(a), 0.14))


# ------------------------------------------------------------ Wolle
WOOL = dict(color='#fdf6ea', rough=0.95, sheen=0.5, bump=0.8, bscale=12, sss=0.15)


def yarnm(c):
    return dict(color=c, rough=0.9, sheen=0.4, bump=0.9, bscale=26)


def fluff(r, loc=(0, 0, 0), k=26, m=WOOL, squash=0.8, seed=2):
    rnd = random.Random(seed)
    ball((r * .85, r * .85, r * .85 * squash), m, loc)
    for i in range(k):
        z = 1 - 2 * (i + 0.5) / k
        a = i * 2.39996
        q = math.sqrt(1 - z * z)
        s = r * rnd.uniform(0.3, 0.42)
        ball(s, m, (loc[0] + r * .78 * q * math.cos(a), loc[1] + r * .78 * q * math.sin(a), loc[2] + r * .78 * z * squash), n=16)


def flock():
    fluff(0.95, (0, 0, 0.8))
    fluff(0.5, (1.05, -0.4, 0.42), 16, seed=5)


def ballyarn(loc=(0, 0, 0), r=1.0, c='#f07a4b', tail=True, seed=1):
    m = yarnm(c)
    rnd = random.Random(seed)
    with group((loc[0], loc[1], loc[2] + r), (20, 25, 0)):
        ball(r * 0.93, m)
        for axis in ((0, 0, 0), (75, 20, 0), (60, 100, 0), (35, -50, 40)):
            with group(rot=axis):
                for i in range(-4, 5):
                    z = i * r * 0.115
                    torus(math.sqrt(r * r * 0.96 - z * z), r * 0.062, m, (0, 0, z), (rnd.uniform(-3, 3), rnd.uniform(-3, 3), 0))
    if tail:
        tube([(loc[0] + r * .6, loc[1] - r * .4, 0.1), (loc[0] + r * 1.3, loc[1] - r * .9, 0.07), (loc[0] + r * 1.7, loc[1] - r * .3, 0.07), (loc[0] + r * 1.45, loc[1] + .1, 0.07)], r * 0.065, m)


def yarn():
    ballyarn()


def socks():
    def sock(loc, rot, c):
        m = yarnm(c)
        w = yarnm('#fdf6ea')
        with group(loc, rot):
            tube([(0, 0, 2.2), (0, 0, 1.4), (0, 0, 0.75), (0.12, 0, 0.35), (0.55, 0, 0.3), (1.05, 0, 0.3)], 0.37, m, radii=[1, 1, 1, 1.12, 1, 0.92])
            ball((0.4, 0.36, 0.33), w, (1.08, 0, 0.32))
            ball((0.36, 0.38, 0.36), w, (0.0, 0, 0.38))
            cyl(0.44, 0.42, w, (0, 0, 1.95), bev=0.12)
            for z in (1.2, 1.5):
                torus(0.375, 0.05, w, (0, 0, z))
    sock((-0.35, 0.35, 0), (0, 0, -30), '#2f9e9a')
    sock((0.2, -0.5, 0), (0, 8, -30), '#2f9e9a')


def beanie():
    m = yarnm('#f07a4b')
    lathe([(1.1, 0.3), (1.12, 0.7), (0.98, 1.25), (0.62, 1.72), (0, 1.95)], m)
    for i in range(22):
        a = TAU * i / 22
        c, s = math.cos(a), math.sin(a)
        tube([(1.12 * c, 1.12 * s, 0.5), (1.13 * c, 1.13 * s, 0.8), (0.98 * c, 0.98 * s, 1.3), (0.6 * c, 0.6 * s, 1.75), (0.1 * c, 0.1 * s, 1.95)], 0.085, m, radii=[1, 1, 1, .8, .3])
    w = yarnm('#fdf6ea')
    for i in range(30):
        a = TAU * i / 30
        tube([(1.2 * math.cos(a), 1.2 * math.sin(a), 0.08), (1.24 * math.cos(a), 1.24 * math.sin(a), 0.36), (1.2 * math.cos(a), 1.2 * math.sin(a), 0.64)], 0.135, w)
    fluff(0.46, (0, 0, 2.2), 22, squash=1)


def scarf():
    def spiral(n, turns, r0, r1):
        return [((r0 + (r1 - r0) * i / n) * math.cos(i / n * TAU * turns), (r0 + (r1 - r0) * i / n) * math.sin(i / n * TAU * turns)) for i in range(n + 1)]
    pts = spiral(120, 3.2, 0.18, 1.0)
    pts += [(1.3, 0.3), (1.9, 0.0)] if False else []
    cols = ['#d6402f', '#fdf6ea', '#d6402f', '#fdf6ea', '#d6402f']
    for i, c in enumerate(cols):
        tube([(x, y, 0.14 + i * 0.25) for x, y in pts], 0.135, yarnm(c))
    x, y = pts[-1]
    for i, c in enumerate(cols):
        z = 0.14 + i * 0.25
        tube([(x, y, z), (x + 0.1, y - 0.7, z), (x + 0.3, y - 1.3, max(0.1, z - 0.1))], 0.135, yarnm(c))
        tube([(x + 0.3, y - 1.3, max(0.1, z - 0.1)), (x + 0.42, y - 1.75, max(0.08, z - 0.2))], 0.07, yarnm('#d6402f'))


def _pillow(c, c2, s=2.2, h=0.9):
    def f(bm):
        bmesh.ops.create_grid(bm, x_segments=20, y_segments=20, size=1)
    top = _bm(f)
    me = bpy.data.meshes.new('p')
    vs, fs = [], []
    n = 21
    for sgn in (1, -1):
        base = len(vs)
        for i in range(n):
            for j in range(n):
                u, v = i / (n - 1) * 2 - 1, j / (n - 1) * 2 - 1
                k = (1 - u ** 4) * (1 - v ** 4)
                pin = 1 - 0.10 * (1 - abs(v) ** 2) * abs(u) ** 3
                pin2 = 1 - 0.10 * (1 - abs(u) ** 2) * abs(v) ** 3
                vs.append((u * s / 2 * pin, v * s / 2 * pin2, sgn * h / 2 * k ** 0.45))
        for i in range(n - 1):
            for j in range(n - 1):
                q = (base + i * n + j, base + (i + 1) * n + j, base + (i + 1) * n + j + 1, base + i * n + j + 1)
                fs.append(q if sgn > 0 else q[::-1])
    me.from_pydata(vs, [], fs)
    add(me, yarnm(c))
    e = s / 2
    edge = []
    for t in range(40):
        a = t / 40
        u, v = ((a * 8 - 1, -1) if a < .25 else (1, (a - .25) * 8 - 1) if a < .5 else (1 - (a - .5) * 8, 1) if a < .75 else (-1, 1 - (a - .75) * 8))
        edge.append((u * e * (1 - 0.10 * (1 - v * v) * abs(u) ** 3), v * e * (1 - 0.10 * (1 - u * u) * abs(v) ** 3), 0))
    tube(edge, 0.07, yarnm(c2), closed=True)


def pillow():
    with group((0, 0, 1.1), (62, 0, -16)):
        _pillow('#3f79c2', '#fdf6ea')
        for r, k in ((0.62, 6),):
            for i in range(k):
                a = TAU * i / k
                tube([(0, 0, 0.47), (0.35 * math.cos(a), 0.35 * math.sin(a), 0.45), (r * math.cos(a), r * math.sin(a), 0.4)], 0.045, yarnm('#fdf6ea'))
                for s in (-0.5, 0.5):
                    tube([(0.36 * math.cos(a), 0.36 * math.sin(a), 0.455), (0.55 * math.cos(a + s), 0.55 * math.sin(a + s), 0.43)], 0.035, yarnm('#fdf6ea'))
        ball(0.11, BRASS, (0, 0, 0.5))


def blankets():
    cs = [('#d6402f', '#fdf6ea'), ('#2f9e9a', '#fbd37a'), ('#f0a63c', '#fdf6ea')]
    for i, (c, c2) in enumerate(cs):
        z = i * 0.56
        with group((0, 0, z), (0, 0, (-4, 5, -2)[i])):
            for k in range(2):
                box((2.5, 1.9, 0.27), yarnm(c), (0, 0, k * 0.27), bev=0.13, seg=5)
            cyl(0.27, 2.5, yarnm(c), (-1.25, -0.88, 0.27), (0, 90, 0), bev=0.08)
            for x in (-0.8, -0.55, 0.55, 0.8):
                cyl(0.283, 0.12, yarnm(c2), (x - .06, -0.88, 0.27), (0, 90, 0), bev=0.02)
                box((0.12, 1.86, 0.03), yarnm(c2), (x, 0.05, 0.525), bev=0.01)
    with group((0, 0, 1.68), scale=0.42):
        ballyarn(c='#b18cff', tail=False)


# ------------------------------------------------------------ Optik
LENS = dict(color='#8fdcff', rough=0.03, coat=1, emit=0.18)


def lens():
    with group((0, 0, 1.0), (62, 0, -20)):
        ball((0.95, 0.95, 0.26), LENS, n=48)
        torus(0.97, 0.1, BRASS)


def loupe():
    with group((0, 0, 1.2), (60, -38, 0)):
        ball((0.85, 0.85, 0.18), LENS, (0, 0.55, 0), n=48)
        torus(0.9, 0.12, BRASS, (0, 0.55, 0))
        cyl(0.13, 0.35, BRASS, (0, -0.4, 0), (90, 0, 0))
        cyl(0.18, 1.3, dict(color='#7a3d8f', rough=0.3, coat=0.8), (0, -0.7, 0), (90, 0, 0), bev=0.08, r2=0.23)
        ball(0.14, BRASS, (0, -2.03, 0))


def glasses():
    with group((0, 0, 0.75), (78, 0, -14)):
        for x in (-0.85, 0.85):
            torus(0.66, 0.1, dict(color='#7a3d8f', rough=0.25, coat=1), (x, 0, 0))
            ball((0.62, 0.62, 0.08), LENS, (x, 0, 0), n=40)
            s = 1 if x > 0 else -1
            tube([(x + s * 0.66, 0.15, 0), (x + s * 0.78, 0.2, -0.2), (x + s * 0.72, 0.2, -1.3), (x + s * 0.66, -0.25, -1.9)], 0.07, dict(color='#7a3d8f', rough=0.25, coat=1))
        tube([(-0.25, 0.15, 0), (0, 0.32, 0.05), (0.25, 0.15, 0)], 0.08, BRASS)


def binocs():
    b = dict(color='#1f3a5f', rough=0.35, coat=0.5)
    with group((0, 0, 0.62), (0, 0, -20)):
        for x in (-0.58, 0.58):
            with group((x, 0, 0), (90, 0, 0)):
                cyl(0.42, 1.0, b, (0, 0, -0.9), r2=0.5, bev=0.05)
                cyl(0.56, 0.7, b, (0, 0, 0.1), bev=0.07)
                torus(0.52, 0.08, BRASS, (0, 0, 0.8))
                ball((0.46, 0.46, 0.12), LENS, (0, 0, 0.8))
                cyl(0.38, 0.3, DARK, (0, 0, -1.18), bev=0.06)
                torus(0.45, 0.05, BRASS, (0, 0, -0.1))
        box((0.5, 0.7, 0.24), BRASS, (0, 0, 0.05), bev=0.06)
        cyl(0.17, 0.7, IRON, (0, 0.35, 0.32), (90, 0, 0), n=16)


def spyglass():
    with group((0, 0, 1.0), (90, 0, -48)):
        with group(rot=(22, 0, 0)):
            cyl(0.6, 1.3, woodm('#8a4a24', '#5f2f14', 'z'), (0, 0, 0.5), bev=0.04)
            cyl(0.48, 1.0, BRASS, (0, 0, -0.45), bev=0.04)
            cyl(0.36, 1.0, BRASS, (0, 0, -1.35), bev=0.04)
            for r, z in ((0.63, 0.52), (0.66, 1.78), (0.52, -0.42), (0.4, -1.33)):
                torus(r, 0.08, BRASS, (0, 0, z))
            ball((0.58, 0.58, 0.14), LENS, (0, 0, 1.8))


def telescope(s=1.0, body='#1f5f8f'):
    for i in range(3):
        a = TAU * i / 3 + 0.5
        tube([(0.12 * math.cos(a), 0.12 * math.sin(a), 1.7), (0.95 * math.cos(a), 0.95 * math.sin(a), 0.05)], 0.09, woodm('#b9793f', '#8a5226', 'z'), smooth=False)
        ball(0.12, BRASS, (0.95 * math.cos(a), 0.95 * math.sin(a), 0.1))
    cyl(0.25, 0.35, BRASS, (0, 0, 1.6), bev=0.05)
    with group((0, 0, 2.15), (0, 58, -150)):
        cyl(0.42, 2.3, dict(color=body, rough=0.3, coat=0.8), (0, 0, -1.05), bev=0.05)
        cyl(0.5, 0.35, BRASS, (0, 0, 1.15), bev=0.06)
        ball((0.42, 0.42, 0.1), LENS, (0, 0, 1.5))
        cyl(0.25, 0.5, BRASS, (0, 0, -1.45), bev=0.05)
        cyl(0.17, 0.3, DARK, (0, 0, -1.7), bev=0.03)
        for z in (-0.7, 0.5):
            torus(0.43, 0.06, BRASS, (0, 0, z))
        cyl(0.1, 0.9, BRASS, (-0.6, 0, -0.9), bev=0.02)
        for i, (x, y) in enumerate(((0.3, 0.32), (-0.05, 0.42))):
            poly(star(0.1, 0.045), 0.02, dict(color='#ffd66b', emit=1), (x, -y, 0.0 + i * .4), (90, 0, 40), bev=0)


# ------------------------------------------------------------ Generatoren
def cart(lv):
    body = (dict(color='#a4633f', color2='#7e8794', rough=0.6, metal=0.2, bscale=2), TEAL, RED)[lv - 1]
    trim = (IRON, STEEL, BRASS)[lv - 1]
    w = woodm('#8a5226', '#66391a', 'y')
    for x in (-1.1, 0, 1.1):
        box((0.35, 2.2, 0.14), w, (x, 0, 0))
    for y in (-0.62, 0.62):
        box((3.1, 0.12, 0.14), STEEL, (0, y, 0.14), bev=0.02)
        for x in (-0.65, 0.65):
            cyl(0.34, 0.16, trim, (x, y + 0.08, 0.6), (90, 0, 0), bev=0.04)
            cyl(0.12, 0.24, STEEL, (x, y + 0.12, 0.6), (90, 0, 0), bev=0.02)
    v = []
    for (sx, sy, z) in ((0.95, 0.6, 0.7), (1.35, 0.95, 1.9), (1.22, 0.82, 1.9), (0.85, 0.5, 0.85)):
        v += [(-sx, -sy, z), (sx, -sy, z), (sx, sy, z), (-sx, sy, z)]
    f = [(3, 2, 1, 0), (12, 13, 14, 15)]
    for r in range(3):
        for i in range(4):
            f.append((r * 4 + i, r * 4 + (i + 1) % 4, r * 4 + 4 + (i + 1) % 4, r * 4 + 4 + i))
    me = bpy.data.meshes.new('b')
    me.from_pydata(v, [], f)
    add(me, body, bev=0.05)
    tube([(-1.35, -0.95, 1.92), (1.35, -0.95, 1.92), (1.35, 0.95, 1.92), (-1.35, 0.95, 1.92)], 0.09, trim, smooth=False, closed=True)
    for x in (-0.75, 0, 0.75):
        ball(0.08, trim, (x, -0.8, 1.4))
    gear(0.52, 0.2, 9, BRASS, (-0.6, -0.1, 1.95), (55, 10, 0), hole=0.22)
    gear(0.45, 0.2, 8, COPPER if lv > 1 else IRON, (0.55, 0.1, 1.95), (40, -25, 0), hole=0.22)
    ring(hexr(0.36), 0.18, 0.2, STEEL, (0.1, -0.45, 1.98), (30, 20, 0))
    if lv > 1:
        tube([(0.3 * math.cos(t), 0.3 * math.sin(t), t * 0.055) for t in [i * 0.3 for i in range(90)]][:60], 0.05, COPPER, (0.1, 0.35, 1.9), (-10, 15, 0))
    if lv > 2:
        gear(0.6, 0.22, 10, BRASS, (0.0, 0.3, 2.35), (70, 0, 10), hole=0.22)
        poly(star(0.28, 0.12), 0.08, BRASS, (0, -0.83, 1.35), (110, 0, 0), bev=0.02)


def stump(lv):
    lathe([(0, 0), (1.45, 0), (1.15, 0.35), (1.0, 0.9), (1.02, 1.25), (0, 1.25)], BARK)
    cyl(0.93, 0.04, ENDW, (0, 0, 1.24), bev=0.01)
    for k in (0.72, 0.5, 0.3, 0.12):
        torus(k, 0.018, '#b9793f', (0, 0, 1.285))
    for a in (20, 130, 215, 300):
        ra = math.radians(a)
        tube([(0.9 * math.cos(ra), 0.9 * math.sin(ra), 0.5), (1.3 * math.cos(ra), 1.3 * math.sin(ra), 0.18), (1.75 * math.cos(ra), 1.75 * math.sin(ra), 0.05)], 0.22, BARK, radii=[1.2, 1, 0.4])
    with group((-0.1, 0, 1.25), (0, 28, -25)):
        cyl(0.1, 2.2, (woodm('#dda05c', '#b0703a', 'z'), woodm('#c4472f', '#a03520', 'z'), woodm('#138a8c', '#0f6d70', 'z'))[lv - 1], (0.0, 0, -0.1), bev=0.04)
        poly([(-0.15, -0.22), (0.5, -0.42), (0.62, 0), (0.5, 0.42), (-0.15, 0.22), (-0.4, 0.16), (-0.4, -0.16)], 0.2, BRASS if lv == 3 else STEEL, (-0.05, 0.1, 0.12), (90, 90, 0), bev=0.05)
    ball((0.5, 0.35, 0.16), dict(color='#6fb14c', rough=0.9, bump=1, bscale=10), (0.95, -0.75, 0.32))
    if lv > 1:
        with group((1.35, -1.35, 0), scale=0.72):
            _log((0, 0, 0.42), (90, 0, 70), L=1.5)
    if lv > 2:
        for x, y, s in ((-1.15, -0.95, 1), (-0.8, -1.3, 0.7)):
            cyl(0.12 * s, 0.45 * s, CREAM, (x, y, 0), bev=0.03)
            lathe([(0.42 * s, 0), (0.36 * s, 0.2 * s), (0, 0.36 * s), ], RED, (x, y, 0.4 * s))
            for a in (0, 2, 4):
                ball(0.05 * s, CREAM, (x + 0.22 * s * math.cos(a), y + 0.22 * s * math.sin(a), 0.68 * s), n=10)


def oven(lv):
    b = (dict(color='#4b5563', rough=0.45, metal=0.4), dict(color='#d6402f', rough=0.3, coat=0.8), dict(color='#2a8778', rough=0.25, coat=1))[lv - 1]
    t = (IRON, BRASS, BRASS)[lv - 1]
    for x in (-0.85, 0.85):
        for y in (-0.6, 0.6):
            cyl(0.1, 0.35, t, (x, y, 0), r2=0.16)
    box((2.2, 1.7, 1.55), b, (0, 0, 0.32), bev=0.12)
    box((2.45, 1.95, 0.16), t if lv > 1 else IRON, (0, 0, 1.85), bev=0.06)
    poly(rrect(1.3, 0.95, 0.22), 0.1, IRON, (0, -0.84, 1.1), (90, 0, 0), bev=0.03)
    poly(rrect(1.02, 0.68, 0.16), 0.06, dict(color='#ff8420', emit=0.9), (0, -0.92, 1.1), (90, 0, 0), bev=0.01)
    for x in (-0.3, 0, 0.3):
        box((0.05, 0.05, 0.7), IRON, (x, -0.99, 0.75), bev=0.01)
    ball(0.09, BRASS, (0.75, -0.98, 1.1))
    cyl(0.24, 1.5, b, (0.72, 0.5, 2.0), bev=0.02)
    cyl(0.32, 0.14, t, (0.72, 0.5, 3.4), bev=0.04)
    with group((-0.35, -0.1, 2.0), scale=0.62):
        lathe([(0, 0), (0.95, 0), (1.05, 0.2), (1.0, 1.0), (1.08, 1.08), (0.95, 1.08), (0.9, 0.9), (0, 0.85)], COPPER)
        cyl(0.93, 0.05, dict(color='#7a4222', rough=0.1, coat=1), (0, 0, 0.88), bev=0)
        for s in (-1, 1):
            torus(0.2, 0.07, COPPER, (s * 1.12, 0, 0.75), (90, 0, 0))
        tube([(0.1, 0, 0.8), (0.5, 0.3, 1.9)], 0.07, OAK('z'), smooth=False)
    if lv > 1:
        for x in (-0.75, 0.75):
            ball(0.09, BRASS, (x, -0.86, 0.5))
    if lv > 2:
        for i in range(7):
            poly(heart(0.13), 0.04, CREAM, (-0.9 + i * 0.3, -0.86, 1.72), (90, 0, 0), bev=0.01)
        with group((-0.95, -0.55, 2.0), scale=0.3):
            _mug(mat('#fbeed2', 0.25, coat=0.8))


def sheep(lv):
    fluff(1.05, (0, 0.2, 1.35), 46, squash=0.85)
    k = dict(color='#4a3a38', rough=0.6)
    for x in (-0.5, 0.5):
        for y in (-0.3, 0.75):
            cyl(0.15, 0.7, k, (x, y, 0), bev=0.05)
    with group((0, -0.95, 1.75), (12, 0, 0)):
        ball((0.5, 0.46, 0.58), k, (0, 0, 0))
        ball((0.36, 0.3, 0.28), dict(color='#6b5552', rough=0.6), (0, -0.25, -0.26))
        for s in (-1, 1):
            ball((0.14, 0.07, 0.17), '#ffffff', (s * 0.2, -0.40, 0.12))
            ball((0.08, 0.05, 0.11), dict(color='#17131a', rough=0.1, coat=1), (s * 0.18, -0.455, 0.11))
            ball(0.03, dict(color='#ffffff', emit=1), (s * 0.18 - 0.03, -0.505, 0.16), n=10)
            ball((0.32, 0.1, 0.15), k, (s * 0.65, 0.02, 0.2), (0, s * 22, 0))
            ball(0.035, '#17131a', (s * 0.09, -0.53, -0.18), n=10)
        tube([(-0.12, -0.52, -0.34), (0, -0.55, -0.4), (0.12, -0.52, -0.34)], 0.022, '#17131a')
    fluff(0.42, (0, -0.75, 2.32), 18, seed=9)
    if lv > 1:
        torus(0.56, 0.15, yarnm('#d6402f'), (0, -0.75, 1.22), (32, 0, 0))
        lathe([(0.24, 0), (0.2, 0.22), (0.08, 0.32), (0, 0.33)], BRASS, (0, -1.32, 0.75))
    if lv > 2:
        with group((0, -0.72, 2.45), (-8, 10, 0), 0.42):
            beanie()


def geode(lv):
    s = (0.9, 1.0, 1.1)[lv - 1]
    inner = mat((CYA, VIO, PINK)[lv - 1], 0.15, coat=1, emit=0.3)
    with group((0, 0, 1.25 * s), (68, 0, -14), s):
        lathe([(0, -1.2), (0.7, -1.02), (1.15, -0.5), (1.32, 0), (1.2, 0.04), (1.02, -0.05), (0.75, -0.5), (0, -0.75)], ROCK, n=22, bev=0.03)
        torus(1.12, 0.07, dict(color='#f0e6ff', rough=0.3), (0, 0, 0.0))
        ball((0.95, 0.95, 0.4), inner, (0, 0, -0.45))
        rnd = random.Random(4)
        n = (14, 22, 30)[lv - 1]
        for i in range(n):
            q = math.sqrt((i + 0.3) / n) * 0.92
            a = i * 2.39996
            crystal(rnd.uniform(0.45, 0.75) * (1.35 - q * 0.6), rnd.uniform(0.13, 0.2), rnd.choice([(CYA, CYA, VIO), (VIO, VIO, CYA), (PINK, VIO, CYA)][lv - 1]),
                    (q * math.cos(a), q * math.sin(a), -0.4 + 0.25 * q), (-math.sin(a) * q * -22, -math.cos(a) * q * 22, 0), emit=0.5)
    rock(0.45, (1.15 * s, -0.7, 0.2), seed=7)
    rock(0.3, (-1.1 * s, -0.8, 0.14), seed=8)
    if lv > 1:
        crystal(0.9, 0.24, CYA, (1.15, -0.75, 0.3), (10, 15, 0))
    if lv > 2:
        crystal(0.8, 0.22, VIO, (-1.15, -0.85, 0.2), (10, -15, 0))


def optcase(lv):
    c = (dict(color='#8a5a33', rough=0.6, color2='#74482a'), dict(color='#7a3d8f', rough=0.45, coat=0.4), dict(color='#1f3a5f', rough=0.35, coat=0.8))[lv - 1]
    inn = dict(color='#c9455c', rough=0.95, sheen=0.6)
    box((2.6, 1.7, 0.75), c, bev=0.1)
    box((2.35, 1.45, 0.1), inn, (0, 0, 0.72), bev=0.02)
    with group((0, 0.85, 0.75), (-14, 0, 0)):
        box((2.6, 0.45, 1.7), c, (0, 0.1, 0), bev=0.1)
        box((2.3, 0.1, 1.4), inn, (0, -0.12, 0.15), bev=0.03)
        for x, z, r in ((-0.65, 0.85, 0.4), (0.4, 1.05, 0.28), (0.85, 0.5, 0.2)):
            with group((x, -0.2, z), (90, 0, 0)):
                ball((r, r, 0.1), LENS)
                torus(r, 0.06, BRASS)
    for x in (-1.2, 1.2):
        for y in (-0.76, 0.76):
            box((0.3, 0.3, 0.8), BRASS, (x, y, -0.02), bev=0.05)
    box((0.35, 0.12, 0.3), BRASS, (0, -0.86, 0.4), bev=0.04)
    with group((-0.55, -0.1, 1.05), (90, 0, 68), 0.42):
        cyl(0.6, 1.3, dict(TEAL), (0, 0, 0.2), bev=0.05)
        cyl(0.45, 1.0, BRASS, (0, 0, -0.75), bev=0.05)
        torus(0.6, 0.1, BRASS, (0, 0, 1.45))
        ball((0.55, 0.55, 0.15), LENS, (0, 0, 1.5))
    with group((0.75, -0.2, 0.95), (60, 0, 10), 0.45):
        ball((0.85, 0.85, 0.2), LENS)
        torus(0.9, 0.12, BRASS)
    if lv > 1:
        gear(0.24, 0.1, 9, BRASS, (0.15, -0.45, 0.88), (20, 0, 0), hole=0.25)
    if lv > 2:
        poly(star(0.28, 0.12), 0.07, dict(color='#ffd66b', emit=1), (0.85, -0.86, 0.4), (90, 0, 0), bev=0.02)
        poly(star(0.28, 0.12), 0.07, dict(color='#ffd66b', emit=1), (-0.85, -0.86, 0.4), (90, 0, 0), bev=0.02)


# ------------------------------------------------------------ Belohnungen
GOLD = dict(color='#ffc53d', rough=0.2, metal=0.75, coat=0.5)


def _coin(loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    with group(loc, rot, s):
        cyl(1, 0.2, GOLD, bev=0.05)
        torus(0.88, 0.07, GOLD, (0, 0, 0.2))
        # a gondola cabin as embossing
        poly(rrect(0.72, 0.6, 0.18), 0.07, dict(color='#f09a1e', rough=0.3, metal=0.6), (0, -0.14, 0.19), bev=0.02)
        for x in (-0.16, 0.16):
            poly(rrect(0.22, 0.24, 0.05), 0.09, GOLD, (x, -0.06, 0.19), bev=0.01)
        box((0.07, 0.36, 0.07), dict(color='#f09a1e', rough=0.3, metal=0.6), (0, 0.32, 0.19), bev=0.01)
        box((0.9, 0.07, 0.07), dict(color='#f09a1e', rough=0.3, metal=0.6), (0, 0.5, 0.19), (0, 0, 8), bev=0.01)


def coin1():
    _coin((0, 0, 1), (68, 0, -16))


def coin2():
    for i in range(4):
        _coin((random.uniform(-.06, .06), random.uniform(-.06, .06), i * 0.24), (0, 0, i * 40))
    _coin((1.25, -0.9, 0.75), (66, 0, 20), 0.8)


def coin3():
    for x, y, k in ((0, 0.5, 6), (-1.3, -0.1, 4), (1.3, 0.0, 3)):
        for i in range(k):
            _coin((x + random.uniform(-.05, .05), y + random.uniform(-.05, .05), i * 0.2), (0, 0, i * 50), 0.8)
    _coin((0.1, -1.0, 0.72), (64, 0, -10), 0.78)
    _coin((1.25, -1.15, 0.1), (8, 0, 30), 0.7)


def gem(r=1.0, c='#28d17c', loc=(0, 0, 0), rot=(0, 0, 0)):
    m = mat(c, 0.12, coat=1, emit=0.06, metal=0.25)
    o = lathe([(0, 0), (r * 0.55, r * 0.75), (r, r * 1.3), (r * 0.62, r * 1.72), (0, r * 1.72)], m, loc, rot, n=8)
    for p in o.data.polygons:
        p.use_smooth = False


def gem1():
    gem(rot=(8, -10, 0))


def gem2():
    gem(0.9, loc=(-0.6, 0.2, 0), rot=(12, -8, 0))
    gem(0.65, loc=(0.75, -0.4, 0), rot=(15, 14, 20))


def gem3():
    gem(0.95, loc=(0, 0.4, 0.3), rot=(12, 0, 0))
    gem(0.7, loc=(-1.05, -0.3, 0), rot=(15, -16, 20))
    gem(0.7, loc=(1.05, -0.3, 0), rot=(15, 16, 0))
    gem(0.5, loc=(0, -0.95, 0), rot=(18, 0, 0))


BOLT = [(0.15, 1.3), (-0.75, -0.15), (-0.1, -0.15), (-0.35, -1.3), (0.75, 0.3), (0.08, 0.3), (0.55, 1.3)]


def _bolt(loc, rot, s, m=dict(color='#ffd028', rough=0.25, coat=1, emit=0.35)):
    with group(loc, rot, s):
        poly(BOLT, 0.35, m, bev=0.08)


def energy1():
    _bolt((0, 0, 1.3), (72, 0, -12), 1)


def _battery(loc=(0, 0, 0), s=1.0):
    with group(loc, scale=s):
        cyl(0.8, 0.3, BRASS, bev=0.06)
        cyl(0.76, 1.6, dict(color='#1f5f8f', rough=0.3, coat=0.8), (0, 0, 0.3), bev=0.03)
        cyl(0.8, 0.24, BRASS, (0, 0, 1.8), bev=0.06)
        cyl(0.3, 0.2, STEEL, (0, 0, 2.02), bev=0.05)
        _bolt((-0.36, -0.7, 1.05), (90, 0, -28), 0.5)


def energy2():
    _battery()


def energy3():
    _battery((-0.75, 0.3, 0))
    _battery((0.95, 0.3, 0))
    _battery((0.1, -0.95, 0), 0.85)


def xp1():
    poly(star(1.2, 0.58), 0.34, dict(color='#5aa8ff', rough=0.22, coat=1, emit=0.15), (0, 0, 1.0), (74, 0, -12), bev=0.12)


def xp2():
    poly(star(1.1, 0.53), 0.32, dict(color='#5aa8ff', rough=0.22, coat=1, emit=0.15), (-0.5, 0.2, 1.1), (74, 10, -12), bev=0.12)
    poly(star(0.75, 0.36), 0.28, dict(color='#9fd0ff', rough=0.22, coat=1, emit=0.15), (0.95, -0.4, 0.7), (74, -14, -12), bev=0.1)


def xp3():
    xp2()
    poly(star(0.6, 0.29), 0.26, dict(color='#ffd66b', rough=0.22, coat=1, emit=0.2), (-1.2, -0.9, 0.55), (74, 12, -12), bev=0.08)
    poly(star(0.5, 0.24), 0.24, dict(color='#ffd66b', rough=0.22, coat=1, emit=0.2), (0.35, -0.3, 2.3), (74, -14, -12), bev=0.08)


def chest(lv):
    w = woodm('#b9793f', '#8a5226') if lv == 1 else mat('#7a3d8f', 0.35, coat=0.8)
    t = STEEL if lv == 1 else BRASS
    box((2.4, 1.6, 1.05), w, bev=0.06)
    with group((0, 0, 1.08), (0, 90, 0)):
        cyl(0.8, 2.36, w, (0, 0, -1.18), bev=0)
    for x in (-0.85, 0.85):
        box((0.26, 1.7, 1.08), t, (x, 0, -0.01), bev=0.04)
        with group((x, 0, 1.08), (0, 90, 0)):
            ring(0.86, 0.7, 0.26, t, (0, 0, -0.13), bev=0.03)
    box((2.46, 1.68, 0.14), t, (0, 0, 1.0), bev=0.04)
    poly(rrect(0.6, 0.7, 0.14), 0.16, BRASS, (0, -0.82, 1.02), (90, 0, 0), bev=0.04)
    cyl(0.1, 0.06, DARK, (0, -0.96, 1.08), (90, 0, 0), bev=0.01)
    poly([(-1.1, 0), (1.1, 0), (0.95, 0.2), (0.3, 0.16), (-0.2, 0.26), (-0.9, 0.18)], 0.8, SNOW, (0, 0.42, 1.82), (90, 0, 0), bev=0.1)


def snowtile():
    box((2.3, 2.3, 0.7), SNOW, bev=0.33, seg=6)
    for x, y, r in ((-0.4, 0.35, 0.6), (0.48, 0.4, 0.5), (0.3, -0.42, 0.56), (-0.52, -0.5, 0.42)):
        ball((r, r, r * 0.55), SNOW, (x, y, 0.62))


def cabin():
    from scenes import gondola
    gondola('#ffb52e', num='7', gold=True)


def lv(fn, n):
    return lambda: fn(n)


CROWN = dict(color='#ffbf2e', rough=0.22, metal=0.55, coat=0.6, emit=0.12)


def _crown_wall(n, base, top, r, th=0.13):
    """Round wall whose upper edge rises to n points."""
    k = n * 16
    pts = []
    for i in range(k):
        a = TAU * i / k - TAU / 4
        q = abs(((i / 16) % 1) * 2 - 1)  # 1 at a point, 0 between
        pts.append((a, base + (top - base) * q))
    v = []
    for a, h in pts:
        f = r + 0.22 * h
        v += [(r * math.cos(a), r * math.sin(a), 0), (f * math.cos(a), f * math.sin(a), h), ((f - th) * math.cos(a), (f - th) * math.sin(a), h), ((r - th) * math.cos(a), (r - th) * math.sin(a), 0)]
    fs = []
    for i in range(k):
        j = (i + 1) % k
        for s in range(4):
            fs.append((4 * i + s, 4 * j + s, 4 * j + (s + 1) % 4, 4 * i + (s + 1) % 4))
    me = bpy.data.meshes.new('crown')
    me.from_pydata(v, [], fs)
    me.update()
    add(me, CROWN, bev=0.03)


def krone(n=6):
    """Badge for items of the highest level."""
    gem = dict(color='#d6402f', rough=0.12, coat=1, emit=0.15)
    _crown_wall(n, 0.5, 1.25, 1.0)
    torus(1.0, 0.13, CROWN, (0, 0, 0.05))
    for i in range(n):
        a = TAU * i / n - TAU / 4
        ball(0.2, gem if i == 0 else CROWN, (1.28 * math.cos(a), 1.28 * math.sin(a), 1.34))
        ball((0.17, 0.17, 0.2), gem, (1.1 * math.cos(a), 1.1 * math.sin(a), 0.48))


def album():
    """Button of the collection: a booklet with a ticket as bookmark."""
    red = dict(color='#d6402f', rough=0.4, coat=0.5)
    with group((0, 0, 0), (62, 0, 0)):
        poly(rrect(2.0, 2.6, 0.16), 0.1, red, (0, 0, 0), bev=0.04)
        poly(rrect(1.86, 2.44, 0.08), 0.36, dict(color='#fff3d6', rough=0.8), (0.04, 0, 0.1), bev=0.02)
        poly(rrect(2.0, 2.6, 0.16), 0.1, red, (0, 0, 0.46), bev=0.04)
        box((0.16, 2.6, 0.56), red, (-0.98, 0, 0), bev=0.06)
        poly(rrect(1.3, 1.5, 0.12), 0.05, dict(color='#fff8e8', rough=0.6), (0.1, 0.1, 0.55), bev=0.02)
        star = [((0.52 if i % 2 == 0 else 0.23) * math.sin(TAU * i / 10) + 0.1, (0.52 if i % 2 == 0 else 0.23) * math.cos(TAU * i / 10) + 0.1) for i in range(10)]
        poly(star, 0.1, CROWN, (0, 0, 0.59), bev=0.03)
        poly(rrect(0.5, 1.2, 0.06), 0.05, dict(color='#138a8c', rough=0.5), (0.5, 1.1, 0.26), bev=0.01)


ITEMS = {
    **{f'mech{i + 1}': f for i, f in enumerate((screw, nut, spring, bearing, gear1, gearbox, pulley, motor))},
    **{f'holz{i + 1}': f for i, f in enumerate((cone, twig, logs, planks, crate, bench, door))},
    **{f'licht{i + 1}': f for i, f in enumerate((shard, crystal1, crystal3, orb, lantern, signal, chandelier))},
    **{f'kakao{i + 1}': f for i, f in enumerate((bean, choc, mug, creammug, jug, cake, fountain))},
    **{f'wolle{i + 1}': f for i, f in enumerate((flock, yarn, socks, beanie, scarf, pillow, blankets))},
    **{f'optik{i + 1}': f for i, f in enumerate((lens, loupe, glasses, binocs, spyglass, telescope))},
    **{f'{n}{i}': lv(f, i) for n, f in (('lore', cart), ('stumpf', stump), ('ofen', oven), ('schaf', sheep), ('geode', geode), ('koffer', optcase)) for i in (1, 2, 3)},
    **{f'muenze{i + 1}': f for i, f in enumerate((coin1, coin2, coin3))},
    **{f'juwel{i + 1}': f for i, f in enumerate((gem1, gem2, gem3))},
    **{f'energie{i + 1}': f for i, f in enumerate((energy1, energy2, energy3))},
    **{f'stern{i + 1}': f for i, f in enumerate((xp1, xp2, xp3))},
    'schnee': snowtile, 'krone': krone, 'album': album, 'gondel7': cabin,
    'kiste1': lv(chest, 1), 'kiste2': lv(chest, 2),
}
