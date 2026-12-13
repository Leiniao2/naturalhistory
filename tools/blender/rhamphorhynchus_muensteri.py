"""
Procedural Rhamphorhynchus muensteri (Late Jurassic Solnhofen pterosaur) for map colonies.

A long-tailed "rhamphorhynchoid" pterosaur flying with its long, narrow wings spread: a
slender skull with a toothless beak tip and long, forward-raking interlocking teeth for
catching fish, a short neck, and a long stiff tail ending in a vertical, diamond-shaped
vane (red here). Grey-brown pycnofibre coat, pale throat, rust-brown membranes with a dark
leading edge. Built with nh_jur_flyer. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/rhamphorhynchus_muensteri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Rhamphorhynchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_flyer as fl  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector  # noqa: E402

VANE = (0.75, 0.20, 0.12)
MEM = (0.52, 0.30, 0.18)
MEM_EDGE = (0.22, 0.14, 0.10)


def wing_color(co, n):
    k = nh.smoothstep(-0.02, 0.08, co.y + 0.13 - abs(co.x) * 0.14)
    return nh.lerp(MEM_EDGE, MEM, k)


def extras(spine):
    crisp = [(kit.blade([(0.6, 0.0), (0.68, 0.05), (0.77, 0.0), (0.68, -0.03)], 0.004), VANE)]
    for i in range(7):
        y = -0.335 - i * 0.014
        for sx in (1, -1):
            b = Vector((sx * 0.011, y, 0.018 - i * 0.0012))
            crisp.append((kit.cone(b, b + Vector((sx * 0.004, -0.014, -0.016)), 0.003, sides=4), kit.TOOTH))
            b2 = Vector((sx * 0.009, y + 0.005, 0.004 - i * 0.0012))
            crisp.append((kit.cone(b2, b2 + Vector((sx * 0.004, -0.012, 0.014)), 0.0026, sides=4), kit.TOOTH))
    return [], crisp


# membrane wing (dossier: long narrow wings, span ~1.45x the length; the wrist the most forward
# point, the long wing finger swept back to a pointed tip, concave trailing edge to the ankle)
LEAD = [(0.03, -0.07, 0.01), (0.17, -0.10, 0.012), (0.30, -0.135, 0.012), (0.34, -0.13, 0.01),
        (0.55, -0.08, 0.004), (0.75, 0.0, 0.0), (0.88, 0.08, 0.0), (0.93, 0.13, 0.0)]
TRAIL = [(0.04, 0.09, -0.01), (0.12, 0.125, -0.016), (0.24, 0.115, -0.01), (0.40, 0.08, 0.0),
         (0.58, 0.065, 0.0), (0.75, 0.08, 0.0), (0.88, 0.11, 0.0), (0.932, 0.135, 0.0)]


def wing_col2(co, n):
    c = wing_color(co, n)
    if n.z < -0.3:
        c = nh.lerp(c, (0.72, 0.62, 0.50), 0.4)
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
        ld = cc.polyline([(sx * x, y, z + abs(x) * sp.dihedral) for x, y, z in LEAD], 26)
        tr = cc.polyline([(sx * x, y, z + abs(x) * sp.dihedral) for x, y, z in TRAIL], 26)
        mb.add(cc.membrane(ld, tr, nv=8, thickness=0.008, billow=0.006), wing_col2, smooth=False)
        a = Vector((sx * 0.12, 0.125, -0.028))
        for k in (-1, 0, 1):
            crisp.append((kit.cone(a, a + Vector((sx * 0.006 * k, 0.02, -0.005)), 0.0028, sides=4), MEM_EDGE))
        w = Vector((sx * 0.31, -0.137, 0.012 + 0.31 * sp.dihedral))
        for k in range(3):
            b = w + Vector((sx * 0.007 * (k - 1), -0.003, 0.0))
            crisp.append((kit.cone(b, b + Vector((sx * 0.003 * (k - 1), -0.016, -0.006)), 0.0028, sides=5), MEM_EDGE))
    kit.eyes(mb, sp.eye, sp.eye_r, iris=sp.eye_color)
    for bm, col in crisp:
        mb.add(bm, col, smooth=False)
    return kit.finish(mb, sp.name, pivot="center")


SPEC = fl.Spec(
    name="Rhamphorhynchus",
    rows=[(0, 0.75, 0.0, 0, 0), (0, 0.6, 0.0, 0.005, 0.005), (0, 0.35, 0.0, 0.007, 0.007), (0, 0.15, 0.0, 0.02, 0.02),
          (0, 0.05, 0.0, 0.045, 0.04), (0, -0.05, 0.005, 0.05, 0.045), (0, -0.13, 0.012, 0.032, 0.032),
          (0, -0.19, 0.022, 0.02, 0.022), (0, -0.25, 0.03, 0.022, 0.024), (0, -0.29, 0.03, 0.026, 0.026),
          (0, -0.34, 0.016, 0.016, 0.016), (0, -0.41, 0.008, 0.01, 0.009), (0, -0.46, 0.004, 0.005, 0.004), (0, -0.48, 0.003, 0, 0)],
    paint=kit.paint(back=(0.36, 0.31, 0.26), flank=(0.50, 0.44, 0.36), belly=(0.86, 0.80, 0.70)),
    wing=[(0.03, -0.08), (0.3, -0.1), (0.3, 0.1)],   # unused (membrane built in build())
    wing_color=wing_color,
    arm=[(0.02, -0.07, 0.01), (0.17, -0.10, 0.012), (0.30, -0.135, 0.012), (0.34, -0.13, 0.01), (0.55, -0.08, 0.004),
         (0.75, 0.0, 0.0), (0.88, 0.08, 0.0), (0.93, 0.13, 0.0)],
    arm_r=[0.018, 0.013, 0.011, 0.008, 0.0055, 0.004, 0.0025, 0.001],
    legs=[(0.03, 0.04, -0.01), (0.08, 0.085, -0.018), (0.12, 0.125, -0.024)], leg_r=[0.014, 0.009, 0.0055],
    eye=(0.02, -0.285, 0.04), eye_r=0.011,
    extras=extras, max_tris=9000,
)

if __name__ == "__main__":
    nh.run(lambda: build(SPEC), "Rhamphorhynchus", **fl.PREVIEW)
