"""
Procedural Dimorphodon macronyx (Early Jurassic, Lyme Regis, Dorset) for map colonies.

An early pterosaur with an outsized, deep, puffin-like skull (lightened by big openings)
on a short neck, two kinds of teeth (long fangs in front, small blades behind), short,
broad wings and a long, stiff tail. Painted boldly: dark charcoal body and wings, a
yellow-and-red face and beak, pale throat. Built with nh_jur_flyer. Faces -Y, pivot at
the body centre.

Usage:
  blender --background --python tools/blender/dimorphodon_macronyx.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dimorphodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_flyer as fl  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector  # noqa: E402

DARK = (0.14, 0.13, 0.13)
YEL = (0.92, 0.72, 0.18)
RED = (0.78, 0.18, 0.10)
MEM = (0.26, 0.20, 0.18)


def face(co, n, c):
    if co.y < -0.2:
        k = nh.smoothstep(-0.2, -0.26, co.y)
        f = nh.lerp(YEL, RED, nh.smoothstep(-0.35, -0.41, co.y))
        c = nh.lerp(c, f, k)
        # dark gape line along the jaws
        if co.y < -0.24 and abs(co.x) > 0.006:
            zl = -0.012 * nh.smoothstep(-0.24, -0.44, co.y)
            c = nh.lerp(c, (0.12, 0.06, 0.05), 1.0 - nh.smoothstep(0.002, 0.004, abs(co.z - zl)))
    return c


def extras(spine):
    """Two kinds of teeth: 4 long fangs at the front of each jaw, a row of small blades behind."""
    crisp = []
    for i in range(10):
        y = -0.415 + i * 0.016
        fang = i < 4
        ln = (0.03 - i * 0.002) if fang else 0.010
        r = 0.0045 if fang else 0.0028
        for sx in (1, -1):
            b = Vector((sx * (0.010 + i * 0.0012), y, -0.002 - (9 - i) * 0.001))
            crisp.append((kit.cone(b, b + Vector((0, -0.004, -ln)), r, sides=5), kit.TOOTH))
            b2 = Vector((sx * (0.009 + i * 0.0012), y + 0.006, -0.016 - (9 - i) * 0.0008))
            crisp.append((kit.cone(b2, b2 + Vector((0, -0.003, ln * 0.8)), r * 0.9, sides=5), kit.TOOTH))
    return [], crisp


# membrane wing (dossier: span 1.45 m for a 1 m animal; short broad wing, the wrist the most
# forward point, the wing finger swept back to a pointed tip, the trailing edge concave and
# reaching the ankle). Right side (x > 0); z gets the dihedral.
LEAD = [(0.03, -0.065, 0.01), (0.13, -0.09, 0.012), (0.25, -0.12, 0.012), (0.29, -0.115, 0.01),
        (0.45, -0.07, 0.004), (0.60, 0.0, 0.0), (0.70, 0.08, 0.0), (0.74, 0.13, 0.0)]
TRAIL = [(0.04, 0.10, -0.01), (0.12, 0.135, -0.018), (0.22, 0.125, -0.01), (0.36, 0.095, 0.0),
         (0.50, 0.085, 0.0), (0.62, 0.095, 0.0), (0.70, 0.115, 0.0), (0.742, 0.135, 0.0)]


def wing_col(co, n):
    c = nh.lerp((0.10, 0.09, 0.09), MEM, nh.smoothstep(-0.1, 0.0, co.y - abs(co.x) * 0.12))
    if n.z < -0.3:
        c = nh.lerp(c, (0.42, 0.36, 0.32), 0.45)
    return c


def build(sp):
    """nh_jur_flyer.build with real membranes (nh_cre_core.membrane, aerofoil thickness) in place
    of the flat wing panels."""
    spine = kit.Spine(sp.rows, steps=4)
    fused = [(spine.mesh(sides=20), (0.5,) * 3)]
    for sx in (1, -1):
        pts = [(sx * x, y, z + abs(x) * sp.dihedral) for x, y, z in sp.arm]
        fused.append((kit.limb(pts, sp.arm_r, sides=8), (0.5,) * 3))
        pts = [(sx * x, y, z + abs(x) * sp.dihedral) for x, y, z in sp.legs]
        fused.append((kit.limb(pts, sp.leg_r, sides=8), (0.5,) * 3))
    ef, crisp = sp.extras(spine)
    body = kit.fuse_parts(fused + ef, sp.voxel, sp.max_tris, smooth=4)
    mb = nh.MeshBuilder()
    mb.add(body, sp.paint)
    for sx in (1, -1):
        ld = cc.polyline([(sx * x, y, z + abs(x) * sp.dihedral) for x, y, z in LEAD], 24)
        tr = cc.polyline([(sx * x, y, z + abs(x) * sp.dihedral) for x, y, z in TRAIL], 24)
        mb.add(cc.membrane(ld, tr, nv=8, thickness=0.008, billow=0.006), wing_col, smooth=False)
        # feet: three small clawed toes hanging off each ankle
        a = Vector((sx * 0.12, 0.135, -0.03))
        for k in (-1, 0, 1):
            crisp.append((kit.cone(a, a + Vector((sx * 0.006 * k, 0.022, -0.006)), 0.003, sides=4), DARK))
        # 'macronyx' (large claw): three hooked hand claws at the wrist, on the leading edge
        w = Vector((sx * 0.28, -0.122, 0.012 + 0.28 * sp.dihedral))
        for k in range(3):
            b = w + Vector((sx * 0.008 * (k - 1), -0.004, 0.0))
            crisp.append((kit.cone(b, b + Vector((sx * 0.004 * (k - 1), -0.022, -0.008)), 0.0035, sides=5), DARK))
    kit.eyes(mb, sp.eye, sp.eye_r, iris=sp.eye_color)
    for bm, col in crisp:
        mb.add(bm, col, smooth=False)
    return kit.finish(mb, sp.name, pivot="center")


SPEC = fl.Spec(
    name="Dimorphodon",
    # tail ~half the length, short neck, deep puffin-like skull ~0.23 of the length (23 cm skull,
    # 1 m animal), deepest over the orbit and still deep at the snout
    rows=[(0, 0.6, 0.0, 0, 0), (0, 0.45, 0.0, 0.006, 0.006), (0, 0.25, 0.0, 0.009, 0.009), (0, 0.12, 0.0, 0.022, 0.022),
          (0, 0.04, 0.0, 0.045, 0.042), (0, -0.05, 0.005, 0.05, 0.046), (0, -0.12, 0.015, 0.03, 0.03),
          (0, -0.17, 0.028, 0.024, 0.027), (0, -0.205, 0.035, 0.03, 0.05), (0, -0.26, 0.032, 0.029, 0.056),
          (0, -0.32, 0.014, 0.024, 0.044), (0, -0.38, 0.0, 0.018, 0.03), (0, -0.42, -0.008, 0.011, 0.015), (0, -0.44, -0.012, 0, 0)],
    paint=kit.paint(back=DARK, flank=(0.22, 0.20, 0.19), belly=(0.70, 0.66, 0.60), extra=face),
    wing=[(0.03, -0.08), (0.3, -0.1), (0.3, 0.1)],   # unused (membrane built in build())
    wing_color=wing_col,
    arm=[(0.02, -0.065, 0.01), (0.13, -0.09, 0.012), (0.25, -0.12, 0.012), (0.29, -0.115, 0.01), (0.45, -0.07, 0.004),
         (0.60, 0.0, 0.0), (0.70, 0.08, 0.0), (0.74, 0.13, 0.0)],
    arm_r=[0.02, 0.014, 0.012, 0.009, 0.006, 0.0045, 0.003, 0.0012],
    legs=[(0.03, 0.04, -0.01), (0.07, 0.09, -0.02), (0.12, 0.135, -0.025)], leg_r=[0.016, 0.01, 0.006],
    eye=(0.024, -0.255, 0.064), eye_r=0.012, eye_color=(0.9, 0.85, 0.3),
    extras=extras, max_tris=9000,
)

if __name__ == "__main__":
    nh.run(lambda: build(SPEC), "Dimorphodon", **fl.PREVIEW)
