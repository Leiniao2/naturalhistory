"""
Procedural Vulcanops jennyworthyae (Early Miocene of New Zealand) for map
colonies: a giant burrowing bat (Mystacinidae).

About 40 g, roughly three times a living New Zealand short-tailed bat
(Mystacina tuberculata), which is the model for its look: a stocky, thick-furred
body, a short muzzle with forward-facing nostrils, big separate pointed-oval
ears with a long tragus, small eyes, broad low-aspect wings of thick membrane
(short rounded hand, plagiopatagium reaching the ankle), strong hind legs, and a
short tail poking up through a modest tail membrane. Shown in flight.

Custom geometry (not nh_pal_bat): lofted egg-section body and head, cupped ears,
aerofoil membranes (nh_cre_core.membrane) scalloped between the finger tips.
Faces -Y, span along X, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/vulcanops_jennyworthyae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/VulcanopsJennyworthyae.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "VulcanopsJennyworthyae"
FUR = (0.36, 0.28, 0.21)
BELLY = (0.55, 0.45, 0.35)
SKIN = (0.36, 0.26, 0.21)
EAR_IN = (0.42, 0.29, 0.24)
MEM = (0.19, 0.145, 0.12)
BONE = (0.24, 0.18, 0.15)
NOSE = (0.16, 0.11, 0.10)
NOSE_TUBE = (0.21, 0.15, 0.13)   # low contrast: dark balls read as goggle eyes
EYE = (0.02, 0.02, 0.02)
CLAW = (0.10, 0.08, 0.07)

S = 1.0          # half span (wing tip x); head-body ~0.50, span/HB ~4 (Mystacina 280-300 / 60-75 mm)
WRIST = (0.38, -0.200)
TIP3 = (S, -0.02)
TIP4 = (0.80, 0.24)
TIP5 = (0.54, 0.36)
ANKLE = (0.135, 0.255)
SHOULDER = (0.055, -0.045)


def zf(x):
    """Wing surface height: slight dihedral, tip easing down (gliding stroke)."""
    x = abs(x)
    return 0.11 * x - 0.075 * x * x


def lead_y(x):
    pts = [(SHOULDER[0], SHOULDER[1]), (0.20, -0.150), WRIST, (0.62, -0.175), (0.86, -0.090), TIP3]
    return interp(pts, x)


def interp(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            t = (x - x0) / max(1e-9, x1 - x0)
            # smooth the joints slightly
            return y0 + (y1 - y0) * t
    return pts[-1][1]


def trail_y(x):
    """Trailing edge, concave (scalloped) between hip-ankle-tip5-tip4-tip3."""
    knots = [(SHOULDER[0], 0.16), ANKLE, TIP5, TIP4, TIP3]
    sags = [0.0, 0.07, 0.055, 0.045]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(knots, knots[1:])):
        if x <= x1:
            t = (x - x0) / max(1e-9, x1 - x0)
            return y0 + (y1 - y0) * t - sags[i] * math.sin(math.pi * t)
    return knots[-1][1]


def wing(sx):
    xs = []
    n = 30
    for i in range(n + 1):
        u = i / n
        xs.append(SHOULDER[0] + (S - 0.004 - SHOULDER[0]) * (1 - (1 - u) ** 1.15))
    lead, trail = [], []
    for x in xs:
        ly, ty = lead_y(x), trail_y(x)
        if ty < ly + 0.004:
            ty = ly + 0.004
        lead.append(Vector((sx * x, ly, zf(x))))
        trail.append(Vector((sx * x, ty, zf(x) - 0.004)))
    if sx < 0:
        lead, trail = lead[::-1], trail[::-1]
    return cc.membrane(lead, trail, nv=10, thickness=0.010, billow=-0.004, normal_hint=Vector((0, 0, 1)))


def bone(mb, pts, radii, sides=7):
    p3 = [Vector((x, y, zf(x) + 0.007)) for x, y in pts]
    mb.add(cc.limb(p3, radii, sides=sides, steps=3), BONE)


def body_parts():
    rows = [  # (y, z, half width, half height): egg sections, nose to rump
        # face (Mystacina photos): short blunt muzzle, a clear stop, then a high domed crown
        (-0.271, 0.010, 0.0, 0.0),
        (-0.267, 0.008, 0.015, 0.018),
        (-0.258, 0.005, 0.023, 0.026),
        (-0.246, 0.004, 0.029, 0.032),
        (-0.232, 0.006, 0.033, 0.035),
        (-0.216, 0.014, 0.039, 0.044),
        (-0.198, 0.024, 0.049, 0.055),
        (-0.176, 0.030, 0.057, 0.060),
        (-0.148, 0.025, 0.060, 0.057),
        (-0.118, 0.014, 0.061, 0.050),
        (-0.055, 0.010, 0.080, 0.058),
        (0.005, 0.006, 0.086, 0.062),
        (0.075, 0.002, 0.076, 0.056),
        (0.140, 0.000, 0.058, 0.044),
        (0.190, 0.002, 0.036, 0.030),
        (0.215, 0.004, 0.0, 0.0),
    ]
    parts = [cc.axis(rows, sides=24, power=2.0, steps=3)]
    # lower jaw and chin, set back under the overhanging upper lip
    parts.append(nh.ellipsoid((0, -0.226, -0.017), (0.022, 0.030, 0.011), subdivisions=3))
    # puffy upper-lip pads either side of the nose (the bristly "moustache" of Mystacina)
    for sx in (-1, 1):
        parts.append(nh.ellipsoid((sx * 0.017, -0.249, -0.002), (0.013, 0.019, 0.014), subdivisions=3))
        # full cheeks below and behind the eye
        parts.append(nh.ellipsoid((sx * 0.033, -0.205, 0.004), (0.018, 0.026, 0.019), subdivisions=3))
    # upper arms (furred) into the wing roots
    for sx in (-1, 1):
        parts.append(cc.limb([Vector((sx * 0.03, -0.04, 0.005)), Vector((sx * 0.10, -0.03, zf(0.10))),
                              Vector((sx * 0.20, 0.0, zf(0.20)))], [0.030, 0.020, 0.012], sides=10))
        # thighs and shins (strong hind legs) out to the ankle
        parts.append(cc.limb([Vector((sx * 0.035, 0.14, -0.004)), Vector((sx * 0.085, 0.19, zf(0.085) - 0.01)),
                              Vector((sx * ANKLE[0], ANKLE[1], zf(ANKLE[0]) - 0.006))], [0.024, 0.014, 0.008],
                             sides=10))
    return parts


MUZZLE = (0.25, 0.18, 0.16)
TRAGUS = (0.55, 0.40, 0.34)
LIP = (0.09, 0.06, 0.055)


def mouth_z(y):
    """Mouth line: from under the nose pad back to below the eye."""
    return -0.005 + 0.003 * (y + 0.262) / 0.060


def paint(co, n):
    c = cc.countershade(n, BELLY, nh.lerp(BELLY, FUR, 0.6), FUR)
    c = nh.lerp(c, SKIN, nh.smoothstep(0.12, 0.20, abs(co.x)))   # bare forearm skin
    c = cc.mottle(c, co, amount=0.05, scale=35.0)
    # sparsely furred, darker muzzle in front of the eyes
    c = nh.lerp(c, MUZZLE, 0.75 * nh.smoothstep(-0.222, -0.248, co.y))
    # bare nose pad
    c = nh.lerp(c, NOSE, nh.smoothstep(-0.262, -0.268, co.y) * nh.smoothstep(-0.002, 0.006, co.z))
    # mouth line between the upper-lip pads and the lower jaw
    if -0.264 < co.y < -0.203 and abs(co.z - mouth_z(co.y)) < 0.0035 and n.y < 0.5:
        c = nh.lerp(c, LIP, 0.92)
    return c


def ear(mb, sx):
    """Big pointed-oval ear with a rounded tip, cupped and opening forward-outward, with a long tragus."""
    base = Vector((sx * 0.042, -0.158, 0.056))
    tip = Vector((sx * 0.110, -0.182, 0.185))
    mid = base.lerp(tip, 0.45) + Vector((sx * 0.012, 0.004, 0.0))
    # thickness axis: the opening faces forward and ~35 deg outward (seen broad in side photos)
    ref = Vector((-sx * 0.72, 0.70, 0.0)).normalized()
    ts = [0.0, 0.15, 0.30, 0.45, 0.60, 0.72, 0.82, 0.90, 0.95, 0.985, 1.0]
    ws = [0.030, 0.040, 0.044, 0.044, 0.040, 0.034, 0.027, 0.019, 0.013, 0.007, 0.0]
    def along(t):
        return base.lerp(mid, t / 0.45) if t <= 0.45 else mid.lerp(tip, (t - 0.45) / 0.55)
    secs = [(tuple(along(t)), w, 0.0045 if w > 0 else 0.0) for t, w in zip(ts, ws)]
    bm = cc.loft(cc.densify(secs, 2), sides=14, power=2.0, ref=ref)
    # cup it: push the middle of the ear's width away from the opening (concave front)
    axis_dir = (tip - base).normalized()
    side = axis_dir.cross(ref).normalized()
    for v in bm.verts:
        rel = v.co - base
        al = rel.dot(axis_dir)
        w = (rel - axis_dir * al).dot(side)
        v.co += ref * (0.018 * (1.0 - min(1.0, (w / 0.042) ** 2)) * min(1.0, al / 0.05) * (1.0 - 0.6 * min(1.0, al / 0.14)))
    bm = nh.outward(bm)
    mb.add(bm, lambda co, n: nh.lerp(SKIN, EAR_IN, nh.smoothstep(-0.3, 0.4, -n.dot(ref))))
    # tragus: long, narrow, pale blade standing up inside the front of the ear opening
    tb = base + Vector((sx * 0.006, -0.010, 0.004)) - ref * 0.007
    mb.add(cc.limb([tb, tb + Vector((sx * 0.006, -0.010, 0.032)), tb + Vector((sx * 0.008, -0.014, 0.060)),
                    tb + Vector((sx * 0.009, -0.015, 0.074))],
                   [0.0080, 0.0072, 0.0048, 0.0014], sides=10, flat=(1.0, 0.45)), TRAGUS)


def build():
    fuzz = cc.fuzz_disp(0.0006, 90.0)

    def disp(co, n):
        # thick, slightly tousled fur on the crown and cheeks; the muzzle stays sleek
        head = nh.smoothstep(-0.12, -0.16, co.y) * nh.smoothstep(-0.250, -0.222, co.y)
        return fuzz(co, n) + head * 0.0016 * noise.noise(co * 150.0)

    body = cc.fuse([(p, FUR) for p in body_parts()], voxel=0.005, smooth=4, max_tris=6500, disp=disp)
    mb = nh.MeshBuilder()
    mb.add(body, paint)
    for sx in (-1, 1):
        mb.add(wing(sx), MEM, smooth=False)
        sh = (sx * SHOULDER[0] * 2.4, -0.02)
        elbow = (sx * 0.20, 0.0)
        wr = (sx * WRIST[0], WRIST[1])
        bone(mb, [elbow, ((elbow[0] + wr[0]) / 2, -0.11), wr], [0.012, 0.010, 0.011])   # forearm
        for tip, r in ((TIP3, 0.0065), (TIP4, 0.0055), (TIP5, 0.0055)):
            t = (sx * tip[0], tip[1])
            m = ((wr[0] * 0.45 + t[0] * 0.55), wr[1] * 0.45 + t[1] * 0.55 - 0.012)
            bone(mb, [wr, m, t], [r, r * 0.8, 0.002], sides=6)
        bone(mb, [wr, (sx * 0.56, -0.185), (sx * 0.66, -0.170)], [0.006, 0.004, 0.002], sides=6)  # digit 2
        # thumb with its claw (Mystacina has a talon on the thumb claw)
        w3 = Vector((wr[0], wr[1], zf(WRIST[0]) + 0.006))
        mb.add(cc.limb([w3, w3 + Vector((sx * 0.012, -0.030, 0.004))], [0.006, 0.004], sides=6), SKIN)
        mb.add(cc.curved_cone(w3 + Vector((sx * 0.012, -0.030, 0.004)), w3 + Vector((sx * 0.014, -0.045, 0.002)),
                              w3 + Vector((sx * 0.012, -0.050, -0.006)), 0.004), CLAW, smooth=False)
        # feet: five clawed toes pointing back from the ankle
        a = Vector((sx * ANKLE[0], ANKLE[1], zf(ANKLE[0]) - 0.006))
        for k in range(5):
            off = (k - 2) * 0.006
            t0 = a + Vector((sx * off, 0.006, 0))
            t1 = t0 + Vector((sx * off * 0.6, 0.030, -0.004))
            mb.add(cc.limb([t0, t1], [0.004, 0.0025], sides=5), SKIN)
            mb.add(cc.curved_cone(t1, t1 + Vector((0, 0.006, -0.002)), t1 + Vector((0, 0.008, -0.008)), 0.0025),
                   CLAW, smooth=False)
        ear(mb, sx)
        # small beady eyes set in the fur just in front of the ear base, with a dark lid rim
        # (looks side-forward, so the eyes show in a head-on view as in the Mystacina face photos)
        mb.add(nh.ellipsoid((sx * 0.0385, -0.218, 0.037), (0.0066, 0.0066, 0.0066), subdivisions=2), EYE)
        mb.add(nh.ellipsoid((sx * 0.0365, -0.2175, 0.037), (0.0078, 0.0082, 0.0080), subdivisions=2), LIP)  # lid rim
        # nostril openings flush on the front of the nose pad, facing forward and a little outward
        mb.add(nh.ellipsoid((sx * 0.0046, -0.2715, 0.0150), (0.0017, 0.0016, 0.0016), subdivisions=2), LIP)
    # fleshy, upturned nose pad projecting from the blunt muzzle
    mb.add(nh.ellipsoid((0, -0.264, 0.011), (0.0105, 0.0085, 0.0080), subdivisions=3), NOSE_TUBE)
    # tail membrane between the ankles, with the short tail poking up through it near the middle
    lead, trail = [], []
    for i in range(17):
        u = i / 16
        x = -ANKLE[0] + 2 * ANKLE[0] * u
        lead.append(Vector((x, 0.15 + 0.03 * abs(x) / ANKLE[0], -0.002)))
        trail.append(Vector((x, ANKLE[1] + 0.045 * (1 - (x / ANKLE[0]) ** 2) - 0.0, zf(ANKLE[0]) - 0.008)))
    mb.add(cc.membrane(lead, trail, nv=8, thickness=0.008, billow=-0.004), MEM, smooth=False)
    mb.add(cc.limb([Vector((0, 0.19, 0.004)), Vector((0, 0.245, 0.012)), Vector((0, 0.268, 0.016))],
                   [0.009, 0.006, 0.002], sides=7), FUR)
    return mb.to_object(NAME)


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.10, 0.14, 0.20), views=((0, 70), (35, 25), (180, 40)))
