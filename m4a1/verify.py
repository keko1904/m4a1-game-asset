"""Checks .blend and re-imports each export."""
import bpy, os, sys, bmesh
from mathutils import Vector
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
def info():
    r = {}
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        me = o.data; me.calc_loop_triangles(); w = [o.matrix_world @ v.co for v in me.vertices]
        r[o.name.split('.')[0]] = (len(me.loop_triangles), o.matrix_world.translation.copy(), Vector(map(min, zip(*w))), Vector(map(max, zip(*w))), len(me.uv_layers), o)
    return r
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "M4A1.blend")); A = info()
kits = {"M4A1": [n for n in A if not n.startswith("K2_")], "M4A1_Kit2": [n for n in A if n.startswith("K2_")]}
print("| part | tris | open edges | degenerate | uv ok | flipped |")
for n, (t, loc, lo, hi, uvn, o) in A.items():
    bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv[0]
    ok = all(-1e-4 <= c <= 1.0001 for f in bm.faces for l in f.loops for c in l[uv].uv)
    nm = sum(not e.is_manifold for e in bm.edges); dg = sum(f.calc_area() < 1e-13 for f in bm.faces)
    print(f"{n:26s} {t:6d} {nm:4d} {dg:4d} {ok} vol {bm.calc_volume(signed=True)*1e6:8.2f} cm3"); bm.free()
for k, ns in kits.items():
    lo = [min(A[n][2][i] for n in ns) for i in range(3)]; hi = [max(A[n][3][i] for n in ns) for i in range(3)]
    print("SUM", k, "tris", sum(A[n][0] for n in ns), "size m (width,length,height)", [round(h - l, 4) for l, h in zip(lo, hi)])
ref = {n: v[:5] for n, v in A.items()}
for img in bpy.data.images:
    if img.source == 'FILE': print("IMG", img.name, tuple(img.size), img.filepath, "exists", os.path.exists(bpy.path.abspath(img.filepath)))
for k, ns in kits.items():
    for ext in ("fbx", "glb"):
        bpy.ops.wm.read_factory_settings(use_empty=True); p = os.path.join(OUT, k + "." + ext)
        (bpy.ops.import_scene.fbx if ext == "fbx" else bpy.ops.import_scene.gltf)(filepath=p); B = info()
        d = max((max((B[n][j] - ref[n][j]).length for j in (1, 2, 3)) for n in ns if n in B), default=9)
        print("REIMPORT", k, ext, "missing", [n for n in ns if n not in B], "tris", sum(v[0] for v in B.values()), f"max position error {d*1000:.4f} mm", "sockets", sum(o.name.startswith("SOCKET") for o in bpy.data.objects), "mats", [m.name for m in bpy.data.materials])
sys.path.append(os.path.join(bpy.utils.system_resource('SCRIPTS'), "addons_core"))
from io_scene_fbx import parse_fbx
e, _ = parse_fbx.parse(os.path.join(OUT, "M4A1.fbx"))
for s in e.elems:
    if s.id == b'GlobalSettings':
        print("FBX", {q.props[0]: q.props[4] for q in s.elems[1].elems if q.props[0] in (b'UnitScaleFactor', b'UpAxis', b'FrontAxis', b'CoordAxis')})
    if s.id == b'Objects':
        odd = 0
        for m in s.elems:
            if m.id == b'Model':
                for q in m.elems:
                    if q.id == b'Properties70':
                        for x in q.elems:
                            if x.props[0] == b'Lcl Rotation' and any(abs(v) > 1e-3 for v in x.props[4:7]): odd += 1
                            if x.props[0] == b'Lcl Scaling' and any(abs(v - 1) > 1e-4 for v in x.props[4:7]): odd += 1
        print("FBX nodes with non-neutral rotation/scale:", odd)
