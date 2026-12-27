# ==================================================================== UPPER RECEIVER
half = [(12.6, -12.7), (14.6, -7, 3), (14.6, 7, 7), (9.6, 18.5, 3), (7.8, 21)] + RAIL[::-1]
sec = half + [(-p[0],) + tuple(p[1:]) for p in half[::-1]]
up = prism(sec, -188, 0, 'f', 'alu', seg=5)
add(up, lathe([(-9, 15.5), (-7.5, 17.2), (-.8, 17.2), (0, 16.4)], 40, m='alu'))
FA = rot('u', 24, (-150, -14, 2))
add(up, xform(lathe([(-128, 5), (-131, 7.6), (-163, 7.6), (-164, 6.8)], 28, l=-14, u=2, m='alu'), FA))
cut(up, cyl('f', -190, -14, 12.9, seg=36), cyl('f', -20, 2, 9.6, seg=32),
    prism(rrect(-6, 6, 10, 20.6, 0), -190, -40, 'f'))
cut(up, rail_slots(-184, -2))
# ejection port, right side
cut(up, prism(rrect(-94, -30, -8.2, 9.2, 2.5), -22, -6))
bev(up, .35)
port = cut(prism(rrect(-97, -27, -10.4, 11.4, 3.5), -15.7, -13.2), prism(rrect(-94, -30, -8.2, 9.2, 2.5), -20, -5))
bev(port, .3)
# brass deflector
defl = loft([[(-98, -13, -9), (-114, -13, -9), (-114, -13, 11), (-98, -13, 11)],
             [(-99, -18, -8), (-112, -18, -7), (-111, -18, 9), (-99, -18, 9.5)],
             [(-101.5, -24, -5.5), (-106, -24, -5), (-106, -24, 6), (-101.5, -24, 7)]], 'alu')
bev(defl, 1.0, 2, 25)
# forward assist housing (angled) + button
fab = xform(lathe([(-160, 5.2), (-167, 5.2), (-167.3, 6.9), (-168, 7.4), (-171.5, 7.4), (-172.5, 6.6)], 28, l=-14, u=2), FA)
fab2 = xform(box(-142, -139, -23.5, -21, -2, 6, 'steel'), FA)
rod = cyl('f', -99.5, -24.5, 1.3, l=-16.2, u=-10.6, seg=10)
lug1 = bev(box(-28, -24.5, -17.4, -12, -12.4, -8.8), .3)
lug2 = bev(box(-99.5, -96, -17.4, -12, -12.4, -8.8), .3)
part("Upper_Receiver", [up, port, defl, fab, fab2, rod, lug1, lug2], (0, 0, 0), 'A')

# ==================================================================== DUST COVER (hinge = origin)
dc = prism(rrect(-93.2, -30.8, -9.6, 8.6, 2.2), -16.9, -15.4, m='steel')
bev(dc, .3)
rib = [bev(prism(rrect(-88, -36, u, u + 3.2, 1.2), -17.6, -16.6, m='steel'), .3) for u in (-3.5, 2.6)]
latch = bev(box(-66, -58, -17.9, -16.5, -8, -4.8, 'steel'), .3)
hinge = [cyl('f', a, b, 1.9, l=-16.2, u=-10.6, seg=12) for a, b in ((-92, -76), (-70, -54), (-48, -32))]
part("Dust_Cover", [dc, *rib, latch, *hinge], (-62, -16.2, -10.6), 'A', "Upper_Receiver")

# ==================================================================== LOWER RECEIVER
body = prism([(-76, -12.9), (-190, -12.9), (-203, -8), (-204, -17, 5), (-200, -25, 8), (-191, -33, 6), (-189, -46, 2),
              (-150, -47, 3), (-146, -42.5, 2), (-76, -42.5)], -11.8, 11.8, m='alu')
well = prism([(-13.5, -12.9), (-83, -12.9), (-83, -50, 4), (-86, -71.5, 1.5), (-13.5, -69, 1.5)], -14.2, 14.2, m='alu')
cut(well, prism(rrect(-73, -23, -61, -23, 5), 13.5, 20), prism(rrect(-73, -23, -61, -23, 5), -20, -13.5))
low = add(body, well,
          prism([(-12.4, -64.6), (-86.4, -66.6), (-87.2, -71.9), (-12.4, -69.6)], -15.4, 15.4, m='alu'),
          lathe([(-204, 17.6), (-203, 18.6), (-189, 18.6), (-188.2, 17.8)], 48, m='alu'),
          prism([(-9.5, -12.9, 1), (-3.5, -16, 4), (-3.5, -23, 5), (-10, -26.5, 5), (-20, -34, 2), (-20, -12.9)], -12.4, 12.4, m='alu'))
cut(low, prism(rrect(-79.5, -16.8, -11.9, 11.9, 2.5), -80, -10, 'u'))       # magazine well
cut(low, cyl('f', -210, -180, 14.75, seg=40))                              # stock tube bore
cut(low, prism(rrect(-129, -112, -3.8, 3.8, 1.5), -50, -30, 'u'))          # trigger slot
bev(low, .5)
bits = []
# right side: magazine-release fence, bolt-catch boss left
bits.append(bev(cut(prism([(-79, -20, 3), (-97, -20, 4), (-97, -39, 5), (-79, -39, 3)], -15.2, -11, m='alu'),
                    cyl('l', -20, -12.6, 6.2, f=-88, u=-29.5, seg=28)), .5))
bits.append(bev(prism([(-83.6, -15, 1), (-94, -15, 3), (-94, -27, 4), (-83.6, -37, 2)], 11, 15.2, m='alu'), .5))
# trigger guard
bits.append(bev(prism([(-82, -58), (-86, -58), (-91, -64.3, 4), (-138, -64.3, 5), (-146, -54, 5), (-146, -45), (-152, -45),
                       (-152, -57, 4), (-143, -67.6, 6), (-83, -67.6)], -5.6, 5.6, m='alu', seg=5), .7, 2))
bits.append(cyl('l', -7, 7, 1.6, f=-86.5, u=-63.8, seg=12))
# pins
for f, u, r, h in ((-10.5, -19, 3.9, 13.6), (-172, -19.5, 3.9, 13.0), (-100, -21.5, 2, 12.5), (-121, -29.5, 2, 12.5)):
    bits.append(lathe([(-h, r - .8), (-h + .6, r), (h - .6, r), (h, r - .8)], 20, m='steel', axis='l', f=f, u=u))
bits.append(lathe([(-13.2, 4.6), (-12.6, 5.4), (-11, 5.4)], 24, m='steel', axis='l', f=-147, u=-22.5))
# recessed ring around pins
for f, u in ((-10.5, -19), (-172, -19.5)):
    for s in (1, -1):
        q = lathe([(11.5, 4.1), (11.5, 6.2), (12.9, 5.8), (12.9, 4.1), (11.5, 4.1)], 24, m='alu', axis='l', f=f, u=u)
        bits.append(q if s == 1 else xform(q, Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Translation((0, 0, -2 * u))))
part("Lower_Receiver", [low, *bits], (-172, 0, -19.5), 'A')

# ==================================================================== BOLT CARRIER
bc = lathe([(-34, 11.2), (-35, 12.3), (-172, 12.3), (-173.5, 11)], 32, m='bare')
cut(bc, prism(rrect(-90, -46, -4.2, 3.2, 3.5), -14, -10.6))
cut(bc, merge([box(f, f + 2.2, -14, -10.8, -4, 6) for f in range(-140, -110, 4)]))
bev(bc, .3)
bh = [lathe([(-24, 7.6), (-24.6, 8.3), (-30, 8.3), (-30, 6.4), (-34.5, 6.4)], 24, m='bare')]
part("Bolt_Carrier", [bc, *bh], (-34, 0, 0), 'A', "Upper_Receiver")

# ==================================================================== CHARGING HANDLE
ch = prism([(-189, -5, 1), (-189, -21, 2), (-195, -22.5, 2), (-203, -20, 3), (-206, -9, 5), (-206, 9, 5), (-203, 20, 3),
            (-195, 22.5, 2), (-189, 21, 2), (-189, 5, 1)], 19.2, 26.2, 'u', 'alu')
bev(ch, .9, 2)
shaft = bev(box(-190, -62, -5.4, 5.4, 14.5, 20.2), .4)
cl = prism([(-187, 12, 1), (-187, 23, 2), (-196, 25.6, 2.5), (-203, 22.5, 2), (-199, 13, 1)], 20.6, 25, 'u', 'steel')
cut(cl, merge([box(-195 + i * 2.2, -194 + i * 2.2, 24.2 - .15 * i, 28, 19, 27) for i in range(-2, 3)]))
bev(cl, .3)
part("Charging_Handle", [ch, shaft, cl, cyl('u', 20, 26.6, 1.5, f=-192, l=15, seg=12)], (-189, 0, 20), 'A', "Upper_Receiver")

# ==================================================================== CONTROLS
tr = prism([(-113.5, -36, 1), (-116.5, -44, 8), (-118.5, -52, 8), (-115, -61.2, 1.2), (-117.6, -62.6, 1.2), (-122.5, -56, 8),
            (-124.5, -47, 8), (-126.5, -36, 1)], -3.1, 3.1, m='steel', seg=8)
part("Trigger", [bev(tr, .9, 2, 40)], (-121, 0, -29.5), 'A', "Lower_Receiver")

sl = [lathe([(11.6, 6.6), (13.4, 6.6), (14.2, 5.8)], 28, m='steel', axis='l', f=-147, u=-22.5),
      bev(prism([(-151, -25.8, 2), (-151, -19.2, 2), (-140, -19.4, 3), (-129.5, -20.4, 2.5), (-129.5, -25.4, 2.5), (-140, -25.6, 3)], 12.6, 15.8, m='steel'), .7, 2)]
sl.append(bev(merge([box(-137.6 + i * 2.2, -136.4 + i * 2.2, 15.6, 16.5, -25, -20.6, 'steel') for i in range(4)]), .2))
part("Fire_Selector", sl, (-147, 0, -22.5), 'A', "Lower_Receiver")

mr = [lathe([(-12.8, 5.5), (-15.4, 5.5), (-16, 4.9)], 28, m='steel', axis='l', f=-88, u=-29.5)]
mr.append(merge([box(-91.8 + i * 1.9, -90.9 + i * 1.9, -16.4, -15.8, -29.5 - h, -29.5 + h, 'steel') for i, h in enumerate((2.6, 3.8, 4, 3.6, 1.8))]))
part("Magazine_Release", mr, (-88, -12, -29.5), 'A', "Lower_Receiver")

bcch = [bev(prism([(-82, -15.5, 1), (-91, -15.5, 1), (-91.5, -23, 2), (-90, -36, 2), (-83.5, -36, 2), (-82.5, -23, 2)], 14, 16.4, m='steel'), .5),
        bev(prism([(-80.5, -13.4, 2), (-93.5, -13.4, 2), (-93.5, -21.5, 3), (-80.5, -21.5, 3)], 15.2, 18.4, m='steel'), .7, 2)]
bcch.append(merge([box(-91.5, -82.5, 18.2, 18.9, -20 + i * 1.7, -19.2 + i * 1.7, 'steel') for i in range(4)]))
part("Bolt_Catch", bcch, (-87, 14, -27), 'A', "Lower_Receiver")

# ==================================================================== BARREL + GAS TUBE
br = lathe([(-10, 9.5), (0, 9.5), (0, 15.5), (11, 15.5), (11, 10.5), (26, 10.5), (30, 8.6), (182, 8.6), (182, 9.5), (244, 9.5), (246, 7.9),
            (290, 7.9), (292, 9.4), (337, 9.4), (337.8, 8.6), (337.8, 6.2), (353, 6.2)], 40, m='steel')
gt = tube([(-4, 0, 14.6), (20, 0, 14.6), (40, 0, 15.2), (190, 0, 15.2)], 2.3, 12, 'bare')
part("Barrel", [br, gt], (0, 0, 0), 'A', "Upper_Receiver")

# ==================================================================== FLASH HIDER
fh = lathe([(338, 9.9), (338.8, 10.7), (346, 10.7), (347.5, 11.1), (381, 11.1), (382, 10.3)], 48, m='steel')
cut(fh, cyl('f', 353, 390, 7.4, seg=32), cyl('f', 330, 360, 6.0, seg=24))
sl = []
for a in (-72, -36, 0, 36, 72):
    s = prism(rrect(354, 375, -1.35, 1.35, 1.3), 5, 14, 'u')
    sl.append(xform(s, Matrix.Rotation(math.radians(a), 4, 'X')))
cut(fh, merge(sl))
cut(fh, box(339.5, 346.5, 9.6, 14, -14, 14), box(339.5, 346.5, -14, -9.6, -14, 14))
bev(fh, .3)
wash = lathe([(334.6, 6.3), (334.6, 9.2), (335.2, 9.9), (337.4, 9.9), (338, 9.2), (338, 6.3), (334.6, 6.3)], 36, m='steel')
part("Muzzle_Flash_Hider", [fh, wash], (338, 0, 0), 'B', "Barrel")

# ==================================================================== HANDGUARD (quad rail)
q = [(7.8, 22.6), (15.8, 22.6, 1.5), (22.6, 15.8, 1.5), (22.6, 7.8)]
sec = []
for k in range(4):
    a = -math.pi / 2 * k; c, s = round(math.cos(a)), round(math.sin(a))
    for p in RAIL + q[:3]:
        sec.append((p[0] * c - p[1] * s, p[0] * s + p[1] * c) + tuple(p[2:]))
    # mirrored lead-in for the next rail
    for p in [(7.8, 22.6)] + RAIL[::-1]:
        x, y = -p[0], p[1]; a2 = a - math.pi / 2; c2, s2 = round(math.cos(a2)), round(math.sin(a2))
        sec.append((x * c2 - y * s2, x * s2 + y * c2))
hg = prism(sec, 13, 178, 'f', 'alu')
bridge = prism([(-7.8, 19.5), (7.8, 19.5)] + RAIL[::-1] + [(-a, b) for a, b in RAIL], 1.2, 13.2, 'f', 'alu')
cut(bridge, box(6, 11.2, -12, 12, 27, 32)); bev(bridge, .35)
cut(hg, cyl('f', 10, 185, 19.6, seg=40))
for a in (0, 90, 180, 270):
    cut(hg, xform(rail_slots(16, 175), Matrix.Rotation(math.radians(a), 4, 'X')))
for a in (45, 135, 225, 315):
    v = merge([prism(rrect(f, f + 13, -2.9, 2.9, 2.85), 15, 40, 'u') for f in range(24, 165, 20)])
    cut(hg, xform(v, Matrix.Rotation(math.radians(a), 4, 'X')))
bev(hg, .35)
delta = lathe([(1, 15.8), (1, 19), (2, 20.5), (6.5, 22.4), (12, 23.6), (13.4, 23.6), (13.4, 15.8), (1, 15.8)], 48, m='steel')
cap = lathe([(177.5, 9.6), (177.5, 21.6), (178.2, 22.4), (180.6, 22.4), (181.4, 21.6), (181.4, 9.6), (177.5, 9.6)], 40, m='steel')
part("Handguard_RIS", [hg, bridge, delta, cap], (13, 0, 0), 'B', "Upper_Receiver")

def cover(f0, f1):
    s = [(-13.6, 23.6, .8), (-13.6, 31, 3.5), (-8.5, 34, 4), (8.5, 34, 4), (13.6, 31, 3.5), (13.6, 23.6, .8), (10.9, 23.6), (10.9, 28), (8, 30.3), (-8, 30.3), (-10.9, 28), (-10.9, 23.6)]
    c = prism(s, f0, f1, 'f', 'poly')
    n = int((f1 - f0 - 14) // 7)
    cut(c, merge([box(f0 + 9 + i * 7, f0 + 12 + i * 7, -20, 20, 32.6, 36) for i in range(n)]))
    return bev(c, .6, 2, 40)
for nm, a in (("L", -90), ("R", 90), ("Bottom", 180)):
    o = xform(cover(28, 168), Matrix.Rotation(math.radians(a), 4, 'X'))
    part("Rail_Cover_" + nm, [o], tuple(Matrix.Rotation(math.radians(a), 3, 'X') @ Vector((28, 0, 30))), 'B', "Handguard_RIS")

# ==================================================================== FRONT SIGHT / GAS BLOCK
fr = prism([(184, 8), (185, 18, 4), (202, 49), (220, 49), (223, 18, 4), (224, 8)], -4.6, 4.6, m='steel')
cut(fr, prism([(194.5, 18.5, 2.5), (207.6, 42.5, 2), (214.2, 42.5, 2), (216, 18.5, 2.5)], -9, 9))
bands = [lathe([(a, 12), (a + .8, 12.9), (b - .8, 12.9), (b, 12)], 36, m='steel') for a, b in ((184, 196.5), (211, 224))]
shelf = prism([(200.5, 46.5, 1), (199.5, 51.5, 1), (221.5, 51.5, 1), (220.6, 46.5, 1)], -8.6, 8.6, m='steel')
bev(fr, .9, 2); bev(shelf, .5)
def ear():
    e = prism([(200.5, 49), (202.5, 58, 6), (205.5, 67.5, 2.5), (215.5, 67.5, 2.5), (218.5, 58, 6), (220.5, 49)], 5.9, 8.6, m='steel', seg=5)
    e = bev(e, .5)
    for v in e.data.vertices:            # flare outward like the real ears
        if v.co.z > 55: v.co.y += (v.co.z - 55) * .16
    return e
e1 = ear(); e2 = mirror_l(e1)
post = lathe([(50, 2.6), (52.5, 2.6), (52.6, 1.1), (62, 1.1)], 14, m='steel', axis='u', f=210.5)
gtb = lathe([(182.5, 3.4), (183.2, 4), (190, 4)], 18, u=15.2)
web = bev(prism([(186, -9), (194.5, -9), (194.5, -17, 3), (186, -17, 3)], -4, 4, m='steel'), .5)
loop = tube([(190.2 + 0 * math.cos(t), 15.5 * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), -20.5 + 6.5 * math.copysign(abs(math.sin(t)) ** .7, math.sin(t)))
             for t in (2 * math.pi * i / 28 for i in range(28))], 1.7, 8, 'steel', True)
bay = bev(prism([(212, -9), (212, -18.5, 1.5), (229, -18.5, 1.5), (229, -14.5), (225.6, -14.5), (225.6, -12), (224, -9)], -5, 5, m='steel'), .5)
pins = [cyl('l', -7, 7, 1.7, f=f, u=-10.6, seg=12, m='bare') for f in (190.2, 217.5)]
part("Front_Sight_Gas_Block", [fr, *bands, shelf, e1, e2, post, gtb, web, loop, bay, *pins], (184, 0, 0), 'B', "Barrel")

# ==================================================================== REAR SIGHT (flip-up, hinge = origin)
base = [(-13, 21.8, 1), (-13, 32, 1.5), (-9.5, 35.6, 1.5), (9.5, 35.6, 1.5), (13, 32, 1.5), (13, 21.8, 1), (9.2, 21.8), (11.2, 25.4), (11.2, 27.5), (8.2, 30.4), (-8.2, 30.4), (-11.2, 27.5), (-11.2, 25.4), (-9.2, 21.8)]
rb = prism(base, -183, -153, 'f', 'alu')
cut(rb, box(-178, -165, -5.6, 5.6, 32.4, 40))
bev(rb, .5)
bolt = [cyl('l', -17.4, -12, 3.6, f=-160, u=26, seg=18, ch=.6), cyl('l', 12, 14.8, 3.2, f=-160, u=26, seg=6, ch=.4)]
part("Rear_Sight_Base", [rb, *bolt], (-168, 0, 30), 'B', "Upper_Receiver")
leaf = prism([(-5.3, 32.8), (-5.3, 39, 2), (-9.6, 44, 3), (-9.6, 66, 2), (-6.6, 69, 2), (-5.6, 60, 2), (-4.6, 55.4, 3),
              (4.6, 55.4, 3), (5.6, 60, 2), (6.6, 69, 2), (9.6, 66, 2), (9.6, 44, 3), (5.3, 39, 2), (5.3, 32.8)], -174, -168.2, 'f', 'steel')
bev(leaf, .5)
apt = lathe([(-172.6, 2.1), (-172.6, 4.6), (-172, 5.2), (-170, 5.2), (-169.4, 4.6), (-169.4, 1.3), (-171, 1.3), (-172.6, 2.1)], 28, u=62)
stem = box(-172, -170, -1.8, 1.8, 54, 58.2, 'steel')
kn = [cyl('l', -13.6, -9, 4.4, f=-171.2, u=49.5, seg=16, ch=.6), cyl('l', 9, 10.8, 2.4, f=-171.2, u=49.5, seg=14, ch=.4),
      cyl('l', -10.5, 10.5, 1.8, f=-171.2, u=35.2, seg=12)]
part("Rear_Sight_Leaf", [leaf, apt, stem, *kn], (-171.2, 0, 35.2), 'B', "Rear_Sight_Base")

# ==================================================================== PISTOL GRIP
def cr(tab, t):
    """Catmull-Rom through table rows, t in 0..1"""
    n = len(tab) - 1; x = min(t * n, n - 1e-6); i = int(x); x -= i
    g = lambda k: tab[max(0, min(n, k))]
    return [.5 * ((2 * b) + (-a + c) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (-a + 3 * b - 3 * c + d) * x ** 3)
            for a, b, c, d in zip(g(i - 1), g(i), g(i + 1), g(i + 2))]
tab = [  # u, front f, back f, half width
    (-42, -150.5, -188.5, 10.6), (-50, -151, -190.5, 11.8), (-59, -153.5, -193, 13.4), (-68, -157.5, -196.5, 14.4), (-74.5, -157, -200, 14.8),
    (-81, -163, -203.5, 14.6), (-94, -169, -209.5, 14.2), (-108, -175, -216, 14.2), (-121, -180.5, -222.5, 14.6), (-133, -185, -229, 15.0), (-140, -188, -232.5, 14.6)]
rings = []; N = 28; RS = 34
for k in range(RS + 1):
    t = k / RS; u, a, b, w = cr(tab, t); fc = (a + b) / 2; hd = (a - b) / 2; r = []
    for i in range(N):
        th = 2 * math.pi * i / N; e = .78
        c = math.copysign(abs(math.cos(th)) ** e, math.cos(th)); s = math.copysign(abs(math.sin(th)) ** e, math.sin(th))
        f = fc + c * hd
        r.append((f, s * w * (1 - .10 * max(0, c)), u - (f - fc) * .42 * min(1, t * 1.6)))
    rings.append(r)
grip = loft(rings, 'grip')
bev(grip, 1.6, 2, 50)
part("Pistol_Grip", [grip], (-168, 0, -46), 'B', "Lower_Receiver")

# ==================================================================== MAGAZINE (30 rd, curved)
def magpath(s):   # s = distance along the spine from the top
    f, u, a, d = -48.2, -16.0, 0.0, 0.0; ds = 1.0
    while d < s:
        st = min(ds, s - d); k = 0 if d < 62 else math.radians(17.5) / 105
        a += k * st; f += math.sin(a) * st; u -= math.cos(a) * st; d += st
    return f, u, a
def magloft(prof, s0, s1, n, m='steel'):
    rs = []
    for k in range(n + 1):
        f, u, a = magpath(s0 + (s1 - s0) * k / n)
        rs.append([(f + p.x * math.cos(a), p.y, u + p.x * math.sin(a)) for p in fillet(prof, 3)])
    return loft(rs, m)
LEN = 166
bd = magloft(rrect(-30.5, 30.5, -11.1, 11.1, 2.6), 0, LEN, 18, 'mag')
cut(bd, prism(rrect(-77.6, -22, -8.6, 8.6, 1.5), -24, -10, 'u'))
bev(bd, .5, 1, 50)
ribs = []
for x0, x1 in ((-23, -18.5), (-3, 1.5), (15.5, 20)):
    for s in (1, -1):
        ribs.append(bev(magloft(rrect(x0, x1, min(s * 10, s * 11.95), max(s * 10, s * 11.95), .5), 60, LEN - 6, 12, 'mag'), .3, 1, 50))
fp = bev(magloft(rrect(-32.4, 32.6, -12.6, 12.6, 3), LEN - 2.5, LEN + 3.5, 1, 'mag'), .8, 2, 45)
fr = [magloft(rrect(-32, 32, -12, 12, 3), LEN - 6, LEN - 2.4, 1, 'mag')]
lips = [bev(prism([(-76, -18), (-76, -13.6, 1.5), (-42, -13.6, 3), (-37, -18)], *sorted((s * 11, s * 6.6)), m='mag'), .5) for s in (1, -1)]
rd = lathe([(-74.8, 4), (-74.3, 4.8), (-73.2, 4.8), (-72.8, 4.1), (-72, 4.1), (-71.4, 4.75), (-38.6, 4.5), (-35, 3.2), (-30.4, 3.2)], 20, l=1.6, u=-15.6, m='brass')
bl = lathe([(-31, 2.85), (-27, 2.75), (-22, 1.7), (-19, .5)], 20, l=1.6, u=-15.6, m='copper')
rd2 = lathe([(-74.8, 4), (-73.2, 4.8), (-38.6, 4.5), (-35, 3.2), (-30.4, 3.2), (-22, 1.7)], 14, l=-3.2, u=-21.5, m='brass')
fol = box(-76, -24, -8, 8, -24.2, -23.2, 'poly')
part("Magazine_30rd", [bd, *ribs, fp, *fr, *lips, rd, bl, rd2, fol], (-48.2, 0, -16), 'B', "Lower_Receiver")

# ==================================================================== BUFFER TUBE
bt = lathe([(-196, 14.5), (-372, 14.5), (-374, 12.5)], 40, m='alu')
keel = prism([(-216, -10), (-216, -20.5, 1), (-372, -20.5, 2), (-372, -10)], -4.6, 4.6, m='alu')
cut(keel, merge([cyl('u', -24, -17, 2.8, f=-232 - i * 24, seg=16) for i in range(6)]))
bev(keel, .5)
ep = prism([(-15.5, -8, 6), (-11, -22, 5), (11, -22, 5), (15.5, -8, 6), (18.4, 4, 9), (12, 18.4, 9), (-12, 18.4, 9), (-18.4, 4, 9)], -207.6, -204.1, 'f', 'steel')
bev(ep, .5)
cn = lathe([(-207.6, 14), (-207.6, 17.4), (-208.4, 18.2), (-216.4, 18.2), (-217.2, 17.4), (-217.2, 14), (-207.6, 14)], 48, m='steel')
cut(cn, merge([xform(box(-219, -213.6, -2.2, 2.2, 16.4, 22), Matrix.Rotation(math.radians(a), 4, 'X')) for a in range(0, 360, 45)]))
bev(cn, .3)
part("Buffer_Tube", [bt, keel, ep, cn], (-204, 0, 0), 'A', "Lower_Receiver")

# ==================================================================== COLLAPSIBLE STOCK (slides along f)
hs = prism([(-9.6, -23, 2), (9.6, -23, 2), (11.5, -14, 3), (18.6, -6, 6), (18.6, 9, 8), (9, 18.8, 8), (-9, 18.8, 8), (-18.6, 9, 8), (-18.6, -6, 6), (-11.5, -14, 3)], -448, -290, 'f', 'poly', seg=6)
webp = prism([(-296, -16), (-300, -25, 5), (-332, -33, 12), (-425, -92, 14), (-438, -104, 5), (-450, -106, 2), (-450, -5), (-296, -5)], -10.5, 10.5, m='poly', seg=6)
add(hs, webp)
cut(hs, cyl('f', -384, -280, 14.9, seg=40), box(-384, -280, -5.1, 5.1, -21, -8))
# recessed panels + ribs in the web
for s in (1, -1):
    a, b = sorted((s * 8.6, s * 24))
    slope = lambda f: -33 - (-332 - f) * .634 + 10
    cells = []
    for i in range(6):
        f1 = -347 - i * 12.6; f0 = f1 - 9.6
        cells.append(prism([(f0, -27, 1.5), (f1, -27, 1.5), (f1, slope(f1), 1.5), (f0, slope(f0), 1.5)], a, b))
    cut(hs, merge(cells))
cut(hs, prism(rrect(-441, -426, -76, -34, 3), -30, 30))                      # sling slot
for s in (1, -1):
    a, b = sorted((s * 17.4, s * 24))
    cut(hs, merge([prism(rrect(-436 + i * 18, -424 + i * 18, -4.5, 7.5, 1.5), a, b) for i in range(8)]))
bev(hs, .8, 2, 40)
def bp(h, w):   # butt-plate outline (l,u)
    return [(-w, 14, w * .8), (-w, -100, 6), (-w * .8, -110 + h, 6), (w * .8, -110 + h, 6), (w, -100, 6), (w, 14, w * .8), (w * .5, 20 - h, 8), (-w * .5, 20 - h, 8)]
pl = prism(bp(0, 17.5), -453.5, -445, 'f', 'poly', seg=5); bev(pl, 1.4, 2)
pad = prism(bp(1, 16.6), -457, -453, 'f', 'rubber', seg=5)
cut(pad, merge([box(-460, -455.6, -20, 20, -103 + i * 6, -100.4 + i * 6) for i in range(20)]))
bev(pad, .5)
lev = prism([(-293, -21, 1.5), (-294, -30, 3), (-316, -34.5, 6), (-344, -49.5, 2), (-347.5, -45.5, 2), (-330, -30, 3), (-318, -21, 3)], -6.6, 6.6, m='poly'); bev(lev, .9, 2)
lp = cyl('l', -8.4, 8.4, 2, f=-304, u=-26.5, seg=14)
part("Stock_Collapsible", [hs, pl, pad, lev, lp], (-290, 0, 0), 'B', "Buffer_Tube")

# ####################################################################################################
# KIT 2 - swappable alternative parts (texture set C). Same origins as the parts they replace.
# ####################################################################################################
KIT2 = []
def kpart(*a, **k):
    o = part(*a, **k); KIT2.append(o); return o

# ---- long slim free-float handguard, round lightening holes
n = 40; R0 = 21.2
ring_ = [(R0 * math.sin(2 * math.pi * (i + .5) / n), R0 * math.cos(2 * math.pi * (i + .5) / n)) for i in range(n)]
hs2 = prism(ring_, 2, 304, 'f', 'alu')
add(hs2, prism([(-7.8, 17), (7.8, 17)] + RAIL[::-1] + [(-a, b) for a, b in RAIL], 2, 304, 'f', 'alu'),
    xform(prism([(-7.8, 17), (7.8, 17)] + RAIL[::-1] + [(-a, b) for a, b in RAIL], 100, 190, 'f', 'alu'), Matrix.Rotation(math.pi, 4, 'X')))
cut(hs2, cyl('f', -2, 310, 18.4, seg=36))
cut(hs2, rail_slots(6, 303))
cut(hs2, xform(rail_slots(106, 189), Matrix.Rotation(math.pi, 4, 'X')))
for a, off in ((48, 0), (90, 10), (132, 0), (-48, 0), (-90, 10), (-132, 0)):
    h = merge([cyl('u', 14, 26, 4.3, f=f, seg=14) for f in [28 + off + 20 * i for i in range(14 if off == 0 else 13)]])
    cut(hs2, xform(h, Matrix.Rotation(math.radians(a), 4, 'X')))
clampn = lathe([(1.5, 15.6), (1.5, 21.2), (2.4, 22.6), (15, 22.6), (16, 21.8), (16, 15.6), (1.5, 15.6)], 48, m='alu')
scr = [xform(cyl('l', -s * 23.2 if s > 0 else 20, -20 if s > 0 else 23.2, 2.6, f=9, u=-9, seg=14, ch=.4), Matrix.Identity(4)) for s in (1, -1)]
kpart("K2_Handguard_Slim", [hs2, clampn, *scr], (13, 0, 0), 'C', "Upper_Receiver")

# ---- low-profile gas block (hidden under the long handguard)
gb = [lathe([(184, 9.6), (184, 12.2), (185, 13), (205, 13), (206, 12.2), (206, 9.6), (184, 9.6)], 32, m='steel'),
      bev(box(184.5, 205.5, -4, 4, 11, 17.6, 'steel'), .8, 2)]
kpart("K2_Gas_Block_Low", gb, (184, 0, 0), 'C', "Barrel")

# ---- suppressor
prof = [(336, 9.6), (336, 13), (337.4, 14.4), (352, 14.4), (354, 17.2), (356, 18.9), (498, 18.9)]
for i in range(5):                                             # cooling grooves near the front
    a = 498 + i * 6; prof += [(a + .6, 18.9), (a + 1.2, 17.6), (a + 3.4, 17.6), (a + 4, 18.9)]
prof += [(532, 18.9), (534, 17), (534, 7), (531, 4.6), (400, 4.6), (400, 6.4), (352, 6.4), (352, 9.6), (336, 9.6)]
su = lathe(prof, 48, m='steel')
kn2 = merge([xform(box(340, 350, -1.1, 1.1, 13.6, 15.2, 'steel'), Matrix.Rotation(math.radians(a), 4, 'X')) for a in range(0, 360, 20)])
bev(kn2, .35)
fcut = merge([xform(box(530, 540, -1.6, 1.6, 9, 24), Matrix.Rotation(math.radians(a), 4, 'X')) for a in range(0, 360, 60)])
cut(su, fcut); bev(su, .3, 1, 50)
kpart("K2_Muzzle_Suppressor", [su, kn2], (338, 0, 0), 'C', "Barrel")

# ---- stubby vertical foregrip, clamps on the bottom rail (origin = SOCKET_Foregrip)
flip = Matrix.Rotation(math.pi, 4, 'X')
cl2 = xform(prism([(-13, 23.2, 1), (-13, 31.5, 2), (-10, 35, 2), (10, 35, 2), (13, 31.5, 2), (13, 23.2, 1), (9.4, 23.2), (11.2, 25.6), (11.2, 27.5), (8.2, 30.4), (-8.2, 30.4), (-11.2, 27.5), (-11.2, 25.6), (-9.4, 23.2)],
                  124, 168, 'f', 'poly'), flip); bev(cl2, .6)
tabg = [(-33, 164, 126, 11.5), (-38, 161, 128, 12.6), (-46, 158, 129, 13.6), (-56, 156, 128, 14), (-68, 154.5, 126.5, 14.2), (-80, 153.5, 125.5, 14), (-90, 153.5, 125, 14.4), (-95, 153, 125.5, 13.8)]
rg = []
for k in range(31):
    t = k / 30; u, a, b, w_ = cr(tabg, t); fc = (a + b) / 2; hd = (a - b) / 2
    g = -.7 if (6 <= k <= 26 and k % 3 == 0) else 0
    rg.append([(fc + (hd + g) * math.copysign(abs(math.cos(q)) ** .8, math.cos(q)), (w_ + g) * math.copysign(abs(math.sin(q)) ** .8, math.sin(q)), u) for q in (2 * math.pi * i / 28 for i in range(28))])
fg = loft(rg, 'poly'); bev(fg, 1.4, 2, 55)
kpart("K2_Foregrip_Vertical", [cl2, fg, cyl('l', -15.5, -12, 3.4, f=146, u=-27, seg=16, ch=.5), cyl('l', 12, 14.6, 3, f=146, u=-27, seg=6, ch=.4)], (146, 0, -30), 'C', "K2_Handguard_Slim")

# ---- folding front sight
fsb = prism(base, 274, 302, 'f', 'alu'); cut(fsb, box(279, 290, -5.6, 5.6, 32.4, 40)); bev(fsb, .5)
kpart("K2_Front_Sight_Base", [fsb, cyl('l', -17.4, -12, 3.6, f=295, u=26, seg=18, ch=.6), cyl('l', 12, 14.8, 3.2, f=295, u=26, seg=6, ch=.4)], (288, 0, 30), 'C', "K2_Handguard_Slim")
fl = prism([(-5.3, 32.8), (-5.3, 40, 2), (-10.4, 46, 3), (-11.2, 60, 5), (-8.6, 69, 1.5), (-6.8, 69, 1.2), (-8, 60, 4), (-7, 51.5, 3), (7, 51.5, 3), (8, 60, 4), (6.8, 69, 1.2), (8.6, 69, 1.5), (11.2, 60, 5), (10.4, 46, 3), (5.3, 40, 2), (5.3, 32.8)], 281.5, 287.5, 'f', 'steel')
bev(fl, .5)
kpart("K2_Front_Sight_Leaf", [fl, lathe([(50, 2.8), (53.5, 2.8), (53.8, 1.1), (62, 1.1)], 14, m='steel', axis='u', f=284.5), cyl('l', -10.5, 10.5, 1.8, f=284.5, u=35.2, seg=12)], (284.5, 0, 35.2), 'C', "K2_Front_Sight_Base")

# ---- extended polymer magazine
L2 = 208
b2 = magloft(rrect(-30.4, 30.4, -11.1, 11.1, 3), 0, L2, 24, 'poly')
cut(b2, prism(rrect(-77.6, -22, -8.6, 8.6, 1.5), -24, -10, 'u')); bev(b2, .5, 1, 50)
rb2 = [bev(magloft(rrect(-31.6, 31.6, -12.3, 12.3, 3.4), 72 + i * 11, 72 + i * 11 + 7, 1, 'poly'), .8, 1, 50) for i in range(11)]
f2 = bev(magloft(rrect(-34.5, 34.5, -14, 14, 4), L2 - 8, L2 + 4, 2, 'poly'), 1.2, 2, 50)
lip2 = [bev(prism([(-76, -18), (-76, -13.6, 1.5), (-42, -13.6, 3), (-37, -18)], *sorted((s * 11, s * 6.6)), m='poly'), .5) for s in (1, -1)]
r1 = lathe([(-74.8, 4), (-74.3, 4.8), (-73.2, 4.8), (-72.8, 4.1), (-72, 4.1), (-71.4, 4.75), (-38.6, 4.5), (-35, 3.2), (-30.4, 3.2)], 20, l=1.6, u=-15.6, m='brass')
r2 = lathe([(-31, 2.85), (-27, 2.75), (-22, 1.7), (-19, .5)], 20, l=1.6, u=-15.6, m='copper')
kpart("K2_Magazine_45rd", [b2, *rb2, f2, *lip2, r1, r2], (-48.2, 0, -16), 'C', "Lower_Receiver")
for o in KIT2: COL.objects.unlink(o)
COL2 = bpy.data.collections.new("M4A1_Kit2"); SC.collection.children.link(COL2)
for o in KIT2: COL2.objects.link(o)

# ==================================================================== hierarchy + sockets
root = bpy.data.objects.new("M4A1_Root", None); root.empty_display_size = .05; COL.objects.link(root)
for n in ("Upper_Receiver", "Lower_Receiver"): PARTS[n].parent = root
SOCK = {"SOCKET_Muzzle": ((382, 0, 0), "Muzzle_Flash_Hider"), "SOCKET_Muzzle_Device": ((338, 0, 0), "Barrel"),
        "SOCKET_Magazine": ((-48.2, 0, -16), "Lower_Receiver"), "SOCKET_Optic": ((-90, 0, 30), "Upper_Receiver"),
        "SOCKET_Foregrip": ((100, 0, -30), "Handguard_RIS"), "SOCKET_Shell_Eject": ((-62, -16, 1), "Upper_Receiver"),
        "SOCKET_Stock": ((-290, 0, 0), "Buffer_Tube"), "SOCKET_Aim": ((-190, 0, 62), "Rear_Sight_Leaf"),
        "SOCKET_Hand_R": ((-172, 0, -75), "Pistol_Grip"), "SOCKET_Hand_L": ((95, 0, -34), "Handguard_RIS"),
        "SOCKET_Handguard": ((13, 0, 0), "Upper_Receiver"), "SOCKET_Gas_Block": ((184, 0, 0), "Barrel")}
for n, (p, par) in SOCK.items():
    e = bpy.data.objects.new(n, None); e.empty_display_type = 'ARROWS'; e.empty_display_size = .02
    COL.objects.link(e); e.parent = PARTS[par]; e.location = W(p) - Vector(PARTS[par]["wpos"])
