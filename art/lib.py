"""Small modelling toolkit on top of Blender's Python module (bpy). Z is up, objects stand on z=0."""
import math
import random
from contextlib import contextmanager

import bpy  # must come first: it provides bmesh and mathutils
import bmesh
from mathutils import Euler, Matrix, Vector

TAU = math.tau
_mats = {}
_parents = []


def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    _parents.clear()
    random.seed(seed)


# ---------------------------------------------------------------- materials
def rgb(hexcode, a=1.0):
    h = hexcode.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, a)


def mat(color, rough=0.45, metal=0.0, coat=0.0, emit=0.0, trans=0.0, sheen=0.0, sss=0.0,
        bump=0.0, bscale=8.0, color2=None, wood=False, stretch=(1, 1, 1), ior=1.45):
    """Principled material; color2 blends in by noise, wood=True uses stretched grain."""
    key = (color, rough, metal, coat, emit, trans, sheen, sss, bump, bscale, color2, wood, stretch, ior)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = rgb(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.12
    b.inputs['Transmission Weight'].default_value = trans
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['IOR'].default_value = ior
    b.inputs['Subsurface Weight'].default_value = sss
    b.inputs['Subsurface Radius'].default_value = (0.25, 0.12, 0.08)
    if emit:
        b.inputs['Emission Color'].default_value = rgb(color)
        b.inputs['Emission Strength'].default_value = emit
    if color2 or bump:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = stretch
        nt.links.new(tc.outputs['Object'], mp.inputs[0])
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = bscale
        nz.inputs['Detail'].default_value = 5
        if wood:
            nz.inputs['Distortion'].default_value = 0.6
        nt.links.new(mp.outputs[0], nz.inputs['Vector'])
        fac = nz.outputs[0]
        if color2:
            r = nt.nodes.new('ShaderNodeValToRGB')
            r.color_ramp.elements[0].position = 0.38
            r.color_ramp.elements[1].position = 0.62
            r.color_ramp.elements[0].color = rgb(color2)
            r.color_ramp.elements[1].color = rgb(color)
            nt.links.new(fac, r.inputs[0])
            nt.links.new(r.outputs[0], b.inputs['Base Color'])
        if bump:
            bp = nt.nodes.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value = bump
            bp.inputs['Distance'].default_value = 0.05
            nt.links.new(fac, bp.inputs['Height'])
            nt.links.new(bp.outputs[0], b.inputs['Normal'])
    _mats[key] = m
    return m


def woodm(c='#b9793f', c2='#8a5226', axis='x', scale=5, rough=0.55):
    st = {'x': (0.25, 3, 3), 'y': (3, 0.25, 3), 'z': (3, 3, 0.25)}[axis]
    return mat(c, rough, color2=c2, wood=True, stretch=st, bscale=scale, bump=0.15)


BRASS = dict(color='#f0b63c', rough=0.24, metal=0.85)
STEEL = dict(color='#c3ccd8', rough=0.25, metal=0.85)
IRON = dict(color='#4b5563', rough=0.4, metal=0.6)
COPPER = dict(color='#e08850', rough=0.25, metal=0.85)
TEAL = dict(color='#138a8c', rough=0.3, coat=0.8)
RED = dict(color='#d6402f', rough=0.3, coat=0.8)
CREAM = dict(color='#fbeed2', rough=0.4, coat=0.3)
SNOW = dict(color='#f6faff', rough=0.7, bump=0.25, bscale=3, sss=0.1)
GLASS = dict(color='#d8f1ff', rough=0.03, trans=0.9)


# ---------------------------------------------------------------- objects
@contextmanager
def group(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    e = bpy.data.objects.new('g', None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    e.rotation_euler = [math.radians(r) for r in rot]
    e.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    if _parents:
        e.parent = _parents[-1]
    _parents.append(e)
    try:
        yield e
    finally:
        _parents.pop()


def _m(m):
    return mat(**m) if isinstance(m, dict) else mat(m) if isinstance(m, str) else m


def add(data, m, loc=(0, 0, 0), rot=(0, 0, 0), bev=0.0, sub=0, seg=3, smooth=True):
    o = bpy.data.objects.new('o', data)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = [math.radians(r) for r in rot]
    if _parents:
        o.parent = _parents[-1]
    if m is not None:
        data.materials.clear()
        data.materials.append(_m(m))
    if smooth and isinstance(data, bpy.types.Mesh):
        data.shade_smooth()
        if not bev and not sub:
            data.set_sharp_from_angle(angle=math.radians(35))
    if bev:
        b = o.modifiers.new('b', 'BEVEL')
        b.width = bev
        b.segments = seg
        b.limit_method = 'ANGLE'
        b.angle_limit = math.radians(35)
        o.modifiers.new('w', 'WEIGHTED_NORMAL')
    if sub:
        s = o.modifiers.new('s', 'SUBSURF')
        s.levels = s.render_levels = sub
    return o


def _bm(fn):
    bm = bmesh.new()
    fn(bm)
    me = bpy.data.meshes.new('m')
    bm.to_mesh(me)
    bm.free()
    return me


def box(size, m, loc=(0, 0, 0), rot=(0, 0, 0), bev=0.04, sub=0, seg=3):
    """Box standing on loc (loc is the centre of its bottom)."""
    def f(bm):
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, size[2] / 2)) @ Matrix.Diagonal((*size, 1)), verts=bm.verts)
    return add(_bm(f), m, loc, rot, bev, sub, seg)


def cyl(r, h, m, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, n=48, bev=0.03, sub=0):
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h,
                              matrix=Matrix.Translation((0, 0, h / 2)))
    return add(_bm(f), m, loc, rot, bev, sub)


def ball(r, m, loc=(0, 0, 0), rot=(0, 0, 0), n=32):
    r = (r,) * 3 if isinstance(r, (int, float)) else r

    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(8, n // 2), radius=1, matrix=Matrix.Diagonal((*r, 1)))
    o = add(_bm(f), m, loc, rot)
    o.data.shade_smooth()
    return o


def lathe(profile, m, loc=(0, 0, 0), rot=(0, 0, 0), n=56, bev=0.0, closed=False):
    """Rotate (radius, z) points around z."""
    k = len(profile)
    verts = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for i in range(n) for r, z in profile]
    rows = k if closed else k - 1
    faces = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k)
             for i in range(n) for j in range(rows)]
    me = bpy.data.meshes.new('l')
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return add(me, m, loc, rot, bev)


def torus(R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), n=56):
    prof = [(R + r * math.cos(TAU * j / 16), r * math.sin(TAU * j / 16)) for j in range(16)]
    o = lathe(prof, m, loc, rot, n, closed=True)
    o.data.shade_smooth()
    return o


def ring(outer, inner, h, m, loc=(0, 0, 0), rot=(0, 0, 0), n=48, bev=0.03):
    """Extruded ring; outer(angle)/inner(angle) or constant radii."""
    fo = outer if callable(outer) else lambda a: outer
    fi = inner if callable(inner) else lambda a: inner
    v = []
    for i in range(n):
        a = TAU * i / n
        c, s = math.cos(a), math.sin(a)
        v += [(fo(a) * c, fo(a) * s, 0), (fi(a) * c, fi(a) * s, 0), (fi(a) * c, fi(a) * s, h), (fo(a) * c, fo(a) * s, h)]
    f = [(i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + j) for i in range(n) for j in range(4)]
    me = bpy.data.meshes.new('r')
    me.from_pydata(v, [], f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return add(me, m, loc, rot, bev, seg=2)


def gear(r, h, teeth, m, loc=(0, 0, 0), rot=(0, 0, 0), hole=0.3, spokes=True):
    depth = r * 0.2
    n = teeth * 8

    def outer(a):
        t = (a * teeth / TAU) % 1
        return r + depth * (1 if t < 0.36 else 0.0 if 0.5 < t < 0.86 else 0.5)
    with group(loc, rot) as g:
        ring(outer, r * (0.72 if spokes else hole), h, m, n=n, bev=min(0.03, r * 0.04))
        if spokes:
            ring(r * (hole + 0.16), r * hole, h * 1.35, m, (0, 0, -h * 0.17), n=32)
            for i in range(5):
                a = 360 / 5 * i
                ra = math.radians(a)
                mid = r * (0.72 + hole + 0.12) / 2
                box((r * (0.66 - hole), r * 0.17, h * 0.7), m, (mid * math.cos(ra), mid * math.sin(ra), h * 0.15), (0, 0, a), bev=0.02)
    return g


def poly(points, h, m, loc=(0, 0, 0), rot=(0, 0, 0), bev=0.04):
    """Extrude a 2D outline by h."""
    def f(bm):
        vs = [bm.verts.new((x, y, 0)) for x, y in points]
        face = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[face])
        bmesh.ops.translate(bm, vec=(0, 0, h), verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return add(_bm(f), m, loc, rot, bev)


def tube(points, r, m, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, closed=False, radii=None):
    c = bpy.data.curves.new('c', 'CURVE')
    c.dimensions = '3D'
    c.bevel_depth = r
    c.bevel_resolution = 5
    c.use_fill_caps = True
    c.resolution_u = 8
    s = c.splines.new('NURBS' if smooth else 'POLY')
    s.points.add(len(points) - 1)
    for i, p in enumerate(points):
        s.points[i].co = (*p, 1)
        if radii:
            s.points[i].radius = radii[i]
    if smooth:
        s.order_u = 3
        s.use_endpoint_u = not closed
    s.use_cyclic_u = closed
    for sp in c.splines:
        sp.use_smooth = True
    return add(c, m, loc, rot)


def heart(s=1.0, n=40):
    return [(s * 0.0624 * 16 * math.sin(t) ** 3, s * 0.0624 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
            for t in (TAU * i / n for i in range(n))]


def star(r, r2, k=5):
    return [((r if i % 2 == 0 else r2) * math.sin(math.pi * i / k), (r if i % 2 == 0 else r2) * math.cos(math.pi * i / k)) for i in range(2 * k)]


def rrect(w, h, r, n=6):
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


# ---------------------------------------------------------------- lights, camera, render
def light(kind, loc, energy, color='#ffffff', size=3.0, target=(0, 0, 0)):
    l = bpy.data.lights.new('l', kind)
    l.energy = energy
    l.color = rgb(color)[:3]
    if kind == 'AREA':
        l.size = size
    elif kind == 'SUN':
        l.angle = math.radians(size)
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if _parents and kind == 'POINT':
        o.parent = _parents[-1]
    return o


def world(top='#dce8ff', bottom='#c9b9a8', strength=0.7, pos=0.6):
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    bg.inputs[1].default_value = strength
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = rgb(bottom)
    r.color_ramp.elements[0].position = 0.0
    r.color_ramp.elements[1].color = rgb(top)
    r.color_ramp.elements[1].position = pos
    nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    nt.links.new(sp.outputs['Z'], r.inputs[0])
    nt.links.new(r.outputs[0], bg.inputs[0])


def setup(w, h, samples, transparent=True, exposure=0.0):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 8
    s.cycles.caustics_refractive = s.cycles.caustics_reflective = False
    s.cycles.film_transparent_glass = True
    s.cycles.sample_clamp_indirect = 4
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.film_transparent = transparent
    s.render.image_settings.file_format = 'PNG'
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    s.view_settings.exposure = exposure


def camera(loc, target, lens=60, ortho=None):
    c = bpy.data.cameras.new('c')
    o = bpy.data.objects.new('c', c)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    c.lens = lens
    c.clip_end = 500
    if ortho:
        c.type = 'ORTHO'
        c.ortho_scale = ortho
    bpy.context.scene.camera = o
    return o


def fit_camera(az=-28, el=32, margin=1.06):
    """Orthographic 3/4 view framing everything in the scene."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    q = (-d).to_track_quat('-Z', 'Y')
    right, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    xs, ys = [], []
    for o in bpy.context.scene.objects:
        if o.type not in ('MESH', 'CURVE'):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        for v in me.vertices:
            p = o.matrix_world @ v.co
            xs.append(p.dot(right))
            ys.append(p.dot(up))
        e.to_mesh_clear()
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    size = max(max(xs) - min(xs), max(ys) - min(ys)) * margin
    centre = right * cx + up * cy
    camera(centre + d * 30, centre, ortho=size)
    return centre, size


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def text(s, size, m, loc=(0, 0, 0), rot=(90, 0, 0), depth=0.03):
    c = bpy.data.curves.new('t', 'FONT')
    c.body = s
    c.size = size
    c.extrude = depth
    c.align_x = c.align_y = 'CENTER'
    c.offset = size * 0.02
    return add(c, m, loc, rot)


def project(p):
    """World point -> (x, y) in 0..1, origin top left."""
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p))
    return round(v.x, 4), round(1 - v.y, 4)
