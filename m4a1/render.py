"""Final renders from the finished .blend:  blender -b output/M4A1.blend -P render.py -- 01 02 ...   (no numbers = all)"""
import bpy, os, sys, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "output"); MODE = "final"
SC = bpy.context.scene; COL = bpy.data.collections["M4A1"]
TO_BL = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
def W(p): return (TO_BL @ Vector(p)) * .001
PARTS = {o.name: o for c in ("M4A1", "M4A1_Kit2") for o in bpy.data.collections[c].objects if o.type == 'MESH'}
KIT2 = [o for o in bpy.data.collections["M4A1_Kit2"].objects if o.type == 'MESH']
cam = bpy.data.objects["Cam"]
p = bpy.context.preferences.addons['cycles'].preferences
for t in ('HIP', 'OPTIX', 'CUDA', 'ONEAPI'):
    p.compute_device_type = t; p.get_devices()
    if any(d.type == t for d in p.devices):
        for d in p.devices: d.use = d.type == t
        SC.cycles.device = 'GPU'; break
exec(open(os.path.join(HERE, "shots.py"), encoding="utf8").read())
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shots(160); kit_shots(160)
rest = {o: (o.location.copy(), o.rotation_euler.copy()) for o in PARTS.values()}
def mv(n, f=0, l=0, u=0): PARTS[n].location += W((f, l, u))
# moving parts: dust cover open, bolt + charging handle back
PARTS["Dust_Cover"].rotation_euler.y = math.radians(-DC_OPEN); mv("Bolt_Carrier", -52); mv("Charging_Handle", -52)
shot("09_bewegliche_teile", (-95, 0, -5), (-1, .12, .38), .74, res=(1920, 1200), spp=160)
for o, (a, b) in rest.items(): o.location, o.rotation_euler = a, b
mv("Muzzle_Flash_Hider", 70); mv("Barrel", 90); mv("Handguard_RIS", 45, 0, 0); mv("Front_Sight_Gas_Block", 0, 0, 60)
mv("Rail_Cover_L", 0, 55); mv("Rail_Cover_R", 0, -55); mv("Rail_Cover_Bottom", 0, 0, -45)
mv("Upper_Receiver", 0, 0, 55); mv("Charging_Handle", -90, 0, 12); mv("Bolt_Carrier", -230, 0, 0); mv("Rear_Sight_Base", 0, 0, 40); mv("Rear_Sight_Leaf", 0, 0, 25)
mv("Dust_Cover", 0, -45, 0); mv("Magazine_30rd", 0, 0, -75); mv("Pistol_Grip", -15, 0, -45); mv("Trigger", 0, 0, -45); mv("Fire_Selector", 0, 35); mv("Bolt_Catch", 0, 30); mv("Magazine_Release", 0, -35)
mv("Buffer_Tube", -45); mv("Stock_Collapsible", -120)
shot("10_einzelteile", (-55, 0, -10), (-1, -.35, .22), 3.4, res=(2560, 1300), spp=160)
