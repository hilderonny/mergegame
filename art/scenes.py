"""Renovation scenes. Each area function takes done(k) -> bool for its eight tasks (1..8) and returns the pin positions."""
from items import (BARK, BOLT, CREAM, DARK, GOLD, LENS, ROCK, WOOL, _pillow, beanie, blankets, cake, chandelier, crystal, fluff, jug, mug,
                   rock, screw, telescope, yarnm, _log, ballyarn, CYA, PINK, VIO)
from lib import *
from mathutils import noise

OLD = lambda ax='x': woodm('#8f887c', '#635d55', ax, rough=0.9)
OLDD = lambda ax='x': woodm('#6e675e', '#4a453f', ax, rough=0.9)
RUST = dict(color='#94583a', color2='#6d6a6c', rough=0.75, bscale=3, bump=0.4)
SNOWG = dict(color='#f3f8ff', rough=0.75, bump=0.25, bscale=1.2)


def hnoise(x, y, s, o=0.0):
    return noise.noise(Vector((x * s + o, y * s - o, o * 0.37)))


def terrain(fn, x0, x1, y0, y1, nx, ny, m):
    vs = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new('t')
    me.from_pydata([(x, y, fn(x, y)) for x, y in vs], [], fs)
    o = add(me, m)
    me.shade_smooth()
    return o


def alpine_mat(rock_c, snow_c, lo=0.60, hi=0.74):
    """Snow on flat faces, rock on steep ones."""
    m = bpy.data.materials.new('alp')
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 0.85
    g = nt.nodes.new('ShaderNodeNewGeometry')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = lo, hi
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = rgb(rock_c), rgb(snow_c)
    nt.links.new(g.outputs['Normal'], sp.inputs[0])
    nt.links.new(sp.outputs['Z'], r.inputs[0])
    nt.links.new(r.outputs[0], b.inputs['Base Color'])
    return m


def mountains(y0, depth, height, seed, rock_c, snow_c, base=-3, width=70, valley=0.0):
    def f(x, y):
        t = (y - y0) / depth
        env = math.sin(math.pi * min(1, max(0, t)))
        r = 0
        amp, fr = 1.0, 0.055
        for k in range(5):
            r += amp * (1 - abs(hnoise(x, y, fr, seed + k * 7.7)) * 2.2)
            amp *= 0.48
            fr *= 2.1
        v = 1 - valley * math.exp(-(x / 9) ** 2)
        return base + height * env * max(0, r - 0.55) * v
    terrain(f, -width / 2, width / 2, y0, y0 + depth, 200, 110, alpine_mat(rock_c, snow_c))


def pine(loc, s=1.0, snow=True, c='#2f7d5b', seed=0):
    rnd = random.Random(seed)
    with group(loc, (0, 0, rnd.uniform(0, 360)), s):
        cyl(0.16, 0.7, BARK, (0, 0, -0.1), n=10, bev=0)
        for i in range(4):
            z = 0.45 + i * 0.66
            r = 1.05 - i * 0.23
            n = 14

            def rr(a, r=r, i=i):
                return r
            prof = [(0.05, 0.95), (r * 0.5, 0.42), (r, 0.0), (r * 0.82, -0.02), (0.1, 0.18)]
            lathe(prof, mat(c, 0.75, color2='#1f5f48', bscale=3), (0, 0, z), (rnd.uniform(-3, 3), rnd.uniform(-3, 3), i * 25), n=n)
            if snow:
                lathe([(0, 1.02), (r * 0.42, 0.56), (r * 0.74, 0.27), (r * 0.62, 0.24), (0, 0.6)], SNOW, (0, 0, z), (rnd.uniform(-6, 6), rnd.uniform(-6, 6), i * 40), n=n)


def heap(loc, r, seed=0, squash=0.55, m=SNOWG):
    rnd = random.Random(seed)

    def f(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts:
            v.co *= 1 + 0.22 * hnoise(v.co.x * 2 + seed, v.co.y * 2 + v.co.z, 1.0, seed)
            v.co = Vector((v.co.x * r, v.co.y * r * rnd.uniform(0.98, 1.02), v.co.z * r * squash))
    from lib import _bm
    o = add(_bm(f), m, loc)
    o.data.shade_smooth()


def gondola(c='#d6402f', rusty=False, num='1', arm=True, lit=True, gold=False, s=1.0):
    """Cabin standing on z=0, about 2.0 wide, 1.7 deep, 2.2 high."""
    body = RUST if rusty else dict(color=c, rough=0.25, coat=1)
    trim = dict(color='#6d6a6c', rough=0.7) if rusty else (GOLD if gold else CREAM)
    win = dict(color='#39434d', rough=0.6) if rusty else (dict(color='#ffc058', emit=0.7, rough=0.2) if lit else dict(color='#bfe6f7', rough=0.08, coat=1))
    with group(scale=s):
        box((2.1, 1.7, 1.0), body, (0, 0, 0.1), bev=0.22, seg=5)
        box((1.96, 1.56, 1.1), win, (0, 0, 0.9), bev=0.12)
        for x in (-0.98, -0.33, 0.33, 0.98):
            for y in (-0.8, 0.8):
                box((0.13, 0.13, 1.15), trim, (x, y, 0.95), bev=0.03)
        for y in (-0.27, 0.27):
            for x in (-0.99, 0.99):
                box((0.1, 0.1, 1.15), trim, (x, y, 0.95), bev=0.03)
        box((2.16, 1.76, 0.12), trim, (0, 0, 1.0), bev=0.05)
        box((2.25, 1.85, 0.3), body, (0, 0, 2.0), bev=0.14, seg=5)
        if not rusty:
            box((1.9, 1.5, 0.14), SNOW, (0, 0, 2.25), bev=0.07)
        cyl(0.36, 0.07, trim, (0, -0.83, 0.56), (90, 0, 0))
        text(num, 0.52, dict(color='#1f3a5f' if not rusty else '#3a3230', rough=0.4), (0, -0.92, 0.56))
        box((2.0, 0.14, 0.1), trim, (0, -0.9, 0.12), bev=0.03)
        if arm:
            tube([(0, 0, 2.2), (0, 0, 2.6), (0, 0.5, 3.0), (0, 0.5, 3.6), (0, 0, 3.9)], 0.09, IRON if not gold else GOLD, smooth=False)
            for x in (-0.28, 0.28):
                cyl(0.2, 0.12, trim if not rusty else RUST, (x, 0.06, 4.05), (90, 0, 0))
            box((0.9, 0.14, 0.16), IRON, (0, 0, 3.85), bev=0.03)


def snowroof(w, d, rise, loc, m, snow=True, th=0.22, broken=False, shingle=None):
    """Gable roof, ridge along x."""
    a = math.degrees(math.atan2(rise, d / 2))
    L = math.hypot(rise, d / 2) + 0.35
    with group(loc):
        for s in (-1, 1):
            with group((0, 0, rise), (0 if s < 0 else 0, 0, 0 if s < 0 else 180)):
                with group(rot=(a, 0, 0)):
                    rows = 7
                    for i in range(rows):
                        y = -L * (i + 0.5) / rows
                        n = int(w / 0.55)
                        for k in range(n):
                            if broken and s < 0 and (hnoise(k * 0.9, i * 0.9, 0.6, 5.3) > 0.12):
                                continue
                            x = -w / 2 + w * (k + 0.5) / n
                            box((w / n * 0.97, L / rows * 1.25, 0.1), shingle(k, i) if shingle else m, (x, y, 0.02), (4, 0, 0), bev=0.03, seg=1)
                    if broken:
                        for k in range(8):
                            box((0.12, L, 0.1), OLDD('y'), (-w / 2 + w * (k + .5) / 8, -L / 2, -0.12), bev=0.01)
                    else:
                        box((w - 0.1, L, 0.06), m, (0, -L / 2, -0.06), bev=0.01)
                    if snow and not broken:
                        def f(x, y, L=L):
                            e = min(1, (w / 2 - abs(x)) * 2.2) * min(1, (-y) * 4 + 0.7) * min(1, max(0, (y + L * (0.62 + 0.09 * math.sin(x * 1.7) + .05 * math.sin(x * 4.1))) * 3))
                            return 0.02 + 0.3 * max(0, e) ** 0.5
                        terrain(f, -w / 2 - 0.02, w / 2 + 0.02, -L, 0.02, 70, 40, SNOWG)


def window(loc, ok, w=0.95, h=1.0, c=TEAL):
    with group(loc):
        box((w + 0.24, 0.16, h + 0.24), CREAM if ok else OLDD(), (0, 0, -0.12), bev=0.04)
        box((w, 0.1, h), dict(color='#ffb648', emit=0.75) if ok else dict(color='#23262e', rough=0.5), (0, -0.06, 0), bev=0.01)
        if ok:
            box((0.07, 0.08, h), CREAM, (0, -0.1, 0), bev=0.01)
            box((w, 0.08, 0.07), CREAM, (0, -0.1, h * 0.52), bev=0.01)
            for s in (-1, 1):
                box((0.42, 0.1, h + 0.12), c, (s * (w / 2 + 0.35), -0.06, -0.06), bev=0.03)
                poly(heart(0.17), 0.04, CREAM, (s * (w / 2 + 0.35), -0.1, h * 0.5), (90, 0, 0), bev=0.005)
            box((w + 0.35, 0.34, 0.26), woodm('#8a5226', '#66391a'), (0, -0.2, -0.4), bev=0.04)
            for i in range(7):
                ball(0.13, ('#e8493f', '#ff7fc4', '#ffffff')[i % 3], (-w / 2 + i * w / 6, -0.24, -0.1), n=12)
                ball(0.13, '#4c9a4f', (-w / 2 + 0.08 + i * w / 7, -0.3, -0.2), n=10)
        else:
            for z, r in ((0.2, 12), (0.6, -9)):
                box((w + 0.5, 0.08, 0.2), OLD(), (0, -0.16, z), (0, r, 0), bev=0.02)


def lamp(loc, on=True, h=2.4, s=1.0, power=60):
    with group(loc, scale=s):
        cyl(0.09, h, IRON, n=16)
        cyl(0.2, 0.2, IRON, n=16)
        box((0.4, 0.4, 0.5), dict(color='#ffcf70', emit=5) if on else dict(color='#3b4048'), (0, 0, h), bev=0.05)
        lathe([(0, 0.35), (0.42, 0), (0, 0)], IRON, (0, 0, h + 0.5), (0, 0, 45), n=4)
        if on and power:
            light('POINT', (0, -0.3, h + 0.2), power, '#ffb050', 0.25)


def bunting(a, b, n=11, sag=0.6):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / 20) - Vector((0, 0, sag * math.sin(math.pi * i / 20))) for i in range(21)]
    tube([tuple(p) for p in pts], 0.02, CREAM)
    d = (b - a).normalized()
    ang = math.degrees(math.atan2(d.y, d.x))
    for i in range(n):
        t = (i + 0.5) / n
        p = a.lerp(b, t) - Vector((0, 0, sag * math.sin(math.pi * t)))
        poly([(-0.16, 0), (0.16, 0), (0, -0.4)], 0.02, ('#d6402f', '#ffc53d', '#138a8c', '#fbeed2')[i % 4], tuple(p), (90, 0, ang), bev=0)


# ================================================================= Area 1: valley station
def area1(done):
    world('#3f93e6', '#d4ebff', 0.75, 0.2)
    light('SUN', (-9, -8, 13), 3.6, '#ffe6c2', 1.5, (0, 3, 0))

    def ground(x, y):
        z = -0.25 + 0.5 * hnoise(x, y, 0.22, 3) + 0.12 * hnoise(x, y, 0.8, 1)
        z += 0.05 * max(0, y - 7) ** 1.25 + 0.12 * max(0, abs(x) - 5.5)
        k = max(0, 1 - max(0, abs(x) - 5.0) / 2) * max(0, 1 - max(0, abs(y - 2.5) - 5) / 2)
        return z * (1 - 0.9 * k) - 0.05 * k
    terrain(ground, -26, 26, -14, 34, 170, 160, SNOWG)
    mountains(32, 42, 6.2, 11.3, '#8296b8', '#ffffff', base=-1, valley=0.35)
    mountains(62, 50, 11.5, 4.1, '#9db3d6', '#f4f9ff', base=0, width=130, valley=0.2)
    rnd = random.Random(5)
    for i in range(90):
        x, y = rnd.uniform(-17, 17), rnd.uniform(9.5, 29)
        if abs(x - 3.4 - (y - 5) * 0.22) < 2.0:
            continue
        pine((x, y, ground(x, y)), rnd.uniform(0.8, 1.7), seed=i)
    for i, (x, y, s) in enumerate(((-6.9, 5, 1.7), (-7.4, 1.6, 1.3), (7.2, 3.8, 1.6), (6.9, -0.8, 1.05), (-6.6, -3.4, 1.0), (6.3, 7.5, 1.9))):
        pine((x, y, ground(x, y)), s, seed=200 + i)

    # platform (task 2), snow clearing (task 1)
    ok = done(2)
    for i in range(24):
        x = -5.1 + i * 0.445
        if not ok and i in (4, 9, 15, 20):
            continue
        r = 0 if ok else rnd.uniform(-3, 3)
        box((0.42, 5.0, 0.16), (woodm('#d79a58', '#b3743c', 'y') if i % 2 else woodm('#cb8a48', '#a5682f', 'y')) if ok else OLD('y'), (x, 0.6, 0.36 + (0 if ok else rnd.uniform(-.05, .03))), (0, r, r * .5), bev=0.03)
    box((10.8, 0.24, 0.55), woodm('#8a5226', '#66391a') if ok else OLDD(), (0, -1.95, 0), bev=0.04)
    for x in (-3.4, 0, 3.4):
        box((0.3, 4.6, 0.3), OLDD('y'), (x, 0.6, 0.02))
    if ok:
        box((10.6, 0.22, 0.03), dict(color='#ffc53d', rough=0.5), (0, -1.55, 0.52), bev=0)
        for k in range(3):
            box((2.0, 0.42, 0.18), woodm('#cb8a48', '#a5682f'), (-1.4, -2.3 - k * 0.38, 0.32 - k * 0.15), bev=0.04)
    if not done(1):
        for i, (x, y, r) in enumerate(((-3.0, -1.2, 1.25), (-0.6, -0.9, 0.95), (1.4, -1.4, 1.2), (4.5, -1.3, 1.1), (0.4, 1.6, 0.9), (-4.6, 0.7, 0.9), (2.4, -2.7, 1.4), (-1.4, -2.9, 1.5))):
            heap((x, y, 0.45 if y > -2 else 0), r, i)
        _log((0.9, 0.2, 0.75), (0, 90, 25), 0.16, 2.2)
    else:
        for i, (x, y, r) in enumerate(((5.9, -2.4, 0.8), (-5.9, -1.9, 0.75))):
            heap((x, y, 0), r, i)
        with group((5.35, -0.9, 0.5), (-14, 12, 0)):
            cyl(0.05, 1.6, woodm('#dda05c', '#b0703a', 'z'), (0, 0, 0.4))
            box((0.55, 0.06, 0.6), RED, (0, 0, 0), bev=0.02)

    # station house: walls, door + windows (task 4), roof (task 5)
    ok = done(4)
    wall = woodm('#c98a4e', '#a2662f') if ok else woodm('#94897a', '#6d655a', rough=0.9)
    box((5.4, 3.6, 0.9), mat('#a7a39b', 0.9, color2='#827e78', bscale=3, bump=0.5), (-2.4, 5.0, 0.3), bev=0.05)
    for i in range(9):
        box((5.3, 3.5, 0.3), wall, (-2.4, 5.0, 1.15 + i * 0.3), bev=0.07, seg=2)
    for x in (-5.0, 0.2):
        for y in (3.25, 6.7):
            box((0.32, 0.32, 3.7), woodm('#8a5226', '#66391a', 'z') if ok else OLDD('z'), (x, y, 0.3), bev=0.04)
    window((-4.0, 3.2, 2.0), ok)
    window((-0.75, 3.2, 2.0), ok)
    with group((-2.4, 3.2, 0.5)):
        box((1.3, 0.2, 2.5), woodm('#8a5226', '#66391a', 'z') if ok else OLDD('z'), bev=0.04)
        if ok:
            for x in (-0.36, 0, 0.36):
                box((0.35, 0.12, 2.2), TEAL, (x, -0.1, 0.05), bev=0.03)
            poly(heart(0.42), 0.05, dict(color='#ffb648', emit=0.8), (0, -0.16, 1.55), (90, 0, 0), bev=0.01)
            ball(0.08, BRASS, (0.4, -0.22, 1.05))
        else:
            box((1.05, 0.1, 2.2), OLD('z'), (0.1, -0.12, 0.0), (0, 5, 0), bev=0.02)
            box((1.6, 0.08, 0.22), OLDD(), (0, -0.24, 1.1), (0, 28, 0), bev=0.02)
    ok = done(5)
    sh = lambda k, i: mat(('#d6503a', '#c7432f', '#de5f45')[(k * 7 + i * 3) % 3], 0.5, coat=0.2)
    osh = lambda k, i: mat(('#6d6a6c', '#7b746e', '#5c5a5e')[(k * 7 + i * 3) % 3], 0.9)
    for x in (-5.0, 0.2):  # gables
        poly([(-1.75, 0), (1.75, 0), (0, 1.7)], 0.2, wall, (x - 0.1, 5.0, 3.85), (90, 0, 90), bev=0.02)
    snowroof(6.4, 4.9, 1.95, (-2.4, 5.0, 3.7), RED if ok else OLDD(), broken=not ok, shingle=sh if ok else osh)
    box((0.7, 0.7, 1.6), mat('#a7a39b', 0.9, color2='#827e78', bscale=4, bump=0.5), (-4.1, 5.9, 4.6), bev=0.04)
    if ok:
        heap((-4.1, 5.9, 6.2), 0.42, 3, 0.4)
        for k in range(4):
            ball(0.24 + k * 0.1, dict(color='#ffffff', rough=1, emit=0.15), (-4.1 + k * 0.25, 5.9, 6.75 + k * 0.45), n=16)
    # sign
    with group((-2.4, 3.0, 3.62)):
        box((3.0, 0.14, 0.62), dict(color='#1f3a5f', rough=0.35, coat=0.6) if ok else OLDD(), (0, -0.4, 0), bev=0.05)
        text('SILBERKAR', 0.44, CREAM if ok else dict(color='#a8a196', rough=0.9), (0, -0.49, 0.3))

    # drive house with bull wheel (task 7), rope and pylon
    ok = done(7)
    steel = dict(color='#1c6f86', rough=0.35, coat=0.6) if ok else RUST
    for x in (1.7, 5.1):
        for y in (3.4, 6.6):
            box((0.3, 0.3, 5.1), steel, (x, y, 0.2), bev=0.04)
    for y in (3.4, 6.6):
        box((3.9, 0.3, 0.34), steel, (3.4, y, 5.2), bev=0.04)
    for x in (1.7, 5.1):
        box((0.3, 3.6, 0.34), steel, (x, 5.0, 5.2), bev=0.04)
    with group((3.4, 5.0, 4.72), (0 if ok else 9, 0 if ok else -6, 12)):
        w = RED if ok else RUST
        ring(1.62, 1.35, 0.3, w, bev=0.04)
        torus(1.66, 0.06, STEEL if ok else RUST, (0, 0, 0.15))
        for i in range(3):
            box((2.8, 0.2, 0.18), w, (0, 0, 0.06), (0, 0, i * 60), bev=0.03)
        cyl(0.36, 0.6, BRASS if ok else RUST, (0, 0, -0.1))
    cyl(0.16, 4.6, steel, (3.4, 5.0, 0.2))
    box((1.9, 1.4, 1.1), dict(TEAL) if ok else RUST, (3.4, 5.4, 0.3), bev=0.1)
    if ok:
        cyl(0.45, 1.5, BRASS, (2.65, 5.0, 1.6), (0, 90, 0), bev=0.05)
        gear(0.55, 0.2, 10, BRASS, (3.4, 4.62, 1.0), (90, 0, 0))
        snowroof(4.5, 4.6, 1.1, (3.4, 5.0, 5.45), RED, shingle=sh)
    else:
        for x, r in ((2.1, 14), (4.3, -10)):
            box((0.5, 3.9, 0.08), OLD('y'), (x, 5.0, 5.56), (0, r, 0))
    rope = dict(color='#3c4450', rough=0.5)
    if ok:
        for dx in (-1.62, 1.62):
            tube([(3.4 + dx, 5.0, 4.9), (3.4 + dx + 1.7, 14, 6.6), (3.4 + dx + 4.5, 29, 13.5)], 0.045, rope)
        tube([(1.78, 5.0, 4.9), (1.9, 0.9, 4.9), (3.2, 0.9, 4.9), (5.02, 5.0, 4.9)], 0.045, rope, smooth=False)
        with group((6.7, 14.0, 6.6), scale=0.8), group((-3.24, 0, -4.05)):
            gondola('#ffc53d', num='2')
    with group((5.1, 14.5, 0.9)):
        cyl(0.42, 6.0, steel, r2=0.24, n=16)
        box((4.3, 0.3, 0.3), steel, (0, 0, 5.6))
        for dx in (-1.62, 1.62):
            box((0.24, 0.9, 0.24), IRON, (dx, 0, 5.4))

    # gondola 1 (task 8)
    if done(8):
        with group((3.2, 0.7, 0.95), (0, 0, -14)):
            gondola('#d6402f', num='1')
        bunting((0.3, 3.0, 4.0), (1.7, 3.25, 5.2), 5, 0.3)
        bunting((1.7, 3.2, 5.3), (5.1, 3.2, 5.3), 11, 0.7)
    else:
        with group((3.3, 0.9, 0.42), (6, -13, -20)):
            gondola(rusty=True, num='1', arm=False)
        heap((4.3, 0.4, 0.5), 0.6, 9)
        heap((3.2, 1.0, 2.55), 0.75, 12, 0.3)

    # ticket booth (task 6)
    ok = done(6)
    with group((-4.35, 0.75, 0.5), (0, 0, 14)):
        if ok:
            box((1.7, 1.3, 1.15), dict(color='#138a8c', rough=0.4, coat=0.4), bev=0.06)
            box((1.95, 1.55, 0.12), woodm(), (0, 0, 1.12), bev=0.03)
            box((1.3, 0.9, 0.9), dict(color='#ffb648', emit=0.6), (0, 0.1, 1.24), bev=0.02)
            for x in (-0.8, 0.8):
                for y in (-0.6, 0.6):
                    box((0.12, 0.12, 1.2), CREAM, (x, y, 1.2), bev=0.02)
            for i in range(7):
                box((0.29, 1.95, 0.08), '#d6402f' if i % 2 == 0 else CREAM, (-0.87 + i * 0.29, -0.1, 2.42), (14, 0, 0), bev=0.02)
                ball((0.145, 0.05, 0.16), '#d6402f' if i % 2 == 0 else CREAM, (-0.87 + i * 0.29, -1.05, 2.2), n=14)
            text('TICKETS', 0.3, CREAM, (0, -0.68, 0.62))
            with group((-0.55, -0.5, 1.24), scale=0.22):
                mug()
        else:
            box((1.7, 1.3, 1.0), OLD(), rot=(0, 4, 0), bev=0.03)
            box((0.12, 0.12, 1.5), OLDD('z'), (-0.75, -0.55, 0.9), (0, 12, 0))
            box((0.12, 0.12, 0.8), OLDD('z'), (0.75, 0.5, 0.9), (0, -10, 0))
            box((1.9, 0.5, 0.08), OLD(), (0.1, -0.1, 1.5), (18, 24, 0))
            heap((0.3, 0.1, 1.05), 0.55, 6, 0.4)

    # bench (task 3)
    with group((-1.5, 1.7, 0.52), (0, 0, 0)):
        if done(3):
            from items import bench
            with group(scale=0.8):
                bench()
            for x in (-1.75, 1.75):
                cyl(0.3, 0.5, RED, (x, 0.1, 0), r2=0.38)
                pine((x, 0.1, 0.3), 0.42, snow=False, seed=3)
            with group((0.75, -0.05, 0.98), (55, 0, -8), 0.27):
                _pillow('#ffc53d', '#fdf6ea')
        else:
            box((2.2, 0.3, 0.1), OLD(), (0, 0, 0.35), (0, 13, 0))
            box((0.16, 0.7, 0.7), OLDD('z'), (-0.9, 0, 0), bev=0.02)
            box((2.0, 0.1, 0.25), OLD(), (0.2, -0.45, 0.02), (0, 0, 12))
    for x in (-5.0, 5.35):
        lamp((x, -1.35, 0.5), on=done(1), power=0)
    camera((0.6, -23.5, 11.6), (0.2, 4.6, 4.3), lens=48)
    return {1: (0.6, -1.4, 1), 2: (2.0, -1.7, .6), 3: (-1.5, 1.6, 1.3), 4: (-2.4, 3.1, 2.2), 5: (-2.4, 3.6, 5), 6: (-4.35, 0.2, 2), 7: (3.4, 4, 4.8), 8: (3.3, 0, 1.9)}


# ================================================================= Area 2: mountain hut (interior)
def area2(done):
    world('#4f9fe8', '#cfe6fb', 0.6, 0.25)
    light('AREA', (-6, -11, 13), 1500, '#ffe3bd', 6, (0, 0, 1))
    light('AREA', (7, -8, 7), 350, '#ffc890', 5, (0, 1, 2))
    rnd = random.Random(3)
    W, D, H = 9.4, 8.0, 9.6
    terrain(lambda x, y: -0.75 + 0.3 * hnoise(x, y, 0.3, 4) + 0.02 * max(0, y - 5) ** 1.5, -26, 26, -16, 40, 90, 90, SNOWG)
    mountains(34, 40, 8, 15.3, '#8296b8', '#ffffff', base=-1)
    for i in range(26):
        x = rnd.uniform(-13, 13)
        pine((x, rnd.uniform(6.5, 20), -0.6), rnd.uniform(1.3, 2.3), seed=300 + i)
    # floor (task 3)
    ok = done(3)
    for i in range(16):
        y = -4.2 + i * 0.54
        for k in range(3):
            x = -W / 2 + W / 3 * (k + 0.5) + (0.5 if i % 2 else -0.3)
            if not ok and (i * 3 + k) in (7, 16, 22, 29, 35, 41):
                continue
            x0, x1 = max(-W / 2, x - W / 6), min(W / 2, x + W / 6)
            if k == 0:
                x0 = -W / 2
            if k == 2:
                x1 = W / 2
            box((x1 - x0 - 0.03, 0.52, 0.14), (woodm('#c98a4e', '#a2662f') if (i + k) % 2 else woodm('#bf7f43', '#96592a')) if ok else (OLD() if (i + k) % 2 else OLDD()),
                ((x0 + x1) / 2, y, -0.14 + (0 if ok else rnd.uniform(-.03, .03))), (0, 0 if ok else rnd.uniform(-1.5, 1.5), 0), bev=0.03, seg=2)
    box((W, D + .8, 0.5), dict(color='#6b4122' if ok else '#2c221c', rough=0.9), (0, -0.1, -0.62 if ok else -0.75))
    box((W + 0.5, 0.3, 0.75), woodm('#7a4722', '#5a3216') if ok else OLDD(), (-0.1, -4.6, -0.7), bev=0.06)
    if ok:
        for r, c in ((2.35, '#d6402f'), (2.0, '#fdf6ea'), (1.72, '#2f9e9a'), (1.2, '#ffc53d'), (0.8, '#d6402f'), (0.4, '#fdf6ea')):
            cyl(r, 0.06 + (2.4 - r) * 0.012, yarnm(c), (0.2, -1.3, 0), bev=0.02)
        for i in range(44):
            a = TAU * i / 44
            box((0.24, 0.05, 0.03), yarnm('#fdf6ea'), (0.2 + 2.45 * math.cos(a), -1.3 + 2.45 * math.sin(a), 0.01), (0, 0, math.degrees(a)), bev=0.01)
    # walls
    any_ok = done(1)
    wl = woodm('#b9793f', '#955c2b') if any_ok else woodm('#8c7c69', '#695c4d', rough=0.9)
    wl2 = woodm('#b27239', '#8d5526', 'y') if any_ok else woodm('#857663', '#625648', 'y', rough=0.9)
    for i in range(19):
        z = i * 0.5
        # leave the window opening free
        if 5 <= i <= 9:
            box((2.6, 0.34, 0.5), wl, (-W / 2 + 1.3, D / 2 - .3, z), bev=0.12)
            box((W - 2.6 - 3.0, 0.34, 0.5), wl, (W / 2 - (W - 5.6) / 2, D / 2 - .3, z), bev=0.12)
        else:
            box((W, 0.34, 0.5), wl, (0, D / 2 - .3, z), bev=0.12)
        box((0.34, D, 0.5), wl2, (-W / 2 - 0.1, -0.2, z), bev=0.12)
    for x in (-W / 2 + 0.1, W / 2 - 0.1):
        box((0.4, 0.4, H), woodm('#7a4722', '#5a3216', 'z') if any_ok else OLDD('z'), (x, D / 2 - .4, 0), bev=0.05)
    for y in (-2.2, 0.6, 3.0):
        box((W + 0.4, 0.36, 0.42), woodm('#7a4722', '#5a3216') if any_ok else OLDD(), (0, y, H - 0.4), bev=0.06)
    # cut roof edge with snow
    for s in (-1, 1):
        with group((0, D / 2 - .3, H)):
            poly([(0, 2.3), (s * 5.6, -0.25), (s * 5.6, -0.65), (0, 1.9)], 0.5, woodm('#7a4722', '#5a3216') if any_ok else OLDD(), (0, 0.2, 0), (90, 0, 0), bev=0.04)
            tube([(s * 0.1, 0, 2.5), (s * 2.8, 0, 1.3), (s * 5.5, 0, 0.05)], 0.36, SNOWG)
    poly([(-4.9, 0), (4.9, 0), (0, 2.1)], 0.3, wl, (0, D / 2 - .1, H - .05), (90, 0, 0), bev=0.02)
    if any_ok:
        poly(heart(0.62), 0.1, dict(color='#d6402f', rough=0.4, coat=0.5), (0, D / 2 - .42, H + .85), (90, 0, 0), bev=0.02)
    # window (task 1) with alpine view
    ok = done(1)
    with group((-0.6, D / 2, 2.5)):
        with group((0, 0, 0)):
            box((6, 0.1, 5), dict(color='#7fc0f2', emit=0.9), (0, 2.6, -1.5), bev=0)
            for x, h, c in ((-1.6, 3.0, '#eef5ff'), (0.8, 4.0, '#ffffff'), (2.6, 2.6, '#e4eefc')):
                poly([(-1.9, 0), (-0.8, h * 0.52), (-0.45, h * 0.5), (0, h), (0.5, h * 0.62), (0.9, h * 0.5), (2.0, 0)], 0.3, dict(color=c, emit=0.55), (x * .6, 2.5, -1.1), (90, 0, 0), bev=0)
            for i in range(7):
                pine((-2.1 + i * 0.7, 1.4, -0.9 + (i % 3) * 0.15), 0.5, seed=i)
        fr = CREAM if ok else OLDD()
        for x in (-1.5, 1.5):
            box((0.2, 0.44, 2.6), fr, (x, -0.3, -0.05), bev=0.04)
        for z in (-0.1, 2.4):
            box((3.2, 0.5, 0.2), fr, (0, -0.3, z), bev=0.04)
        if ok:
            box((0.12, 0.2, 2.5), fr, (0, -0.3, 0), bev=0.02)
            box((3.0, 0.2, 0.12), fr, (0, -0.3, 1.45), bev=0.02)
            tube([(-2.3, -0.75, 2.85), (2.3, -0.75, 2.85)], 0.06, BRASS, smooth=False)
            for s in (-1, 1):
                for k in range(7):
                    tube([(s * (2.15 - k * 0.13), -0.75, 2.8), (s * (2.15 - k * 0.12), -0.72, 1.4), (s * (2.2 - k * 0.07), -0.7, -0.35)], 0.1, yarnm('#d6402f'))
            for i in range(3):
                cyl(0.17, 0.3, ('#138a8c', '#ffc53d', '#d6402f')[i], (-0.8 + i * 0.8, -0.55, 0.1), r2=0.22, n=20)
                for k in range(6):
                    ball(0.13, ('#69b95f', '#ff7fc4', '#ffffff')[(k + i) % 3], (-0.8 + i * 0.8 + 0.15 * math.cos(k), -0.55 + 0.13 * math.sin(k), 0.48 + 0.07 * (k % 3)), n=12)
        else:
            for z, r in ((0.3, 9), (1.1, -7), (1.8, 12)):
                box((3.4, 0.1, 0.32), OLD(), (0, -0.55, z), (0, r, 0), bev=0.02)
    # tiled stove (task 2), left back corner
    ok = done(2)
    with group((-3.2, 2.35, 0)):
        if ok:
            t = lambda i, j: mat(('#2a8778', '#2f9684', '#267a6d')[(i * 5 + j * 3) % 3], 0.15, coat=1)
            for (w, z0, n) in ((2.3, 0.3, 4), (1.75, 2.6, 4)):
                box((w - 0.1, w - 0.15, n * 0.55), dict(color='#1d5f55', rough=0.5), (0, 0, z0), bev=0.02)
                for f, rz in ((0, 0), (1, 90)):
                    with group(rot=(0, 0, rz)):
                        nn = int(w / 0.55)
                        for i in range(nn):
                            for j in range(n):
                                box((w / nn - 0.04, 0.12, 0.51), t(i, j), (-w / 2 + w / nn * (i + 0.5), -w / 2, z0 + j * 0.55), bev=0.06)
            box((2.6, 2.6, 0.3), CREAM, bev=0.06)
            box((2.5, 2.5, 0.18), CREAM, (0, 0, 2.48), bev=0.06)
            box((2.0, 2.0, 0.22), CREAM, (0, 0, 4.8), bev=0.07)
            poly([(-0.55, 0), (0.55, 0), (0.55, 0.7), (0.3, 1.0), (-0.3, 1.0), (-0.55, 0.7)], 0.12, IRON, (0, -1.18, 0.75), (90, 0, 0), bev=0.03)
            poly([(-0.4, 0.1), (0.4, 0.1), (0.4, 0.65), (0.22, 0.85), (-0.22, 0.85), (-0.4, 0.65)], 0.06, dict(color='#ff5a08', emit=0.45, rough=1), (0, -1.28, 0.75), (90, 0, 0), bev=0.01)
            light('POINT', (0.2, -2.9, 1.0), 110, '#ff8a30', 0.3)
            with group((0.55, -0.85, 2.68), scale=0.33):
                jug()
        else:
            box((2.3, 2.3, 2.2), mat('#77736d', 0.95, color2='#5a5753', bscale=3, bump=0.6), bev=0.05)
            box((1.6, 1.7, 1.3), mat('#6d6964', 0.95, color2='#54514d', bscale=3, bump=0.6), (0.1, 0, 2.2), (0, 3, 0), bev=0.05)
            box((0.9, 0.1, 0.8), dict(color='#1d1c1f', rough=0.9), (0, -1.15, 0.6))
            for i in range(9):
                box((0.4, 0.4, 0.12), mat('#5d7a74', 0.7), (rnd.uniform(-1, 1.4), -1.7 + rnd.uniform(-.4, .3), 0.02), (rnd.uniform(-14, 14), rnd.uniform(-14, 14), rnd.uniform(0, 90)), bev=0.02)
    # kitchen counter (task 4), right wall side
    ok = done(4)
    with group((3.3, 1.9, 0)):
        if ok:
            box((2.0, 3.4, 1.55), dict(color='#138a8c', rough=0.4, coat=0.4), (0, 0, 0.1), bev=0.05)
            box((2.25, 3.65, 0.16), woodm('#dda05c', '#b0703a', 'y'), (-0.02, 0, 1.62), bev=0.04)
            for y in (-1.1, 0, 1.1):
                box((0.08, 0.95, 1.2), dict(color='#1a9c9e', rough=0.35, coat=0.5), (-1.02, y, 0.28), bev=0.03)
                ball(0.07, BRASS, (-1.1, y + 0.3, 0.95))
            box((1.75, 0.08, 1.2), dict(color='#1a9c9e', rough=0.35, coat=0.5), (0, -1.72, 0.28), bev=0.03)
            with group((-0.3, -1.1, 1.78), scale=0.36):
                mug()
            with group((0.3, 0.1, 1.78), (0, 0, 20), 0.42):
                from items import fountain
                fountain()
            with group((-0.35, 1.0, 1.78), scale=0.34):
                jug()
        else:
            box((2.0, 3.4, 1.3), OLD('y'), (0, 0, 0), (0, -4, 3), bev=0.03)
            box((2.2, 1.7, 0.12), OLDD('y'), (0.1, 0.8, 1.42), (8, -6, 0), bev=0.02)
            box((0.1, 0.9, 0.9), OLDD(), (-1.3, -1.0, 0.0), (0, -35, 0), bev=0.02)
    # shelf (task 6), back wall right
    ok = done(6)
    with group((3.0, D / 2 - 0.75, 3.5)):
        if ok:
            for z in (0, 1.15, 2.3):
                box((2.7, 0.6, 0.12), woodm('#dda05c', '#b0703a'), (0, 0, z), bev=0.03)
            for x in (-1.3, 1.3):
                box((0.12, 0.6, 3.1), woodm('#c98a4e', '#a2662f', 'z'), (x, 0, -0.2), bev=0.03)
            x = -1.15
            r2 = random.Random(9)
            while x < 0.35:
                w = r2.uniform(0.13, 0.22)
                h = r2.uniform(0.65, 0.92)
                box((w, 0.4, h), dict(color=r2.choice(['#d6402f', '#1f5f8f', '#ffc53d', '#7a3d8f', '#2a8778', '#f07a4b']), rough=0.6), (x, 0, 1.27), bev=0.02)
                x += w + 0.01
            with group((0.8, 0, 1.27), scale=0.3):
                ballyarn(tail=False)
            for i, c in enumerate(('#d6402f', '#fbeed2', '#138a8c', '#ffc53d')):
                with group((-0.95 + i * 0.63, -0.05, 0.12), (0, 0, -30), 0.3):
                    from items import _mug
                    _mug(mat(c, 0.25, coat=0.8))
            with group((-0.6, 0, 2.42), scale=0.24):
                blankets()
            with group((0.5, 0, 2.42), (0, 0, 20), 0.3):
                from items import lantern
                lantern()
        else:
            box((2.6, 0.5, 0.12), OLDD(), (0, 0, 0.3), (0, 13, 0), bev=0.02)
            box((1.6, 0.5, 0.12), OLD(), (-0.4, 0, 1.7), (0, -7, 0), bev=0.02)
            for a in range(3):
                tube([(0.9 * math.cos(a * .5) - 1, -0.2, 2.6 - 0.9 * math.sin(a * .5)), (-1.1, -0.2, 2.6)], 0.012, '#d9d9d9', smooth=False)
    # sofa (task 5) front left
    ok = done(5)
    with group((-3.2, -1.7, 0), (0, 0, 90)):
        if ok:
            c = yarnm('#3f79c2')
            box((3.5, 1.5, 0.75), c, (0, 0, 0.2), bev=0.22, seg=5)
            box((3.7, 0.5, 1.9), c, (0, 0.7, 0.2), bev=0.22, seg=5)
            for x in (-1.75, 1.75):
                box((0.5, 1.6, 1.25), c, (x, 0, 0.2), bev=0.22, seg=5)
            for x in (-0.76, 0.76):
                box((1.48, 1.2, 0.35), yarnm('#5590d6'), (x, -0.1, 0.9), bev=0.15, seg=5)
            for x, a, b in ((-1.15, '#ffc53d', '#fdf6ea'), (1.1, '#d6402f', '#fdf6ea')):
                with group((x, 0.2, 1.65), (62, 0, 6), 0.46):
                    _pillow(a, b)
            box((0.95, 0.12, 1.0), yarnm('#fdf6ea'), (0.2, -0.75, 0.32), bev=0.05)
            box((0.95, 1.2, 0.1), yarnm('#fdf6ea'), (0.2, -0.15, 1.23), bev=0.05)
        else:
            c = mat('#7d7a78', 0.95, color2='#5f5a56', bump=0.5)
            box((3.4, 1.4, 0.6), c, (0, 0, 0.1), (0, 4, 0), bev=0.15)
            box((3.5, 0.4, 1.4), c, (0, 0.75, 0.1), (0, -3, 0), bev=0.15)
            for i in range(3):
                tube([(0.1 * math.cos(t * 1.3), 0.1 * math.sin(t * 1.3), t * 0.03) for t in range(16)], 0.018, STEEL, (-0.8 + i * 0.7, -0.1, 0.72))
    # chandelier (task 7)
    if done(7):
        with group((0.4, -0.6, 5.2), scale=0.95):
            chandelier()
        tube([(0.4, -0.6, 8.3), (0.4, -0.6, 8.7)], 0.05, BRASS, smooth=False)
        light('POINT', (0.4, -0.9, 5.8), 260, '#ffdca0', 0.7)
    else:
        tube([(0.4, -0.6, 8.6), (0.42, -0.6, 7.0)], 0.03, DARK, smooth=False)
        ball(0.16, dict(color='#4a4a4e', rough=0.3), (0.42, -0.6, 6.85))
    # table (task 8)
    with group((1.1, -1.7, 0)):
        if done(8):
            cyl(1.35, 0.14, woodm('#dda05c', '#b0703a'), (0, 0, 1.15), bev=0.04)
            cyl(1.0, 0.02, dict(color='#fdf6ea', rough=0.9), (0, 0, 1.29), bev=0)
            cyl(0.18, 1.15, woodm('#a2662f', '#7f4c20', 'z'))
            cyl(0.6, 0.12, woodm('#a2662f', '#7f4c20'))
            with group((0, 0.15, 1.31), scale=0.42):
                cake()
            for a in (-150, -40, 60):
                r = math.radians(a)
                with group((0.98 * math.cos(r), 0.98 * math.sin(r), 1.29), (0, 0, a), 0.25):
                    mug()
            for a in (-125, -20):
                r = math.radians(a)
                with group((1.95 * math.cos(r), 1.95 * math.sin(r), 0)):
                    cyl(0.48, 0.14, RED, (0, 0, 0.7), bev=0.05)
                    for k in range(3):
                        b = TAU * k / 3 + 0.4
                        tube([(0.25 * math.cos(b), 0.25 * math.sin(b), 0.72), (0.42 * math.cos(b), 0.42 * math.sin(b), 0)], 0.06, woodm('#a2662f', '#7f4c20', 'z'), smooth=False)
        else:
            cyl(1.3, 0.12, OLD(), (0.2, 0, 0.42), (0, 24, 0), bev=0.02)
            box((0.16, 0.16, 1.0), OLDD('z'), (-0.7, 0.3, 0), (0, -8, 0))
            box((0.7, 0.7, 0.1), OLDD(), (-0.9, -1.2, 0.02), (0, 0, 30))
    camera((3.2, -21, 11.6), (-0.1, 0.1, 4.0), lens=47)
    return {1: (-0.6, 3.6, 3.9), 2: (-3.2, 1.2, 2.2), 3: (0.2, -3.2, 0), 4: (2.6, 1.0, 1.6), 5: (-2.8, -1.7, 1.2), 6: (3, 3.2, 5), 7: (0.4, -0.6, 6.6), 8: (1.1, -1.9, 1.2)}


# ================================================================= Area 3: summit observatory at night
def area3(done):
    world('#141d52', '#5a4a9a', 0.85)
    light('SUN', (8, -8, 14), 1.5, '#a9c0ff', 2, (0, 3, 0))
    light('AREA', (-8, -10, 9), 500, '#8d8cff', 8, (0, 2, 2))
    rnd = random.Random(8)

    def ground(x, y):
        z = 0.5 * hnoise(x, y, 0.25, 6) + 0.12 * hnoise(x, y, 0.9, 2)
        top = 1 / (1 + math.exp((math.hypot(x * 0.8, (y - 2) * 0.62) - 8.8) * 0.9))
        return z * 0.5 * top - 7 * (1 - top)
    terrain(ground, -24, 24, -16, 26, 180, 160, dict(color='#dfe8ff', rough=0.75, bump=0.25, bscale=1.2))
    mountains(30, 44, 8, 21.3, '#5a69a6', '#c9d5fb', base=-9, width=90, valley=0.3)
    mountains(64, 50, 10, 2.1, '#6b76b3', '#b9c6f3', base=-7, width=140)
    # stars, moon, aurora
    for i in range(210):
        x, z = rnd.uniform(-36, 36), rnd.uniform(2, 38)
        ball(rnd.choice((0.06, 0.08, 0.1, 0.17)), dict(color=rnd.choice(['#ffffff', '#ffe9b8', '#bcd4ff']), emit=5), (x, 125, z), n=8)
    ball(2.3, dict(color='#fff0c4', emit=1.1), (17, 122, 27))
    for k, (c, z0) in enumerate((('#46f0b0', 9), ('#7f8dff', 13), ('#e07bff', 17))):
        for i in range(150):
            x = -48 + i * 0.64
            z = z0 + 2.6 * math.sin(x * 0.11 + k) + 0.7 * math.sin(x * 0.43)
            m = bpy.data.materials.get('au%d' % k)
            if not m:
                m = bpy.data.materials.new('au%d' % k)
                m.use_nodes = True
                nt = m.node_tree
                nt.nodes.clear()
                o = nt.nodes.new('ShaderNodeOutputMaterial')
                mx = nt.nodes.new('ShaderNodeMixShader')
                tr = nt.nodes.new('ShaderNodeBsdfTransparent')
                em = nt.nodes.new('ShaderNodeEmission')
                em.inputs[0].default_value = rgb(c)
                em.inputs[1].default_value = 0.8
                tc = nt.nodes.new('ShaderNodeTexCoord')
                sp = nt.nodes.new('ShaderNodeSeparateXYZ')
                r = nt.nodes.new('ShaderNodeValToRGB')
                r.color_ramp.elements[0].position = 0.0
                r.color_ramp.elements[0].color = (0, 0, 0, 1)
                e = r.color_ramp.elements.new(0.18)
                e.color = (0.38, 0.38, 0.38, 1)
                r.color_ramp.elements[-1].color = (0, 0, 0, 1)
                nt.links.new(tc.outputs['Generated'], sp.inputs[0])
                nt.links.new(sp.outputs['Z'], r.inputs[0])
                nt.links.new(r.outputs[0], mx.inputs[0])
                nt.links.new(tr.outputs[0], mx.inputs[1])
                nt.links.new(em.outputs[0], mx.inputs[2])
                nt.links.new(mx.outputs[0], o.inputs[0])
            box((0.645, 0.02, 11 + 1.2 * math.sin(i * 0.4) + 0.5 * math.sin(i * 1.3)), m, (x, 118 - k * 2, z), bev=0)
    for i, (x, y, s) in enumerate(((-6.6, 6.5, 1.4), (-7.0, 2.2, 1.1), (7.2, 7.2, 1.3), (6.9, -3.3, 0.95), (-6.3, -4.2, 1.0), (5.2, 10, 1.2), (-4.4, 10, 1.3))):
        pine((x, y, ground(x, y)), s, seed=60 + i, c='#2b6b66')
    stone = lambda k: mat(('#8f93ad', '#a3a6bd', '#7f84a0')[k % 3], 0.8, bump=0.3, bscale=3)
    warm = dict(color='#ffb648', emit=1.2)
    # path (task 1)
    path = [(-0.3 + 0.9 * math.sin(i * 0.42), -6.6 + i * 0.62) for i in range(13)]
    if done(1):
        for i, (x, y) in enumerate(path):
            for k in (-1, 0, 1):
                poly(rrect(0.78, 0.52, 0.16), 0.14, stone(i + k + 3), (x + k * 0.82 + (i % 2) * 0.2, y, 0.02), (0, 0, rnd.uniform(-6, 6)), bev=0.04)
        for i in (0, 3, 6, 9):
            heap((path[i][0] - 2.0, path[i][1], -0.05), 0.55, i, 0.5, dict(color='#dfe8ff', rough=0.75))
            heap((path[i][0] + 2.2, path[i][1], -0.05), 0.55, i + 5, 0.5, dict(color='#dfe8ff', rough=0.75))
    else:
        for i, (x, y) in enumerate(path[:11:2]):
            heap((x + rnd.uniform(-.7, .7), y, -0.1), rnd.uniform(0.9, 1.4), i + 20, 0.5, dict(color='#dfe8ff', rough=0.75))
        for i in range(5):
            rock(rnd.uniform(0.25, 0.5), (rnd.uniform(-2, 2), -5.5 + i * 1.2, 0.15), seed=i)
    # observatory: tower, steps + railing (2), dome (3), telescope (4)
    ob = (-1.2, 4.6)
    ok2, ok3 = done(2), done(3)
    with group((*ob, 0)):
        cyl(3.35, 0.7, stone(1), (0, 0, -0.2), bev=0.08)
        wall = dict(color='#f3ead8', rough=0.6) if ok3 else mat('#8e8c93', 0.95, color2='#6f6c75', bscale=2, bump=0.5)
        cyl(2.7, 3.2, wall, (0, 0, 0.4), bev=0.05, n=64)
        for z in (0.5, 3.4):
            ring(2.86, 2.6, 0.24, dict(color='#1f3a6f', rough=0.4, coat=0.5) if ok3 else stone(2), (0, 0, z), n=64)
        for a in (-140, -40):
            r = math.radians(a)
            with group((2.68 * math.cos(r), 2.68 * math.sin(r), 1.75), (0, 0, a + 90)):
                poly([(-0.42, 0), (0.42, 0), (0.42, 0.8), (0.2, 1.12), (-0.2, 1.12), (-0.42, 0.8)], 0.12, dict(color='#1f3a6f', rough=0.4) if ok3 else stone(0), (0, 0.02, -0.08), (90, 0, 0), bev=0.02)
                poly([(-0.3, 0), (0.3, 0), (0.3, 0.7), (0.12, 0.95), (-0.12, 0.95), (-0.3, 0.7)], 0.06, warm if ok3 else dict(color='#22253a'), (0, -0.09, 0), (90, 0, 0), bev=0.01)
        with group((0, -2.62, 0.45)):
            poly([(-0.72, 0), (0.72, 0), (0.72, 1.5), (0.35, 2.05), (-0.35, 2.05), (-0.72, 1.5)], 0.25, stone(1), (0, 0.05, 0), (90, 0, 0), bev=0.04)
            poly([(-0.54, 0), (0.54, 0), (0.54, 1.4), (0.26, 1.82), (-0.26, 1.82), (-0.54, 1.4)], 0.12, dict(color='#7a3d8f', rough=0.4, coat=0.5) if ok2 else OLDD('z'), (0, -0.18, 0), (90, 0, 0), bev=0.02)
            if ok2:
                poly(star(0.3, 0.13), 0.05, warm, (0, -0.3, 1.2), (90, 0, 0), bev=0.005)
                ball(0.07, GOLD, (0.36, -0.36, 0.8))
        if ok2:
            for k in range(3):
                cyl(1.5 - 0.0 + k * 0.35, 0.18, stone(k), (0, -2.9, 0.28 - k * 0.17), bev=0.04)
            for i in range(17):
                a = math.radians(-70 + 360 * (i + 1) / 20)
                cyl(0.05, 0.8, GOLD, (3.15 * math.cos(a), 3.15 * math.sin(a), 0.5), n=12)
            tube([(3.15 * math.cos(math.radians(-52 + 324 * i / 60)), 3.15 * math.sin(math.radians(-52 + 324 * i / 60)), 1.32) for i in range(61)][:57], 0.06, GOLD)
        else:
            for k in range(4):
                box((0.7, 0.4, 0.2), stone(k), (-0.9 + k * 0.6, -3.3 - 0.2 * (k % 2), 0.0), (rnd.uniform(-15, 15), rnd.uniform(-15, 15), rnd.uniform(-30, 30)), bev=0.03)
        # dome with slit facing the viewer's right
        cop = dict(color='#2f8f9c', rough=0.3, metal=0.3, coat=0.6) if ok3 else mat('#6b6f7c', 0.9, color2='#5a4a48', bscale=2)
        R = 2.62
        n, mm = 40, 14
        vs, fs = [], []
        for j in range(mm + 1):
            t = math.pi / 2 * j / mm
            for i in range(n + 1):
                a = TAU * i / n
                vs.append((R * math.cos(t) * math.cos(a), R * math.cos(t) * math.sin(a), R * math.sin(t)))
        slit = -58
        for j in range(mm):
            for i in range(n):
                ad = (360 * (i + 0.5) / n - slit + 180) % 360 - 180
                t = math.pi / 2 * (j + 0.5) / mm
                if abs(math.radians(ad)) * math.cos(t) * R < 0.62 and abs(ad) < 90 and j > 0:
                    continue
                if not ok3 and hnoise(i * 0.8, j * 0.9, 0.5, 9.1) > 0.18:
                    continue
                fs.append((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))
        me = bpy.data.meshes.new('d')
        me.from_pydata(vs, [], fs)
        o = add(me, cop, (0, 0, 3.62))
        sm = o.modifiers.new('s', 'SOLIDIFY')
        sm.thickness = 0.12
        for k in range(10):
            a = TAU * k / 10
            if abs((math.degrees(a) - slit + 180) % 360 - 180) < 20:
                continue
            tube([((R + 0.03) * math.cos(t) * math.cos(a), (R + 0.03) * math.cos(t) * math.sin(a), 3.62 + (R + 0.03) * math.sin(t)) for t in [math.pi / 2 * i / 12 for i in range(13)]], 0.05, GOLD if ok3 else RUST)
        ball(0.22, GOLD if ok3 else RUST, (0, 0, 3.62 + R + 0.12))
        if ok3:
            light('POINT', (0.4, -0.7, 4.2), 130, '#ffb765', 0.4)
        if done(4):
            s = math.radians(slit)
            with group((0.25 * math.cos(s), 0.25 * math.sin(s), 4.5), (0, 48, slit)):
                cyl(0.55, 2.6, dict(color='#f7f1e4', rough=0.25, coat=1), (0, 0, 0), bev=0.05)
                cyl(0.66, 0.55, GOLD, (0, 0, 2.5), bev=0.06)
                ball((0.55, 0.55, 0.12), dict(color='#9fe2ff', emit=1.2, rough=0.05), (0, 0, 3.05))
                torus(0.57, 0.08, GOLD, (0, 0, 1.2))
                cyl(0.16, 1.6, GOLD, (-0.75, 0, 0.7), bev=0.03)
        # shutter rails
    # lanterns (task 5)
    for i, (x, y) in enumerate(((-3.0, -4.8), (2.4, -4.2), (-2.9, -1.2), (2.5, -0.6))):
        if done(5):
            lamp((x, y, ground(x, y)), True, 1.7, 1.0, 110)
            crystal(0.4, 0.12, VIO, (x + 0.4, y, ground(x, y)), emit=2)
        else:
            with group((x, y, ground(x, y)), (0, 14 if i % 2 else -20, 0)):
                cyl(0.08, 1.2 if i % 2 else 0.8, RUST, n=12)
    # armillary sphere (task 6)
    with group((4.3, -1.7, 0)):
        cyl(1.0, 0.3, stone(0), (0, 0, -0.1), bev=0.05)
        cyl(0.42, 1.1, stone(1), (0, 0, 0.2), r2=0.32, bev=0.05)
        if done(6):
            with group((0, 0, 2.35)):
                torus(1.05, 0.06, GOLD, rot=(90, 0, 25))
                torus(1.0, 0.06, GOLD, rot=(35, 20, 0))
                torus(0.95, 0.09, GOLD, rot=(70, -35, 0))
                ball(0.34, dict(color='#ffd66b', emit=1.6))
                ball(0.15, '#46c8f5', (0.66, -0.2, 0.2))
                ball(0.11, '#ff7fc4', (-0.55, -0.35, -0.25))
                ball(0.13, '#69e0a0', (-0.2, -0.5, 0.55))
        else:
            torus(0.8, 0.06, RUST, (0.6, -0.8, 0.3), (24, 20, 0))
            torus(0.75, 0.05, RUST, (0.2, 0, 1.45), (60, 25, 0))
    # hangar (task 7) with gondola 7 (task 8)
    ok = done(7)
    with group((4.6, 4.3, 0), (0, 0, -16)):
        w = woodm('#8f5a36', '#6d4022', 'z') if ok else OLDD('z')
        for x in (-1.75, 1.75):
            box((0.3, 3.4, 3.4), w, (x, 0.4, 0), bev=0.04)
        box((3.7, 0.3, 3.4), w, (0, 2.0, 0), bev=0.04)
        box((3.8, 0.34, 0.5), woodm('#6d4022', '#52301a') if ok else OLDD(), (0, -1.3, 3.1), bev=0.04)
        poly([(-1.9, 0), (1.9, 0), (0, 1.35)], 0.2, w, (0, -1.15, 3.5), (90, 0, 0), bev=0.02)
        with group((0, 0.3, 3.45), (0, 0, 90)):
            snowroof(4.2, 4.6, 1.55, (0, 0, 0), OLDD(), shingle=lambda k, i: mat(('#4a5a9a', '#53649f', '#435290')[(k * 7 + i * 3) % 3], 0.6))
        if ok:
            box((3.3, 3.0, 0.1), woodm('#a2662f', '#7f4c20', 'y'), (0, 0.4, 0.05))
            for s in (-1, 1):
                with group((s * 1.7, -1.35, 0.1), (0, 0, 0)):
                    box((1.5, 0.14, 2.9), TEAL, (s * 0.8, -0.05, 0), bev=0.03)
                    box((1.6, 0.06, 0.2), CREAM, (s * 0.8, -0.15, 1.35), (0, s * 52, 0), bev=0.02)
            if done(8):
                light('POINT', (0, -2.6, 3.4), 170, '#ffc56b', 0.4)
                with group((0, -0.2, 0.16)):
                    gondola('#ffb52e', num='7', arm=False, gold=True, s=1.12)
                bunting((-1.7, -1.6, 3.5), (1.7, -1.6, 3.5), 9, 0.45)
            else:
                with group((0, 0.35, 0.16)):
                    # covered with a dust sheet
                    box((2.4, 2.0, 2.5), dict(color='#c9cbe0', rough=0.95, bump=0.7, bscale=1.6), bev=0.3, seg=6)
                    box((2.7, 2.3, 0.4), dict(color='#c9cbe0', rough=0.95, bump=0.7, bscale=1.6), bev=0.15, seg=4)
        else:
            for i in range(6):
                box((0.55, 0.12, 3.1), OLD('z'), (-1.4 + i * 0.56, -1.32, 0), (0, rnd.uniform(-2, 2), 0), bev=0.02)
            for r in (32, -32):
                box((3.6, 0.1, 0.3), OLDD(), (0, -1.45, 1.4), (0, r, 0), bev=0.02)
            heap((0.4, -2.0, 0), 1.1, 4, 0.6, dict(color='#dfe8ff', rough=0.75))
    camera((0.9, -24, 10.8), (0.45, 4.0, 4.1), lens=47)
    return {1: (0, -4.4, .3), 2: (-1.2, 1.4, .8), 3: (-2.4, 2.8, 5), 4: (-0.2, 2.6, 6.4), 5: (-2.9, -1.2, 1.9), 6: (4.3, -1.8, 2.2), 7: (4.2, 2.8, 2.6), 8: (4.2, 2.6, 1.2)}


AREAS = {1: area1, 2: area2, 3: area3}
