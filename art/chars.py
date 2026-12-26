"""Portrait busts of the cast: python chars.py OUT_DIR [size] [samples] [id ...]"""
import sys

from items import BRASS, GLASS, GOLD, STEEL, IRON, WOOL, fluff, yarnm, gear
from lib import *

BLACK = dict(color='#1a1418', rough=0.12, coat=1)


def skin(c):
    return mat(c, 0.5, sss=0.25)


def face(sk, iris, brow, smile=0.22, blush='#f08a7a', lid=0.0, brow_tilt=16, open_mouth=False, lashes=False):
    """Head of radius 1 at the origin, looking towards -y."""
    ball((0.98, 0.94, 1.06), sk, (0, 0, 0), n=48)
    ball((0.72, 0.62, 0.5), sk, (0, -0.3, -0.62))
    for s in (-1, 1):
        ball((0.17, 0.12, 0.24), sk, (s * 0.99, 0.05, -0.08), (0, 0, s * -20))
        with group((s * 0.35, -0.845, 0.05), (0, 0, s * 17)):
            ball((0.2, 0.1, 0.26), '#ffffff')
            ball((0.135, 0.05, 0.175), dict(color=iris, rough=0.2, coat=1), (-s * 0.025, -0.075, -0.005))
            ball((0.08, 0.04, 0.11), BLACK, (-s * 0.025, -0.105, -0.005))
            ball(0.042, dict(color='#ffffff', emit=1.5), (-0.06, -0.14, 0.07), n=12)
            ball(0.02, dict(color='#ffffff', emit=1.5), (0.03, -0.14, -0.06), n=12)
            tube([(-s * 0.2, -0.02, 0.17), (-s * 0.1, -0.09, 0.275), (s * 0.1, -0.09, 0.25), (s * 0.21, -0.02, 0.1)], 0.026, BLACK if lashes else brow)
            if lashes:
                for k in (0.17, 0.23):
                    tube([(s * k, -0.05, 0.12 + (0.23 - k)), (s * (k + 0.08), -0.08, 0.13 + (0.23 - k))], 0.016, BLACK)
        with group((s * 0.36, -0.86, 0.5), (0, s * brow_tilt, s * 18)):
            tube([(-0.2, 0.0, -0.03), (0, -0.06, 0.04), (0.2, 0.0, -0.03)], 0.05, brow, radii=[0.6, 1.1, 0.6])
        ball((0.17, 0.05, 0.12), mat(blush, 0.8), (s * 0.55, -0.80, -0.27), (0, 0, s * 34))
    ball((0.13, 0.14, 0.12), sk, (0, -1.0, -0.14))
    if open_mouth:
        ball((0.24, 0.07, 0.17), '#7a2430', (0, -0.9, -0.52), (-12, 0, 0))
        ball((0.18, 0.05, 0.06), '#ffffff', (0, -0.945, -0.42), (-12, 0, 0))
        ball((0.13, 0.04, 0.07), '#ef7b80', (0, -0.945, -0.61), (-12, 0, 0))
    elif smile is not None:
        tube([(-smile, -0.88, -0.44), (-smile * 0.4, -0.945, -0.53), (smile * 0.4, -0.945, -0.53), (smile, -0.88, -0.44)], 0.03, '#8a3a34')


def body(c, w=1.25, m=None):
    m = m or dict(color=c, rough=0.75, sheen=0.3)
    cyl(0.4, 0.7, m, (0, 0.1, -1.5))
    lathe([(0, -1.18), (0.45, -1.22), (0.95, -1.42), (w, -1.85), (w * 1.05, -2.6), (0, -2.6)], m)
    for s in (-1, 1):
        ball((0.42, 0.48, 0.7), m, (s * w * 0.95, 0, -2.0), (0, s * -14, 0))


def juna():
    sk = skin('#f3bf98')
    hair = mat('#b5482a', 0.45, color2='#8f3520', bscale=4, stretch=(3, 3, .5), coat=0.2)
    face(sk, '#3f8f5f', hair, open_mouth=True, lashes=True)
    ball((1.07, 1.0, 1.06), hair, (0, 0.16, 0.12), n=48)
    ball((0.66, 0.22, 0.26), hair, (-0.36, -0.60, 0.68), (28, -20, 24))
    ball((0.5, 0.2, 0.22), hair, (0.5, -0.56, 0.68), (28, 24, -32))
    for s in (-1, 1):  # braids
        for i in range(6):
            ball((0.24 - i * 0.018,) * 3, hair, (s * (1.02 + 0.05 * math.sin(i)), -0.25 - i * 0.05, -0.45 - i * 0.29), n=20)
        torus(0.13, 0.06, yarnm('#ffc53d'), (s * 1.05, -0.52, -2.1))
        ball((0.13, 0.13, 0.2), hair, (s * 1.05, -0.54, -2.28), n=16)
    # goggles on the forehead
    torus(0.96, 0.075, dict(color='#4b3326', rough=0.7), (0, 0.12, 0.76), (10, 0, 0))
    for s in (-1, 1):
        with group((s * 0.34, -0.84, 0.95), (62, 0, s * 18)):
            torus(0.27, 0.075, BRASS)
            ball((0.25, 0.25, 0.09), dict(color='#59c7e8', rough=0.05, coat=1, emit=0.15))
    body('#fbeed2', 1.15, yarnm('#fbeed2'))
    tl = dict(color='#138a8c', rough=0.75)
    poly(rrect(1.35, 1.1, 0.14), 0.14, tl, (0, -1.02, -2.35), (78, 0, 0), bev=0.04)
    for s in (-1, 1):
        tube([(s * 0.6, -1.1, -1.85), (s * 0.66, -0.7, -1.42), (s * 0.6, 0, -1.2)], 0.12, tl)
        cyl(0.11, 0.08, BRASS, (s * 0.56, -1.2, -1.95), (84, 0, 0))
    gear(0.18, 0.06, 8, BRASS, (0, -1.24, -2.2), (80, 0, 0), hole=0.25)


def korbi():
    sk = skin('#eeb08c')
    w = mat('#f4f1ea', 0.85, bump=0.5, bscale=6, stretch=(3, 3, .7))
    face(sk, '#3f79c2', w, smile=None, blush='#e8705f', brow_tilt=14)
    ball((0.17, 0.17, 0.16), skin('#e8907a'), (0, -1.03, -0.14))
    rnd = random.Random(2)
    for i in range(70):  # beard
        a = math.radians(rnd.uniform(-100, 100))
        t = rnd.random()
        r = 0.97 - 0.3 * t
        ball((0.2, 0.17, 0.27), w, (r * math.sin(a), -r * math.cos(a) * 0.88 - 0.05 * t, -0.62 - 0.75 * t * (0.45 + 0.55 * math.cos(a))), (0, math.degrees(-a) * 0.25, 0), n=14)
    for s in (-1, 1):  # moustache
        tube([(0.02 * s, -1.03, -0.33), (0.25 * s, -1.05, -0.40), (0.48 * s, -0.95, -0.5), (0.62 * s, -0.86, -0.38)], 0.14, w, radii=[0.8, 1.1, 0.8, 0.3])
        ball((0.2, 0.3, 0.4), w, (s * 0.93, 0.1, -0.15))
    navy = dict(color='#24447a', rough=0.7, sheen=0.4)
    lathe([(0, 1.42), (0.9, 1.38), (1.2, 1.2), (1.18, 1.05), (1.0, 0.82), (1.0, 0.56), (0, 0.56)], navy, (0, 0.08, 0.02), (6, 0, 0))
    ring(1.03, 0.9, 0.22, dict(color='#d6402f', rough=0.5), (0, 0.06, 0.6), (6, 0, 0))
    with group((0, -0.78, 0.62), (14, 0, 0)):
        poly([(0.78 * math.cos(t), -0.5 * math.sin(t)) for t in [math.pi * i / 16 for i in range(17)]], 0.07, dict(color='#1a1c26', rough=0.15, coat=1), bev=0.03)
    with group((0, -1.03, 0.98), (84, 0, 0)):
        cyl(0.2, 0.06, GOLD)
        text('7', 0.28, navy, (0, 0, 0.07), (0, 0, 0))
    body('#24447a', 1.35, navy)
    for z in (-1.95, -2.35):
        for s in (-1, 1):
            ball(0.09, GOLD, (s * 0.3, -1.33, z))
    for s in (-1, 1):
        box((0.6, 0.45, 0.08), GOLD, (s * 1.05, -0.1, -1.42), (0, s * 28, 0), bev=0.03)


def edda():
    sk = skin('#a8694a')
    hair = mat('#d9dbe8', 0.4, color2='#a9adc4', bscale=4, stretch=(4, 4, .5), coat=0.3)
    face(sk, '#6a4a2c', mat('#a9adc4', 0.6), smile=0.28, blush='#c4573f', lashes=True)
    ball((1.05, 0.98, 1.05), hair, (0, 0.2, 0.14), n=48)
    ball((0.62, 0.3, 0.3), hair, (-0.42, -0.52, 0.74), (28, -22, 26))
    ball((0.62, 0.3, 0.3), hair, (0.42, -0.52, 0.74), (28, 22, -26))
    ball(0.5, hair, (0, 0.25, 1.38))
    torus(0.38, 0.09, hair, (0, 0.2, 1.12))
    tube([(-0.75, 0.05, 1.2), (0.75, -0.1, 1.62)], 0.045, BRASS, smooth=False)
    poly(star(0.17, 0.08), 0.07, dict(color='#ffd66b', emit=0.5), (0.78, -0.12, 1.64), (90, 0, 0), bev=0.015)
    g = dict(color='#7a3d8f', rough=0.2, coat=1)
    for s in (-1, 1):
        torus(0.34, 0.045, g, (s * 0.38, -1.02, 0.04), (90, 0, s * 14))
        tube([(s * 0.7, -0.93, 0.1), (s * 0.98, -0.45, 0.1), (s * 1.02, 0, 0.05)], 0.035, g)
        ball(0.07, dict(color='#46c8f5', rough=0.1, coat=1, emit=0.2), (s * 1.02, -0.08, -0.42))
    tube([(-0.06, -1.07, 0.08), (0, -1.1, 0.11), (0.06, -1.07, 0.08)], 0.04, g)
    for k in (0, 1):
        tube([(-0.62 - .06 * k, -0.79 + .05 * k, 0.24 - .1 * k), (-0.74 - .06 * k, -0.7 + .05 * k, 0.27 - .1 * k)], 0.01, sk)
    body('#3a2f6b', 1.12, yarnm('#3a2f6b'))
    sh = yarnm('#8d5fc0')
    for i in range(5):
        torus(0.62 + i * 0.16, 0.14, sh, (0, 0.02, -1.25 - i * 0.16), (6, 0, 0))
    for i in range(6):
        a = math.radians(-150 + i * 24)
        poly(star(0.11, 0.05), 0.04, GOLD, (1.32 * math.cos(a), 1.3 * math.sin(a), -1.78), (90, 0, math.degrees(a) + 90), bev=0.01)


def fips():
    fur = mat('#a9764a', 0.9, sheen=0.5, color2='#8a5b36', bscale=5, bump=0.6)
    lt = mat('#ecd3aa', 0.9, sheen=0.5, bump=0.5, bscale=10)
    ball((1.05, 0.95, 0.98), fur, n=48)
    ball((0.42, 0.4, 0.4), fur, (-0.62, -0.32, -0.3))
    ball((0.42, 0.4, 0.4), fur, (0.62, -0.32, -0.3))
    for s in (-1, 1):
        ball((0.27, 0.15, 0.27), fur, (s * 0.72, 0.1, 0.82))
        ball((0.17, 0.09, 0.17), '#e2a08a', (s * 0.72, -0.02, 0.83))
        ball((0.36, 0.26, 0.3), lt, (s * 0.25, -0.86, -0.32))
        ball((0.17, 0.09, 0.2), BLACK, (s * 0.42, -0.83, 0.16), (0, 0, s * 25))
        ball(0.05, dict(color='#ffffff', emit=1.5), (s * 0.42 - 0.05, -0.93, 0.24), n=12)
        ball(0.025, dict(color='#ffffff', emit=1.5), (s * 0.42 + 0.05, -0.92, 0.09), n=12)
        tube([(s * 0.28, -0.84, 0.56), (s * 0.44, -0.82, 0.57), (s * 0.6, -0.74, 0.46)], 0.05, mat('#6e4526', 0.9))
        for k in (-1, 0, 1):
            tube([(s * 0.42, -1.05, -0.3 + k * 0.07), (s * 1.1, -1.1, -0.26 + k * 0.17)], 0.011, '#fff6e6', smooth=False)
        box((0.13, 0.07, 0.25), '#fffaf0', (s * 0.075, -1.03, -0.72), bev=0.03)
    ball((0.3, 0.2, 0.2), '#7a2430', (0, -0.82, -0.58))
    ball((0.17, 0.12, 0.12), BLACK, (0, -1.12, -0.1))
    lathe([(0, -0.8), (0.75, -0.9), (1.05, -1.5), (1.1, -2.6), (0, -2.6)], fur)
    ball((0.75, 0.5, 0.95), lt, (0, -0.68, -2.1))
    for i, z in enumerate((-0.98, -1.18)):
        torus(0.86 + 0.06 * i, 0.17, yarnm('#d6402f' if i == 0 else '#e2513f'), (0, -0.05, z), (9, 0, 0))
    for k, c in enumerate(('#d6402f', '#fdf6ea', '#d6402f', '#fdf6ea', '#d6402f')):
        box((0.42, 0.16, 0.22), yarnm(c), (0.45, -1.12, -1.5 - k * 0.2), (8, 0, 0), bev=0.05)
    ball((0.24, 0.22, 0.2), yarnm('#e2513f'), (0.45, -1.02, -1.2))
    # conductor's cap
    with group((-0.12, 0.02, 0.86), (8, -12, 0), 0.62):
        lathe([(0, 0.8), (0.75, 0.76), (0.95, 0.6), (0.8, 0.25), (0.8, 0), (0, 0)], dict(color='#24447a', rough=0.7))
        ring(0.83, 0.7, 0.18, GOLD, (0, 0, 0.03))
        with group((0, -0.62, 0.02), (12, 0, 0)):
            poly([(0.6 * math.cos(t), -0.42 * math.sin(t)) for t in [math.pi * i / 16 for i in range(17)]], 0.07, BLACK, bev=0.03)


CAST = {'juna': juna, 'korbi': korbi, 'edda': edda, 'fips': fips}

if __name__ == '__main__':
    out, size, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for name in sys.argv[4:] or CAST:
        reset(3)
        CAST[name]()
        world('#e6efff', '#c9b0a0', 0.7)
        setup(size, size, spp)
        light('AREA', (-4, -6, 5), 520, '#fff0dc', 3, (0, 0, -0.3))
        light('AREA', (6, -4, 1), 130, '#cfe0ff', 4, (0, 0, -0.3))
        light('AREA', (3, 5, 4), 650, '#ffd9a8', 3, (0, 0, 0))
        camera((-3.2, -20, 1.6), (0, 0, -0.12 if name == 'edda' else -0.32), ortho=4.5 if name == 'edda' else 4.1)
        render(f'{out}/{name}.png')
