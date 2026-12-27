print("== parts")
tot = 0
for n, o in PARTS.items():
    t = len(o.data.polygons); tot += t; print(f"{n:26s} {t:6d}")
print("TOTAL TRIS", tot)

def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('HIP', 'OPTIX', 'CUDA', 'ONEAPI'):
        try:
            p.compute_device_type = t; p.get_devices()
            hit = [d for d in p.devices if d.type == t]
            if hit:
                for d in p.devices: d.use = d.type == t
                SC.cycles.device = 'GPU'; print("GPU:", hit[0].name); return
        except Exception: pass
SC.render.engine = 'CYCLES'; gpu()

# ---------------------------------------------------------------- studio
STU = bpy.data.collections.new("Studio"); SC.collection.children.link(STU)
def area(loc, tgt, size, power, col=(1, 1, 1), sy=None):
    l = bpy.data.lights.new("Key", 'AREA'); l.energy = power; l.size = size; l.color = col
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new("Light", l); STU.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
C = Vector((0, .037, -.02))
for sx in (1, -1):
    area((sx * .9, -.5, .9), C, .7, 16, (1, .97, .93))
    area((sx * 1.1, .7, .15), C, .5, 6, (.85, .92, 1))
    area((sx * .5, 0, -1.0), C, 1.2, 4)
area((0, 0, 1.2), C, .25, 12, sy=1.6)
area((0, -1.3, .3), C, .6, 6); area((0, 1.4, .3), C, .6, 6)
w = bpy.data.worlds.new("W"); SC.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
bgc = nt.nodes.new('ShaderNodeBackground'); bgc.inputs[0].default_value = (.075, .08, .088, 1)
bgl = nt.nodes.new('ShaderNodeBackground'); bgl.inputs[0].default_value = (.25, .27, .3, 1); bgl.inputs[1].default_value = .6
lp_ = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader'); wo = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(lp_.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bgl.outputs[0], mx.inputs[1]); nt.links.new(bgc.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], wo.inputs[0])
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print(e)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); STU.objects.link(cam); SC.camera = cam
cam.data.clip_start = .01

exec(open(os.path.join(HERE, "shots.py"), encoding="utf8").read())

if MODE == "draft":
    g = {'alu': (.22, .22, .23), 'steel': (.16, .16, .17), 'poly': (.1, .1, .1), 'grip': (.1, .1, .1), 'mag': (.25, .26, .27), 'bare': (.5, .5, .5), 'brass': (.6, .4, .12), 'copper': (.5, .2, .1), 'rubber': (.05, .05, .05)}
    for n, m in MATS.items():
        m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*g[n], 1); b.inputs['Roughness'].default_value = .45
    shots(24, .6); kit_shots(24, .6)
    raise SystemExit

RES = int(ARGS[1]) if len(ARGS) > 1 else 4096
TEX = os.path.join(OUT, "Textures"); os.makedirs(TEX, exist_ok=True)

# ---------------------------------------------------------------- procedural source materials
# base, metal, rough, wear colour, wear metal, wear rough, wear amount, bump kind
SPEC = {
 'alu':    ((.030, .031, .034), 0, .50, (.42, .42, .43), 1, .34, .55, 'fine'),
 'steel':  ((.020, .021, .023), 0, .43, (.36, .35, .34), 1, .32, .50, 'fine'),
 'mag':    ((.050, .052, .055), 0, .47, (.45, .45, .46), 1, .33, .65, 'fine'),
 'poly':   ((.017, .017, .018), 0, .58, (.055, .055, .056), 0, .42, .5, 'poly'),
 'grip':   ((.016, .016, .017), 0, .64, (.050, .050, .051), 0, .42, .5, 'stipple'),
 'rubber': ((.012, .012, .012), 0, .78, (.04, .04, .04), 0, .65, .4, 'poly'),
 'bare':   ((.38, .37, .36), 1, .34, (.6, .6, .6), 1, .25, .4, 'none'),
 'brass':  ((.72, .48, .20), 1, .28, (.85, .62, .32), 1, .22, .3, 'none'),
 'copper': ((.70, .33, .18), 1, .30, (.85, .45, .28), 1, .24, .3, 'none'),
}
PAINT_NUMBER = "27"      # blue hand-painted number on the left magwell; "" = none
def decal(side):
    """render white lettering (R) and paint (G) to a mask covering f -200..0, u -80..20 (mm)"""
    s = bpy.data.scenes.new("decal"); s.render.engine = 'CYCLES'; s.cycles.samples = 8; s.cycles.use_denoising = False
    s.render.resolution_x, s.render.resolution_y = 4000, 2000; s.view_settings.view_transform = 'Raw'
    c = bpy.data.objects.new("dc", bpy.data.cameras.new("dc")); s.collection.objects.link(c); s.camera = c
    c.data.type = 'ORTHO'; c.data.ortho_scale = 200; c.location = (0, 0, 50)
    W0 = bpy.data.worlds.new("black"); W0.use_nodes = True; W0.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); s.world = W0
    def text(t, f, u, size, col, bold=0, rot_=0):
        cu = bpy.data.curves.new("t", 'FONT'); cu.body = t; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = bold; cu.space_character = 1.1
        m = bpy.data.materials.new("t"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
        cu.materials.append(m); ob = bpy.data.objects.new("t", cu); s.collection.objects.link(ob); ob.rotation_euler.z = math.radians(rot_)
        x = f + 100; ob.location = (-x if side == 'L' else x, u + 30, 0)
    WH, PA = (1, 0, 0, 1), (0, 1, 0, 1)
    if side == 'L':
        text("CARBINE  5.56 MM", -62, .5, 5.2, WH, .04); text("MODULAR RIFLE  /  NO. 000427", -62, -5, 2.6, WH)
        text("SAFE", -127, -16.6, 2.6, WH); text("SEMI", -147, -14.4, 2.6, WH); text("AUTO", -160, -28, 2.6, WH)
        if PAINT_NUMBER: text(PAINT_NUMBER, -48, -42, 30, PA, .5, 7)
    else:
        text("CAL. 5.56 MM", -48, -29, 3.4, WH); text("PROPERTY OF UNIT 27", -48, -34.5, 2.6, WH)
    s.render.image_settings.file_format = 'PNG'; s.render.filepath = os.path.join(bpy.app.tempdir, f"decal_{side}.png")
    bpy.ops.render.render(write_still=True, scene=s.name)
    im = bpy.data.images.load(s.render.filepath); im.colorspace_settings.name = 'Non-Color'; im.pack()
    bpy.data.scenes.remove(s); return im
DECALS = {k: decal(k) for k in 'LR'}
def build_mat(name):
    m = MATS[name]; m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    base, metal, rough, wc, wm, wr, wa, kind = SPEC[name]
    def node(t, **kw):
        n = N.new(t)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def math_(op, a, b=None, clamp=False):
        n = node('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    def ramp(x, lo, hi):
        n = node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); L.new(x, n.inputs[0])
        n.inputs[1].default_value = lo; n.inputs[2].default_value = hi; return n.outputs[0]
    def mixc(fac, a, b):
        n = node('ShaderNodeMix', data_type='RGBA'); L.new(fac, n.inputs[0])
        for s, x in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(x, tuple): s.default_value = (*x, 1)
            else: L.new(x, s)
        return n.outputs[2]
    def mixf(fac, a, b):
        n = node('ShaderNodeMix', data_type='FLOAT'); L.new(fac, n.inputs[0])
        for s, x in ((n.inputs[2], a), (n.inputs[3], b)):
            if isinstance(x, (int, float)): s.default_value = x
            else: L.new(x, s)
        return n.outputs[0]
    geo = node('ShaderNodeNewGeometry')
    def noise(scale, detail=4, stretch=None):
        n = node('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
        v = geo.outputs['Position']
        if stretch:
            mp = node('ShaderNodeMapping'); L.new(v, mp.inputs[0]); mp.inputs['Scale'].default_value = stretch; v = mp.outputs[0]
        L.new(v, n.inputs['Vector']); return n.outputs[0]
    big, mid, fine = noise(28, 5), noise(170, 6), noise(2600, 2)
    # convex-edge mask: inside AO darkens next to outer edges
    ei = node('ShaderNodeAmbientOcclusion', inside=True, only_local=True, samples=16); ei.inputs['Distance'].default_value = .0006
    edge = math_('SUBTRACT', 1, ei.outputs['AO'])
    thr = math_('ADD', math_('MULTIPLY', big, .55), math_('MULTIPLY', mid, .55))
    wear = math_('MULTIPLY', ramp(math_('ADD', edge, thr), .86, 1.06), wa * 1.1, True)
    wear = math_('MULTIPLY', wear, ramp(edge, .16, .42))
    # rare hairline scratches
    scr = ramp(noise(60, 3, (1, 14, 9)), .725, .76)
    wear = math_('MAXIMUM', wear, math_('MULTIPLY', math_('MULTIPLY', scr, ramp(big, .5, .62)), .30 * wa))
    ao = node('ShaderNodeAmbientOcclusion', only_local=True, samples=16); ao.inputs['Distance'].default_value = .012
    cav = math_('SUBTRACT', 1, ao.outputs['AO'])
    dirt = math_('MULTIPLY', math_('MULTIPLY', cav, ramp(mid, .35, .65)), .55, True)
    # base colour variation, dust in cavities, wear on top
    col = mixc(ramp(big, .3, .7), tuple(c * .82 for c in base), tuple(min(1, c * 1.2) for c in base))
    col = mixc(dirt, col, (.060, .053, .044) if not metal else tuple(c * .25 for c in base))
    col = mixc(wear, col, wc)
    ro = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', big, .5), .28), rough)
    ro = math_('ADD', ro, math_('MULTIPLY', math_('SUBTRACT', mid, .5), .22))
    ro = mixf(dirt, ro, .85); ro = mixf(wear, ro, wr)
    me_ = mixf(wear, metal, wm)
    if name == 'alu':                                      # lettering + paint, chipped by noise and wear
        ps = node('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], ps.inputs[0])
        ns = node('ShaderNodeSeparateXYZ'); L.new(geo.outputs['True Normal'], ns.inputs[0])
        v = math_('MULTIPLY', math_('ADD', ps.outputs[2], .08), 10)
        for sd, sg in (('L', 1), ('R', -1)):
            u_ = math_('MULTIPLY', ps.outputs[1], 5) if sg == 1 else math_('SUBTRACT', 1, math_('MULTIPLY', ps.outputs[1], 5))
            cb = node('ShaderNodeCombineXYZ'); L.new(u_, cb.inputs[0]); L.new(v, cb.inputs[1])
            ti = node('ShaderNodeTexImage', extension='CLIP'); ti.image = DECALS[sd]; L.new(cb.outputs[0], ti.inputs[0])
            sc = node('ShaderNodeSeparateColor'); L.new(ti.outputs[0], sc.inputs[0])
            vis = math_('MULTIPLY', math_('GREATER_THAN', math_('MULTIPLY', ns.outputs[0], sg), .8), math_('GREATER_THAN', math_('MULTIPLY', ps.outputs[0], sg), .0105))
            chip = math_('SUBTRACT', 1, math_('MULTIPLY', ramp(mid, .52, .62), .75))
            keep = math_('MULTIPLY', math_('MULTIPLY', vis, chip), math_('SUBTRACT', 1, wear))
            wh = math_('MULTIPLY', sc.outputs[0], keep); pa = math_('MULTIPLY', sc.outputs[1], keep)
            col = mixc(wh, col, (.55, .55, .53)); col = mixc(pa, col, (.03, .22, .42)); ro = mixf(math_('MAXIMUM', wh, pa), ro, .62)
    ao2 = node('ShaderNodeAmbientOcclusion', only_local=True, samples=16); ao2.inputs['Distance'].default_value = .03
    occ = math_('ADD', math_('MULTIPLY', ao2.outputs['AO'], .85), .15)
    # normal: rounded edges (bevel) + micro surface
    bv = node('ShaderNodeBevel', samples=12); bv.inputs['Radius'].default_value = .00045
    nrm = bv.outputs[0]
    if kind != 'none':
        bp_ = node('ShaderNodeBump'); L.new(nrm, bp_.inputs['Normal'])
        if kind == 'stipple':
            vo = node('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 780; L.new(geo.outputs['Position'], vo.inputs['Vector'])
            h = vo.outputs[0]; bp_.inputs['Strength'].default_value = .45; bp_.inputs['Distance'].default_value = .0005; bp_.invert = True
        else:
            h = fine; bp_.inputs['Strength'].default_value = .16 if kind == 'fine' else .3; bp_.inputs['Distance'].default_value = .00025
        L.new(h, bp_.inputs['Height']); nrm = bp_.outputs[0]
    b = node('ShaderNodeBsdfPrincipled'); L.new(nrm, b.inputs['Normal']); L.new(ro, b.inputs['Roughness']); L.new(me_, b.inputs['Metallic']); L.new(col, b.inputs['Base Color'])
    em = node('ShaderNodeEmission'); out = node('ShaderNodeOutputMaterial'); img = node('ShaderNodeTexImage')
    N.active = img
    m["_"] = 1
    return dict(m=m, out=out, bsdf=b, em=em, img=img, ch=dict(BaseColor=col, Roughness=ro, Metallic=me_, AO=occ))
SRC = {n: build_mat(n) for n in MATS}

for o in KIT2: o.hide_render = False; o.hide_set(False)
# ---------------------------------------------------------------- UVs: one atlas per texture set
SETS = {'A': ("M4A1_Receiver", [o for o in PARTS.values() if o["set"] == 'A']),
        'B': ("M4A1_Attachments", [o for o in PARTS.values() if o["set"] == 'B']),
        'C': ("M4A1_Kit2", KIT2)}
def select(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
for key, (nm, objs) in SETS.items():
    select(objs)
    for o in objs:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=.3, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.0022, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    a = 0
    for o in objs:
        uv = o.data.uv_layers[0].data
        for p in o.data.polygons:
            q = [uv[i].uv for i in p.loop_indices]; a += abs((q[1] - q[0]).cross(q[2] - q[0])) / 2
    area3 = sum(p.area for o in objs for p in o.data.polygons)
    print(f"UV {nm}: fill {a:.0%}, texel density {RES * math.sqrt(a / area3) / 100:.0f} px/cm")

# ---------------------------------------------------------------- bake
SC.cycles.use_denoising = False
SC.render.bake.margin = max(2, RES // 1024); SC.render.bake.margin_type = 'EXTEND'; SC.render.bake.use_clear = True; SC.render.bake.use_selected_to_active = False
import numpy as np
def px(img):
    a = np.empty(RES * RES * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(RES, RES, 4)
def save(name, arr, srgb):
    im = bpy.data.images.new(name, RES, RES, alpha=True, is_data=not srgb)
    im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(arr.astype(np.float32).ravel())
    im.filepath_raw = os.path.join(TEX, name + ".png"); im.file_format = 'PNG'; im.save(); return im
FINAL = {}
for key, (nm, objs) in SETS.items():
    select(objs); R = {}
    for ch in ("BaseColor", "Roughness", "Metallic", "AO", "Normal"):
        im = bpy.data.images.new(f"tmp_{ch}", RES, RES, alpha=False, float_buffer=ch != "BaseColor", is_data=ch != "BaseColor")
        for s in SRC.values():
            L = s['m'].node_tree.links; s['img'].image = im
            if ch == "Normal": L.new(s['bsdf'].outputs[0], s['out'].inputs[0])
            else: L.new(s['ch'][ch], s['em'].inputs[0]); L.new(s['em'].outputs[0], s['out'].inputs[0])
        SC.cycles.samples = 48 if ch == "Normal" else 24
        bpy.ops.object.bake(type='NORMAL' if ch == "Normal" else 'EMIT', **({'normal_space': 'TANGENT'} if ch == "Normal" else {}))
        R[ch] = px(im); bpy.data.images.remove(im); print("baked", nm, ch)
    one = np.ones((RES, RES), np.float32)
    bc = R["BaseColor"].copy(); bc[..., 3] = 1
    no = R["Normal"].copy(); no[..., 3] = 1
    ro, me_, ao = R["Roughness"][..., 0], R["Metallic"][..., 0], R["AO"][..., 0]
    ibc = save(f"T_{nm}_BaseColor", bc, True); ino = save(f"T_{nm}_Normal", no, False)
    ior = save(f"T_{nm}_ORM", np.dstack([ao, ro, me_, one]), False)                  # glTF / Blender packing
    save(f"T_{nm}_MaskMap", np.dstack([me_, ao, one * 0, 1 - ro]).clip(0, 1), False)  # Unity: R metal, G AO, A smoothness
    # final material
    m = bpy.data.materials.new("M_" + nm); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def tex(i, y):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; t.location = (-700, y); return t
    nt.links.new(tex(ibc, 300).outputs[0], b.inputs['Base Color'])
    sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-350, 0); nt.links.new(tex(ior, 0).outputs[0], sp.inputs[0])
    nt.links.new(sp.outputs[1], b.inputs['Roughness']); nt.links.new(sp.outputs[2], b.inputs['Metallic'])
    nmn = nt.nodes.new('ShaderNodeNormalMap'); nmn.location = (-350, -300); nt.links.new(tex(ino, -300).outputs[0], nmn.inputs['Color']); nt.links.new(nmn.outputs[0], b.inputs['Normal'])
    FINAL[key] = m
for key, (nm, objs) in SETS.items():
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(FINAL[key])
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons)); o.data.update()
for m in MATS.values(): bpy.data.materials.remove(m)
bpy.ops.outliner.orphans_purge(do_recursive=True)

# ---------------------------------------------------------------- export
def export(name, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format='GLB', use_selection=True, export_apply=True,
        export_image_format='JPEG', export_image_quality=90, export_tangents=True, export_animations=False)
export("M4A1", list(COL.objects))
# kit 2 is exported as its own file: every part un-parented from the rifle, pivot at the original position
root2 = bpy.data.objects.new("M4A1_Kit2_Root", None); COL2.objects.link(root2)
par = {o: (o.parent, o.location.copy()) for o in KIT2}
for o in KIT2:
    if o.parent not in KIT2: o.parent = root2; o.location = Vector(o["wpos"])
export("M4A1_Kit2", [root2] + KIT2)
for o, (p, l) in par.items(): o.parent = p; o.location = l
bpy.data.objects.remove(root2)
for o in KIT2: o.hide_set(False)
sys.path.insert(0, HERE); import export_unity; export_unity.export_all()      # .fbx for Unity
build(1)
for o in COL.objects: o.select_set(False)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "M4A1.blend"), compress=True)
bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)

