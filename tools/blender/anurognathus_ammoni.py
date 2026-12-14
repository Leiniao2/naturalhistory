"""
Procedural Anurognathus ammoni (Late Jurassic Solnhofen pterosaur, Bavaria) for map
colonies (Soar style).

A tiny, frog-faced pterosaur with a wingspan of about 35-50 cm: a very short, broad,
rounded head with a wide gape full of small peg-like teeth and large forward-facing eyes,
a compact body covered in fuzzy pycnofibres, broad wings and only a stub of a tail. It
probably hawked insects in the air at dusk, like a nightjar or a bat. Painted dusky grey-
brown with a paler throat and belly and dark wing membranes (colour unknown). Built with
nh_jur_flyer. Faces -Y, span along X, pivot at the body centre.

Usage:
  blender --background --python tools/blender/anurognathus_ammoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Anurognathus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_flyer as fl  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

MEM = (0.30, 0.25, 0.22)
MEM_EDGE = (0.14, 0.11, 0.10)


def wing_color(co, n):
    k = nh.smoothstep(-0.02, 0.1, co.y + 0.16 - abs(co.x) * 0.2)
    return nh.lerp(MEM_EDGE, MEM, k)


def fuzz(co, n, c):
    m = noise.noise(co * 120.0)
    return tuple(v * (1.0 + 0.18 * m) for v in c)


def extras(spine):
    crisp = []
    # small peg teeth along the wide gape
    for i in range(7):
        a = -0.6 + 1.2 * i / 6
        x = 0.038 * a
        y = -0.172 + 0.022 * a * a
        crisp.append((kit.cone(Vector((x, y, -0.002)), Vector((x, y - 0.002, -0.008)), 0.0018, sides=4), kit.TOOTH))
    return [], crisp


# half-wing (right side, x > 0): shoulder, elbow, wrist, then the wing finger (three phalanges,
# the fourth lost) curving back to the tip. Short, broad wings with the membrane to the ankle.
ARM = [(0.02, -0.06, 0.006), (0.10, -0.088, 0.014), (0.18, -0.10, 0.018), (0.21, -0.102, 0.018),
       (0.33, -0.086, 0.014), (0.46, -0.042, 0.006), (0.555, 0.02, -0.004), (0.59, 0.062, -0.008)]
ARM_R = [0.012, 0.010, 0.0075, 0.006, 0.0045, 0.0035, 0.0022, 0.0012]
# trailing edge: hip -> ankle -> a shallow concave sweep out to the wing tip
TRAIL = [(0.03, 0.045, 0.0), (0.085, 0.095, -0.004), (0.13, 0.13, -0.006), (0.25, 0.10, -0.002),
         (0.37, 0.083, 0.0), (0.49, 0.072, -0.004), (0.565, 0.066, -0.007), (0.59, 0.062, -0.008)]
LEG = [(0.03, 0.035, -0.008), (0.085, 0.09, -0.012), (0.13, 0.13, -0.010)]

SPEC = fl.Spec(
    name="Anurognathus",
    # stub tail; compact body; a frog-like head wider than long on a short neck
    rows=[(0, 0.115, 0.0, 0, 0), (0, 0.10, 0.0, 0.008, 0.008), (0, 0.065, 0.0, 0.028, 0.026), (0, 0.0, 0.0, 0.046, 0.040),
          (0, -0.065, 0.004, 0.042, 0.038), (0, -0.10, 0.008, 0.030, 0.029), (0, -0.125, 0.012, 0.050, 0.036),
          (0, -0.15, 0.012, 0.055, 0.031), (0, -0.168, 0.007, 0.046, 0.021), (0, -0.178, 0.004, 0, 0)],
    paint=kit.paint(back=(0.28, 0.24, 0.20), flank=(0.42, 0.36, 0.30), belly=(0.80, 0.74, 0.64), extra=fuzz),
    wing=[], wing_color=wing_color, arm=ARM, arm_r=ARM_R, legs=LEG, leg_r=[0.010, 0.007, 0.0045],
    eye=(0.036, -0.138, 0.024), eye_r=0.0145, eye_color=(0.75, 0.45, 0.10),
    voxel=0.004, max_tris=6000,
    extras=extras,
)


def build():
    """nh_jur_flyer.build with a cambered membrane wing (nh_cre_core.membrane: thick along the
    arm, thin at the trailing edge, billowed) instead of a flat panel, a small propatagium in
    front of the arm, and webbed feet at the ankles."""
    import nh_cre_core as cc
    sp = SPEC
    spine = kit.Spine(sp.rows, steps=4)
    fused = [(spine.mesh(sides=16), (0.5,) * 3)]
    crisp = []
    for sx in (1, -1):
        fused.append((kit.limb([(sx * x, y, z) for x, y, z in ARM], ARM_R, sides=8), (0.5,) * 3))
        fused.append((kit.limb([(sx * x, y, z) for x, y, z in LEG], sp.leg_r, sides=8), (0.5,) * 3))
    ef, ec = sp.extras(spine)
    crisp += ec
    body = kit.fuse_parts(fused, sp.voxel, sp.max_tris, smooth=4)
    mb = nh.MeshBuilder()
    mb.add(body, sp.paint)
    up = Vector((0, 0, 1))
    for sx in (1, -1):
        m = lambda pts: [Vector((sx * x, y, z)) for x, y, z in pts]
        lead = cc.polyline(m(ARM), 26)
        trail = cc.polyline(m(TRAIL), 26)
        mb.add(cc.membrane(lead, trail, nv=8, thickness=0.004, billow=0.012, normal_hint=up), wing_color)
        # propatagium: shoulder to wrist, held by the pteroid
        pro_lead = cc.polyline(m([(0.025, -0.075, 0.008), (0.10, -0.106, 0.014), (0.175, -0.114, 0.017)]), 8)
        pro_trail = cc.polyline(m(ARM[:3]), 8)
        mb.add(cc.membrane(pro_lead, pro_trail, nv=2, thickness=0.003, billow=0.0, normal_hint=up), wing_color)
        # small clawed fingers at the wrist
        w = Vector((sx * 0.185, -0.102, 0.018))
        for k in range(3):
            crisp.append((kit.cone(w, w + Vector((sx * (0.006 - 0.004 * k), -0.02 + 0.002 * k, -0.004)), 0.0018,
                                   sides=4), (0.20, 0.17, 0.15)))
        # foot: four slender toes behind the ankle
        an = Vector((sx * 0.13, 0.13, -0.010))
        for k in range(4):
            crisp.append((kit.cone(an, an + Vector((sx * (0.004 * k - 0.004), 0.022, -0.002)), 0.0016,
                                   sides=4), (0.26, 0.22, 0.19)))
    kit.eyes(mb, sp.eye, sp.eye_r, iris=sp.eye_color)
    for bm, col in crisp:
        mb.add(bm, col, smooth=False)
    return kit.finish(mb, sp.name, pivot="center")


if __name__ == "__main__":
    nh.run(build, "Anurognathus", **fl.PREVIEW)
