# camera set-ups, shared by build_m4a1.py (draft) and render.py (final)
DC_OPEN = 165
ONLY = []        # shot numbers to render; empty = all
def shot(name, tgt, direction, dist, lens=85, res=(1920, 1080), spp=128, ortho=None):
    if ONLY and name[:2] not in ONLY: return
    tgt = W(tgt); d = Vector(direction).normalized()
    cam.location = tgt + d * dist; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale = ortho
    cam.data.lens = lens
    SC.render.resolution_x, SC.render.resolution_y = res
    SC.cycles.samples = spp; SC.cycles.use_denoising = True
    SC.render.image_settings.file_format = 'PNG'
    SC.render.filepath = os.path.join(OUT, "renders" if MODE == "final" else "draft", name + ".png")
    bpy.ops.render.render(write_still=True)

EXPO = 1.0
SC.view_settings.exposure = .35
SWAPPED = ["Handguard_RIS", "Rail_Cover_L", "Rail_Cover_R", "Rail_Cover_Bottom", "Muzzle_Flash_Hider", "Front_Sight_Gas_Block", "Magazine_30rd"]
def build(k):
    for o in KIT2: o.hide_render = k != 2; o.hide_set(k != 2)
    for n in SWAPPED: PARTS[n].hide_render = k == 2; PARTS[n].hide_set(k == 2)
def kit_shots(spp, k=1.0):
    build(2)
    r = (int(2560 * k), int(1100 * k)); q = (int(1920 * k), int(1200 * k)); m = (38, 0, -45)
    shot("11_kit2_seite_rechts", m, (-1, 0, 0), 3, res=r, spp=spp, ortho=1.08)
    shot("12_kit2_schraeg_links", (30, 0, -35), (1, -.85, .42), 2.35, res=q, spp=spp)
    shot("13_kit2_nah_links", (-85, 0, -15), (1, -.2, .25), .75, res=q, spp=spp)
    shot("14_kit2_nah_front", (190, 0, 0), (1, -.75, .3), .95, res=q, spp=spp)
    build(1)
build(1)
MID = (-37, 0, -45)
def shots(spp, k=1.0):
    r = (int(2560 * k), int(1200 * k)); q = (int(1920 * k), int(1200 * k))
    shot("01_seite_rechts", MID, (-1, 0, 0), 3, res=r, spp=spp, ortho=.92)
    shot("02_seite_links", MID, (1, 0, 0), 3, res=r, spp=spp, ortho=.92)
    shot("03_schraeg_vorne", (-20, 0, -35), (-1, -.85, .42), 2.05, res=q, spp=spp)
    shot("04_schraeg_hinten", (-50, 0, -40), (1, .95, .45), 2.05, res=q, spp=spp)
    shot("05_nah_receiver_rechts", (-95, 0, -15), (-1, .22, .28), .72, res=q, spp=spp)
    shot("06_nah_receiver_links", (-120, 0, -20), (1, .25, .25), .72, res=q, spp=spp)
    shot("07_nah_front", (270, 0, 12), (-1, -.8, .3), .62, res=q, spp=spp)
    shot("08_nah_stock", (-330, 0, -30), (1, .8, .3), .7, res=q, spp=spp)

