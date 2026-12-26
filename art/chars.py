"""Portrait busts of the cast: python chars.py OUT_DIR [size] [samples] [id ...]"""
import sys
from functools import partial

from items import BRASS, GLASS, GOLD, STEEL, IRON, WOOL, fluff, yarnm, gear
from lib import *
from lib import _bm, bmesh

BLACK = dict(color='#1a1418', rough=0.12, coat=1)


CHIN = (0.0, 0.30)  # how far the lower face is pushed forward, how much it narrows


def _shape(x, y, z, chin=CHIN):
    """Unit sphere -> head: soft cheeks, small chin."""
    t = max(0.0, -z)
    cheek = 1 + 0.05 * math.exp(-((z + 0.3) / 0.28) ** 2)
    return x * 0.95 * cheek * (1 - chin[1] * t ** 2.2), y * 0.92 * (1 - 0.16 * t ** 2) - chin[0] * t ** 2, z * 1.0


def on_face(x, z, out=0.0, chin=CHIN):
    """Point on the front of the head at (x, z), moved outwards by `out`."""
    uz = max(-0.99, min(0.99, z))
    ux = min(0.98, abs(x / _shape(1, 0, uz, chin)[0]))
    uy = math.sqrt(max(0.0, 1 - uz * uz - ux * ux))
    return Vector((x, _shape(0, -uy, uz, chin)[1] - out, z))


def facemat(color, spots, chin=CHIN):
    """Skin with soft painted spots: (x, z, radius, colour, strength, edge 0 soft .. 1 hard)."""
    m = bpy.data.materials.new('face')
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 0.48
    b.inputs['Subsurface Weight'].default_value = 0.18
    b.inputs['Subsurface Radius'].default_value = (0.2, 0.08, 0.05)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    last = None
    for x, z, r, c, strength, edge in spots:
        d = nt.nodes.new('ShaderNodeVectorMath')
        d.operation = 'DISTANCE'
        d.inputs[1].default_value = on_face(x, z, chin=chin)
        nt.links.new(tc.outputs['Object'], d.inputs[0])
        f = nt.nodes.new('ShaderNodeMapRange')
        f.interpolation_type = 'SMOOTHSTEP'
        f.inputs['From Min'].default_value = r * edge
        f.inputs['From Max'].default_value = r
        f.inputs['To Min'].default_value = strength
        f.inputs['To Max'].default_value = 0
        nt.links.new(d.outputs['Value'], f.inputs['Value'])
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        cols = [i for i in mx.inputs if i.type == 'RGBA']
        cols[0].default_value, cols[1].default_value = rgb(color), rgb(c)
        if last:
            nt.links.new(last, cols[0])
        nt.links.new(f.outputs[0], mx.inputs[0])
        last = next(o for o in mx.outputs if o.type == 'RGBA')
        nt.links.new(last, b.inputs['Base Color'])
    return m


def face(color, iris, brow, blush='#ee7f6c', lashes=False, mouth='smile', freckles=None, brow_r=0.036, nose=0.085, lip='#a5483f', chin=CHIN):
    """Head of radius 1 at the origin, looking towards -y. Returns the plain skin material."""
    sk = mat(color, 0.48, sss=0.18)
    at = partial(on_face, chin=chin)
    spots = [(s * 0.55, -0.36, 0.27, blush, 0.6, 0.0) for s in (-1, 1)] + [(0, -0.25, 0.2, blush, 0.3, 0.0)]
    if freckles:
        spots += [(s * x, z, 0.024, freckles, 0.75, 0.4) for s in (-1, 1) for x, z in ((0.40, -0.30), (0.50, -0.27), (0.46, -0.36), (0.58, -0.34))]

    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=48, radius=1)
        for v in bm.verts:
            v.co = Vector(_shape(*v.co, chin))
    add(_bm(f), facemat(color, spots, chin), smooth=True).data.shade_smooth()
    for s in (-1, 1):
        ball((0.1, 0.13, 0.19), sk, (s * 0.95, 0.06, -0.16), (0, s * 10, s * -18))
        p = at(s * 0.36, -0.08, -0.035)
        with group(p, (4, 0, s * 20)):
            ball((0.185, 0.085, 0.235), dict(color='#fffdfa', rough=0.2, coat=0.6), n=40)
            ball((0.148, 0.05, 0.192), dict(color=iris, rough=0.25, coat=1), (-s * 0.022, -0.052, -0.012), n=40)
            ball((0.088, 0.04, 0.12), BLACK, (-s * 0.022, -0.074, -0.008), n=32)
            ball((0.05, 0.02, 0.058), dict(color='#ffffff', emit=1.6), (-0.055, -0.108, 0.075), n=16)
            ball((0.024, 0.014, 0.026), dict(color='#ffffff', emit=1.2), (0.045, -0.104, -0.085), n=12)
            arc = [(0.2 * math.cos(math.radians(a)) * s, -0.05 - 0.03 * math.sin(math.radians(a)), 0.243 * math.sin(math.radians(a))) for a in range(168, 12, -13)]
            if lashes:
                arc.append((s * 0.262, -0.01, 0.105))
            tube(arc, 0.03 if lashes else 0.02, '#2b1a1c', radii=[0.35 + 0.95 * math.sin(math.pi * min(1, i / (len(arc) - 1) * 0.8 + 0.05)) for i in range(len(arc))])
        pts = [at(s * x, z, 0.012) for x, z in ((0.17, 0.27), (0.30, 0.335), (0.44, 0.325), (0.56, 0.245))]
        tube(pts, brow_r, brow, radii=[0.8, 1.15, 0.95, 0.3])
    ball((nose, nose * 0.9, nose * 0.85), mat(color, 0.45, sss=0.2), at(0, -0.27, 0.01))
    if mouth == 'smile':
        tube([at(x, z, 0.004) for x, z in ((-0.2, -0.465), (-0.12, -0.535), (0, -0.56), (0.12, -0.535), (0.2, -0.465))], 0.021, lip, radii=[0.5, 1, 1.1, 1, 0.5])
    elif mouth == 'open':
        n = 22
        rim = [(0.205 * math.cos(math.pi * i / n), -0.475 - 0.175 * math.sin(math.pi * i / n) ** 0.9) for i in range(n + 1)]
        top = [(-0.205 + 0.41 * i / 10, -0.475 - 0.028 * math.sin(math.pi * i / 10)) for i in range(1, 10)]

        def patch(outline, m, out):
            c = (sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline))
            vs = [at(*c, out)] + [at(c[0] + (x - c[0]) * k, c[1] + (z - c[1]) * k, out) for k in (0.5, 1) for x, z in outline]
            q = len(outline)
            fs = [(0, 1 + i, 1 + (i + 1) % q) for i in range(q)] + [(1 + i, 1 + q + i, 1 + q + (i + 1) % q, 1 + (i + 1) % q) for i in range(q)]
            me = bpy.data.meshes.new('p')
            me.from_pydata(vs, [], fs)
            add(me, m)
        outline = rim + top
        patch(outline, dict(color='#7d2a33', rough=0.6), 0.006)
        patch([(x * 0.6, -0.622 + (z + 0.622) * 0.42) for x, z in [(0.2 * math.cos(TAU * i / 20), -0.60 + 0.07 * math.sin(TAU * i / 20)) for i in range(20)]], dict(color='#ec7f82', rough=0.5), 0.01)
        teeth = [(0.165 * math.cos(math.pi * i / 12), -0.497 - 0.045 * math.sin(math.pi * i / 12)) for i in range(13)]
        patch(teeth, dict(color='#ffffff', rough=0.3), 0.014)
        tube([at(x, z, 0.006) for x, z in outline], 0.013, lip, closed=True)
    return sk


HAIR_C, HAIR_R = Vector((0, 0.1, 0.07)), Vector((1.0, 0.99, 1.04))


def strand(a, b, r, m, lift=0.0, tail=(), radii=None, n=9):
    """Lock of hair lying on the skull from direction a to direction b, then hanging along `tail`."""
    a, b = Vector(a).normalized(), Vector(b).normalized()
    ang = a.angle(b)
    pts = []
    for i in range(n + 1):
        t = i / n
        d = (a * math.sin((1 - t) * ang) + b * math.sin(t * ang)) / math.sin(ang)
        pts.append(HAIR_C + Vector([d[k] * (HAIR_R[k] + lift) for k in range(3)]))
    pts += [Vector(p) for p in tail]
    q = len(pts) - 1
    tube(pts, r, m, radii=radii or [0.55 + 0.6 * math.sin(math.pi * min(1, 0.12 + 0.62 * i / q)) if i < q else 0.12 for i in range(q + 1)])


def body(c, w=1.25, m=None):
    m = m or dict(color=c, rough=0.75, sheen=0.3)
    cyl(0.4, 0.7, m, (0, 0.1, -1.5))
    lathe([(0, -1.18), (0.45, -1.22), (0.95, -1.42), (w, -1.85), (w * 1.05, -2.6), (0, -2.6)], m)
    for s in (-1, 1):
        ball((0.42, 0.48, 0.7), m, (s * w * 0.95, 0, -2.0), (0, s * -14, 0))


def juna():
    hair = mat('#c8552b', 0.42, color2='#a8401f', bscale=3, stretch=(2, 2, .4), coat=0.25)
    dark = mat('#a03c1e', 0.5)
    sk = face('#f7c9a6', '#2f9a78', dark, lashes=True, mouth='open', freckles='#c47c52', brow_r=0.032, nose=0.07, chin=(0.45, 0.18))
    # hair: skull, side parting, swept fringe, loose locks beside the face
    ball((0.985, 0.93, 1.0), hair, (0, 0.17, 0.09), n=48)
    ball((0.86, 0.6, 0.8), hair, (0, 0.45, -0.35), n=40)
    part = (-0.32, -0.42, 0.9)
    for b, r in (((0.35, -0.86, 0.50), 0.13), ((0.62, -0.74, 0.40), 0.15), ((0.84, -0.55, 0.24), 0.16), ((0.97, -0.28, 0.12), 0.17), ((1, 0.05, 0.1), 0.18), ((0.9, 0.4, 0.2), 0.2),
                 ((-0.66, -0.72, 0.42), 0.12), ((-0.86, -0.52, 0.26), 0.14), ((-0.97, -0.26, 0.12), 0.16), ((-1, 0.1, 0.1), 0.18), ((-0.9, 0.45, 0.2), 0.2)):
        strand(part, b, r, hair, 0.0)
    strand(part, (0.97, -0.42, 0.0), 0.12, hair, 0.05, [(1.05, -0.40, -0.35), (0.97, -0.47, -0.66), (0.84, -0.55, -0.86)])
    strand(part, (-0.97, -0.42, 0.0), 0.12, hair, 0.05, [(-1.05, -0.40, -0.35), (-0.98, -0.46, -0.62), (-0.88, -0.5, -0.78)])
    # braid over the shoulder
    path = [Vector(p) for p in ((0.74, 0.25, -0.72), (0.86, 0.0, -0.98), (0.88, -0.32, -1.24), (0.82, -0.58, -1.5), (0.74, -0.74, -1.76), (0.68, -0.84, -2.02))]
    k = 0
    for i in range(len(path) - 1):
        for t in (0, 0.5):
            p = path[i].lerp(path[i + 1], t)
            r = 0.225 - 0.011 * k
            for sd in (-1, 1):
                ball((r * 0.72, r * 0.8, r * 1.05), hair, p + Vector((sd * r * 0.42, 0, 0)), (0, sd * 32, 0), n=20)
            k += 1
    torus(0.1, 0.05, dict(color='#138a8c', rough=0.6), (0.68, -0.84, -2.1))
    ball((0.12, 0.12, 0.2), hair, (0.67, -0.86, -2.27), n=20)
    # goggles worn as a hair band
    with group((0, 0.12, 0.12), (-20, 0, 0)):
        lathe([(1.045, 0.36), (1.075, 0.42), (1.055, 0.58), (1.02, 0.6)], dict(color='#4b3326', rough=0.7))
        for s in (-1, 1):
            with group((s * 0.27, -1.04, 0.5), (78, 0, s * 15)):
                cyl(0.235, 0.1, BRASS, (0, 0, -0.02), bev=0.03)
                torus(0.215, 0.045, BRASS, (0, 0, 0.09))
                ball((0.2, 0.2, 0.07), dict(color='#4cc3e6', rough=0.05, coat=1, emit=0.12), (0, 0, 0.09))
        box((0.12, 0.08, 0.07), BRASS, (0, -1.1, 0.47), bev=0.02)
    # neck, knitted jumper with collar, dungarees
    cyl(0.27, 0.6, sk, (0, 0.12, -1.42))
    knit = yarnm('#fbe6bd')
    lathe([(0, -1.2), (0.4, -1.24), (0.72, -1.4), (0.94, -1.72), (1.0, -2.6), (0, -2.6)], knit)
    torus(0.36, 0.13, knit, (0, 0.06, -1.24), (6, 0, 0))
    for s in (-1, 1):
        ball((0.33, 0.4, 0.75), knit, (s * 0.92, 0.05, -2.12), (0, s * -10, 0))
    tl = dict(color='#138a8c', rough=0.75)
    poly(rrect(1.05, 1.0, 0.14), 0.12, tl, (0, -0.86, -2.42), (80, 0, 0), bev=0.04)
    for s in (-1, 1):
        tube([(s * 0.44, -0.98, -1.98), (s * 0.5, -0.8, -1.6), (s * 0.5, -0.3, -1.3), (s * 0.46, 0.1, -1.2)], 0.095, tl)
        cyl(0.085, 0.07, BRASS, (s * 0.44, -1.0, -2.05), (84, 0, 0))


def korbi():
    w = mat('#f4f1ea', 0.85, bump=0.5, bscale=6, stretch=(3, 3, .7))
    sk = face('#f0b690', '#3a78c4', w, mouth=None, blush='#e2604f', brow_r=0.06, nose=0.15)
    rnd = random.Random(2)
    for i in range(70):  # beard
        a = math.radians(rnd.uniform(-100, 100))
        t = rnd.random()
        r = 0.97 - 0.3 * t
        ball((0.2, 0.17, 0.27), w, (r * math.sin(a), -r * math.cos(a) * 0.88 - 0.05 * t, -0.62 - 0.75 * t * (0.45 + 0.55 * math.cos(a))), (0, math.degrees(-a) * 0.25, 0), n=14)
    for s in (-1, 1):  # moustache
        tube([(0.02 * s, -1.0, -0.40), (0.22 * s, -1.03, -0.45), (0.44 * s, -0.95, -0.52), (0.62 * s, -0.84, -0.42)], 0.125, w, radii=[0.8, 1.15, 0.8, 0.25])
        ball((0.2, 0.3, 0.4), w, (s * 0.93, 0.1, -0.15))
    navy = dict(color='#24447a', rough=0.7, sheen=0.4)
    lathe([(0, 1.42), (0.9, 1.38), (1.2, 1.2), (1.18, 1.05), (1.0, 0.82), (1.0, 0.56), (0, 0.56)], navy, (0, 0.08, 0.02), (6, 0, 0))
    ring(1.03, 0.9, 0.22, dict(color='#d6402f', rough=0.5), (0, 0.06, 0.6), (6, 0, 0))
    with group((0, -0.78, 0.62), (14, 0, 0)):
        poly([(0.78 * math.cos(t), -0.5 * math.sin(t)) for t in [math.pi * i / 16 for i in range(17)]], 0.07, dict(color='#1a1c26', rough=0.15, coat=1), bev=0.03)
    with group((0, -1.2, 0.98), (112, 0, 0)):
        cyl(0.2, 0.06, GOLD)
        text('7', 0.28, navy, (0, 0, 0.07), (0, 0, 0))
    body('#24447a', 1.35, navy)
    for z in (-1.95, -2.35):
        for s in (-1, 1):
            ball(0.09, GOLD, (s * 0.3, -1.33, z))
    for s in (-1, 1):
        box((0.6, 0.45, 0.08), GOLD, (s * 1.05, -0.1, -1.42), (0, s * 28, 0), bev=0.03)


def edda():
    hair = mat('#e4e5f0', 0.4, color2='#bcc0d6', bscale=3, stretch=(2, 2, .4), coat=0.3)
    sk = face('#a9694a', '#6b4526', mat('#c9ccdd', 0.6), blush='#c04f38', lashes=True, mouth='smile', nose=0.09, lip='#8c2f33')
    ball((0.985, 0.93, 1.0), hair, (0, 0.17, 0.09), n=48)
    part = (0.0, -0.25, 1.0)
    for sd in (-1, 1):
        for b, r in (((0.36, -0.86, 0.52), 0.13), ((0.62, -0.74, 0.42), 0.15), ((0.84, -0.55, 0.26), 0.16), ((0.97, -0.28, 0.12), 0.17), ((1, 0.05, 0.05), 0.18), ((0.9, 0.4, 0.1), 0.2)):
            strand(part, (sd * b[0], b[1], b[2]), r, hair)
        ball(0.07, dict(color='#46c8f5', rough=0.1, coat=1, emit=0.2), (sd * 0.98, -0.1, -0.44))
        for k in (0, 1):  # laughter lines
            tube([on_face(sd * 0.63, -0.02 - 0.09 * k, 0.0), on_face(sd * 0.73, 0.01 - 0.11 * k, 0.0)], 0.008, '#8a5238')
    # bun with a star pin
    for i in range(3):
        torus(0.34 - 0.11 * i, 0.17, hair, (0, 0.15, 1.2 + 0.14 * i), (0, 6 * (i - 1), 0))
    tube([(-0.72, 0.0, 1.14), (0.72, -0.12, 1.56)], 0.04, BRASS, smooth=False)
    poly(star(0.18, 0.085), 0.07, dict(color='#ffd66b', emit=0.5), (0.75, -0.14, 1.58), (90, 0, 0), bev=0.015)
    g = dict(color='#7a3d8f', rough=0.2, coat=1)
    for sd in (-1, 1):
        torus(0.31, 0.036, g, on_face(sd * 0.36, -0.08, 0.13), (90, 0, sd * 14))
        tube([(sd * 0.68, -0.86, 0.0), (sd * 0.93, -0.45, 0.0), (sd * 0.99, 0, -0.04)], 0.03, g)
    tube([(-0.07, -1.05, -0.04), (0, -1.08, -0.01), (0.07, -1.05, -0.04)], 0.032, g)
    cyl(0.27, 0.6, sk, (0, 0.12, -1.42))
    body('#3a2f6b', 0.98, yarnm('#3a2f6b'))
    sh = yarnm('#9a6bcf')
    for i, (q, z) in enumerate(((0.36, -1.2), (0.56, -1.33), (0.78, -1.47), (0.97, -1.64), (1.07, -1.82))):
        torus(q, 0.15, sh, (0, 0.02, z), (6, 0, 0))
    for i in range(6):
        a = math.radians(-150 + i * 24)
        poly(star(0.1, 0.045), 0.04, GOLD, (1.23 * math.cos(a), 1.21 * math.sin(a), -1.82 + 0.12 * math.sin(a) * -0.9), (90, 0, math.degrees(a) + 90), bev=0.01)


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
    for i, z in enumerate((-0.92, -1.14)):
        torus(0.74 + 0.13 * i, 0.2, yarnm('#d6402f' if i == 0 else '#e2513f'), (0, -0.05, z), (9, 0, 0))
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
    for name in sys.argv[4:] or ('juna', 'korbi-r', 'edda-r', 'fips', 'fips-r'):  # -r stands right, looks left
        reset(3)
        who, right = name.removesuffix('-r'), name.endswith('-r')
        CAST[who]()
        world('#e6efff', '#c9b0a0', 0.7)
        setup(size, size, spp)
        light('AREA', (-4, -6, 5), 520, '#fff0dc', 3, (0, 0, -0.3))
        light('AREA', (6, -4, 1), 130, '#cfe0ff', 4, (0, 0, -0.3))
        light('AREA', (3, 5, 4), 650, '#ffd9a8', 3, (0, 0, 0))
        camera((6.5 if right else -3.2, -20, 1.6), (0, 0, -0.12 if who == 'edda' else -0.32), ortho=4.5 if who == 'edda' else 4.1)
        render(f'{out}/{name}.png')
