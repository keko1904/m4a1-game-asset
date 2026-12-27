"""
M4A1-style game asset (visual exterior only) - built entirely by script.

  blender -b --factory-startup -P build_m4a1.py -- [draft|final]

Authoring space: millimetres, (f, l, u) = forward (muzzle), left, up; bore axis = f axis,
f=0 at the front face of the upper receiver.
Blender space: metres, muzzle -> -Y, left -> +X, up -> +Z   (glTF: muzzle -> +Z)
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = ARGS[0] if ARGS else "draft"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
SC.unit_settings.system = 'METRIC'
COL = bpy.data.collections.new("M4A1")
SC.collection.children.link(COL)

# ------------------------------------------------------------------ helpers
MATS = {}
def mat(name):
    if name not in MATS:
        MATS[name] = bpy.data.materials.new("SRC_" + name)
    return MATS[name]

def newobj(bm, m, name="tmp"):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(mat(m))
    o = bpy.data.objects.new(name, me)
    COL.objects.link(o)
    return o

def fillet(pts, seg=4):
    """pts: (x, y[, radius]) -> rounded polygon"""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        c = Vector(p[:2]); r = p[2] if len(p) > 2 else 0
        if r <= 0:
            out.append(c); continue
        a = Vector(pts[i - 1][:2]) - c; b = Vector(pts[(i + 1) % n][:2]) - c
        la, lb = a.length, b.length
        a.normalize(); b.normalize()
        ang = a.angle(b)
        if ang > math.pi - 0.02:
            out.append(c); continue
        d = min(r / math.tan(ang / 2), la * .49, lb * .49)
        r = d * math.tan(ang / 2)
        ctr = c + (a + b).normalized() * (r / math.sin(ang / 2))
        v0 = c + a * d - ctr; v1 = c + b * d - ctr
        sweep = v0.angle_signed(v1)
        k = max(1, round(seg * abs(sweep) / (math.pi / 2)))
        for j in range(k + 1):
            t = -sweep * j / k
            out.append(ctr + Vector((v0.x * math.cos(t) - v0.y * math.sin(t),
                                     v0.x * math.sin(t) + v0.y * math.cos(t))))
    res = []
    for v in out:
        if not res or (v - res[-1]).length > 1e-3: res.append(v)
    if (res[0] - res[-1]).length < 1e-3: res.pop()
    return res

AX = {'l': lambda a, b, h: (a, h, b),      # profile (f,u) extruded along l
      'f': lambda a, b, h: (h, a, b),      # profile (l,u) extruded along f
      'u': lambda a, b, h: (a, b, h)}      # profile (f,l) extruded along u

def prism(pts, h0, h1, axis='l', m='alu', seg=4):
    p = fillet(pts, seg); fn = AX[axis]
    bm = bmesh.new()
    a = [bm.verts.new(fn(v.x, v.y, h0)) for v in p]
    b = [bm.verts.new(fn(v.x, v.y, h1)) for v in p]
    bm.faces.new(a); bm.faces.new(b)
    for i in range(len(p)):
        j = (i + 1) % len(p)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return newobj(bm, m)

def box(f0, f1, l0, l1, u0, u1, m='alu'):
    return prism([(f0, u0), (f1, u0), (f1, u1), (f0, u1)], l0, l1, 'l', m)

def rrect(x0, x1, y0, y1, r):
    return [(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)]

def lathe(prof, seg=32, l=0, u=0, m='steel', axis='f', f=0):
    """prof (h, r) open chain; radius 0 at the ends closes the shape, otherwise it is capped.
    A closed loop (hollow tube) is made when the first point is repeated at the end."""
    bm = bmesh.new(); loop = prof[0] == prof[-1] and len(prof) > 3
    pr = prof[:-1] if loop else prof
    rings = []
    for h, r in pr:
        ring = []
        for i in range(seg):
            t = 2 * math.pi * (i + .5) / seg
            c, s = r * math.cos(t), r * math.sin(t)
            co = {'f': (h, l + c, u + s), 'l': (f + c, h, u + s), 'u': (f + c, l + s, h)}[axis]
            ring.append(bm.verts.new(co))
        rings.append(ring)
    n = len(rings)
    for k in range(n if loop else n - 1):
        A, B = rings[k], rings[(k + 1) % n]
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((A[i], A[j], B[j], B[i]))
    if not loop:
        bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    return newobj(bm, m)

def cyl(axis, h0, h1, r, f=0, l=0, u=0, seg=24, m='steel', ch=0):
    p = [(h0, r - ch), (h0 + ch, r), (h1 - ch, r), (h1, r - ch)] if ch else [(h0, r), (h1, r)]
    return lathe(p, seg, l, u, m, axis, f)

def loft(rings, m='poly'):
    bm = bmesh.new()
    R = [[bm.verts.new(c) for c in r] for r in rings]
    n = len(R[0])
    for A, B in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1])
    return newobj(bm, m)

def tube(path, r, seg=10, m='steel', closed=False):
    P = [Vector(p) for p in path]; n = len(P); rings = []
    ref = None
    for i, p in enumerate(P):
        if closed: t = P[(i + 1) % n] - P[i - 1]
        else: t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        t.normalize()
        if ref is None:
            ref = t.orthogonal().normalized()
        ref = (ref - t * ref.dot(t)).normalized(); b = t.cross(ref)
        rings.append([p + (ref * math.cos(a) + b * math.sin(a)) * r
                      for a in (2 * math.pi * k / seg for k in range(seg))])
    if not closed: return loft(rings, m)
    bm = bmesh.new(); R = [[bm.verts.new(c) for c in q] for q in rings]
    for k in range(n):
        A, B = R[k], R[(k + 1) % n]
        # planar loops only: frame closes on itself
        for i in range(seg):
            j = (i + 1) % seg; bm.faces.new((A[i], A[j], B[j], B[i]))
    return newobj(bm, m)

def bake_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    old = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old)
    return o

def vol(o):
    bm = bmesh.new(); bm.from_mesh(o.data); v = bm.calc_volume(); bm.free(); return v

def tidy(o, ang=0.6):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.005)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(ang), verts=bm.verts, edges=bm.edges)
    bm.to_mesh(o.data); bm.free()

def boole(o, c, op):
    keep = o.data.copy(); v0 = vol(o); vc = vol(c)
    for solver in ('MANIFOLD', 'EXACT'):
        md = o.modifiers.new("b", 'BOOLEAN'); md.object = c; md.operation = op; md.solver = solver
        bake_mods(o); v = vol(o)
        ok = (0 < v < v0 - 1e-3 and v > v0 - vc - 1) if op == 'DIFFERENCE' else (v >= v0 - 1 and v <= v0 + vc + 1)
        if ok and len(o.data.polygons): break
        print("  boolean retry", op, solver, round(v0), round(vc), round(v))
        o.data = keep.copy()
    else:
        print("  !! boolean had no valid effect", op)
    bpy.data.objects.remove(c)
    return o

def cut(o, *cs):
    m0 = o.data.materials[0]
    for c in cs: boole(o, c, 'DIFFERENCE')
    o.data.materials.clear(); o.data.materials.append(m0)       # cut faces keep the part's own material
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    return o
def add(o, *cs):
    for c in cs: boole(o, c, 'UNION')
    return o

def merge(objs):
    """join meshes without boolean"""
    bm = bmesh.new(); mats = []
    for o in objs:
        base = len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        idx = []
        for mm in o.data.materials:
            if mm not in mats: mats.append(mm)
            idx.append(mats.index(mm))
        for f in bm.faces[base:]: f.material_index = idx[min(f.material_index, len(idx) - 1)]
    me = bpy.data.meshes.new("m"); bm.to_mesh(me); bm.free()
    for mm in mats: me.materials.append(mm)
    for o in objs[1:]: bpy.data.objects.remove(o)
    objs[0].data = me
    return objs[0]

def bev(o, w=.4, seg=1, ang=35):
    tidy(o)
    before = [Vector(c) for c in o.bound_box]; keep = o.data.copy(); v0 = vol(o)
    md = o.modifiers.new("bv", 'BEVEL'); md.width = w; md.segments = seg
    md.limit_method = 'ANGLE'; md.angle_limit = math.radians(ang); md.use_clamp_overlap = True
    md.miter_outer = 'MITER_ARC' if seg > 1 else 'MITER_SHARP'
    bake_mods(o)
    if abs(vol(o) - v0) > .12 * abs(v0): print("  bevel rejected", o.name); o.data = keep
    return o

def xform(o, M):
    o.data.transform(M); return o
def mirror_l(o):
    c = o.copy(); c.data = o.data.copy(); COL.objects.link(c)
    c.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); c.data.flip_normals(); return c
def rot(axis, deg, piv):
    v = {'f': (1, 0, 0), 'l': (0, 1, 0), 'u': (0, 0, 1)}[axis]; p = Vector(piv)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, v) @ Matrix.Translation(-p)
def dup(o):
    c = o.copy(); c.data = o.data.copy(); COL.objects.link(c); return c

PARTS = {}
TO_BL = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))   # (f,l,u)->(x,y,z)
def W(p): return (TO_BL @ Vector(p)) * .001

def part(name, objs, origin, tset, parent=None, sharp=42):
    o = merge(objs); o.name = name; o.data.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.004)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.004)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.004)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.transform(Matrix.Scale(.001, 4) @ TO_BL @ Matrix.Translation(-Vector(origin)))
    for f in bm.faces: f.smooth = True
    lim = math.radians(sharp)
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(4) < lim
    bm.to_mesh(o.data); bm.free()
    o.location = W(origin)
    md = o.modifiers.new("wn", 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.weight = 50
    md.mode = 'FACE_AREA'
    bake_mods(o)
    o["set"] = tset
    PARTS[name] = o
    if parent:
        o.parent = PARTS[parent]; o.location = W(origin) - Vector(PARTS[parent]["wpos"])
    o["wpos"] = W(origin)
    return o

RAIL = [(7.8, 30), (10.6, 27.2), (10.6, 26.2), (7.8, 23.4)]
def rail_slots(f0, f1, u0=27, u1=32, pitch=10.0, hw=12):
    out = []; f = f0
    while f + 5.2 <= f1:
        out.append(box(f, f + 5.2, -hw, hw, u0, u1)); f += pitch
    return merge(out)

exec(open(os.path.join(HERE, "parts.py"), encoding="utf8").read())
exec(open(os.path.join(HERE, "finish.py"), encoding="utf8").read())
