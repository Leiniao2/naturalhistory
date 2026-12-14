"""
Procedural Austriadactylus cristatus (Late Triassic pterosaur, Norian of the Austrian
Alps, wingspan ~1.2 m) for map colonies, flying with the wings spread.

One of the oldest pterosaurs: a long-tailed early form with a long, low skull topped by
a thin bony crest running along the snout, jaws with large fangs at the front and many
small multi-cusped teeth behind, a short neck, a compact furry body, long narrow wings
on the elongated fourth finger and a long, flexible tail (no rod-like stiffening, unlike later rhamphorhynchids) with a small speculative vane. Built with the
Jurassic flier recipe (nh_jur_flyer.py, as rhamphorhynchus_muensteri.py) plus a crisp
head crest. Grey-brown pycnofibre coat, pale throat, brown membranes with a dark leading
edge, red crest and tail vane (speculative). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/austriadactylus_cristatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Austriadactylus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_flyer as fl  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector  # noqa: E402

CREST = (0.78, 0.18, 0.10)
VANE = (0.72, 0.20, 0.12)
MEM = (0.46, 0.32, 0.22)
MEM_EDGE = (0.20, 0.14, 0.10)


def wing_color(co, n):
    k = nh.smoothstep(-0.02, 0.08, co.y + 0.13 - abs(co.x) * 0.14)
    return nh.lerp(MEM_EDGE, MEM, k)


def crest_col(co, n):
    return nh.lerp(CREST, (0.95, 0.70, 0.30), nh.smoothstep(0.035, 0.052, co.z))


def extras(spine):
    # small speculative tail-tip vane (restorations show one; no soft tissue known)
    crisp = [(kit.blade([(0.60, -0.010), (0.645, 0.022), (0.70, -0.012), (0.645, -0.032)], 0.003), VANE),
             # thin crest on the premaxillae: tallest near the snout tip (Dalla Vecchia et al. 2002,
             # crest widens as it descends towards the snout), ~2 cm on an 11 cm skull
             (kit.blade([(-0.472, 0.010), (-0.468, 0.036), (-0.455, 0.050), (-0.435, 0.052), (-0.41, 0.046),
                         (-0.385, 0.038), (-0.36, 0.032), (-0.37, 0.026), (-0.42, 0.022), (-0.46, 0.014)], 0.0035),
              crest_col)]
    # heterodont teeth: 5 big recurved fangs at the front of the upper jaw, small cusped teeth behind
    for i in range(10):
        y = -0.463 + i * 0.012
        big = i < 3
        ln = 0.016 if big else 0.007
        for sx in (1, -1):
            b = Vector((sx * 0.008, y, 0.012 + i * 0.0010))
            crisp.append((kit.cone(b, b + Vector((sx * 0.002, 0.004 if big else -0.002, -ln)),
                                   0.0030 if big else 0.0022, sides=4), kit.TOOTH))
            if i > 0:
                b2 = Vector((sx * 0.007, y + 0.004, 0.0 + i * 0.0010))
                crisp.append((kit.cone(b2, b2 + Vector((sx * 0.002, -0.002, ln * 0.8)), 0.0022, sides=4), kit.TOOTH))
    return [], crisp


# membrane wing: wrist is the most forward point, long wing finger swept back to a pointed tip,
# concave trailing edge running in to the ankle (as rhamphorhynchus_muensteri.py); Triassic forms
# have relatively shorter, broader wings than Rhamphorhynchus (span ~1.6x total length here)
LEAD = [(0.03, -0.075, 0.01), (0.15, -0.10, 0.012), (0.27, -0.13, 0.012), (0.31, -0.125, 0.01),
        (0.50, -0.075, 0.004), (0.68, 0.0, 0.0), (0.80, 0.075, 0.0), (0.85, 0.12, 0.0)]
TRAIL = [(0.04, 0.09, -0.01), (0.12, 0.13, -0.016), (0.23, 0.12, -0.01), (0.37, 0.085, 0.0),
         (0.53, 0.07, 0.0), (0.68, 0.085, 0.0), (0.80, 0.11, 0.0), (0.852, 0.125, 0.0)]


def wing_col2(co, n):
    c = wing_color(co, n)
    if n.z < -0.3:
        c = nh.lerp(c, (0.72, 0.62, 0.50), 0.4)
    return c


def build(sp):
    """nh_jur_flyer.build with aerofoil membranes (nh_cre_core.membrane) instead of flat panels."""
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
        a = Vector((sx * 0.12, 0.13, -0.03))   # foot claws
        for k in (-1, 0, 1):
            crisp.append((kit.cone(a, a + Vector((sx * 0.006 * k, 0.018, -0.005)), 0.0026, sides=4), MEM_EDGE))
        w = Vector((sx * 0.27, -0.132, 0.012 + 0.27 * sp.dihedral))   # three hand claws at the wrist
        for k in range(3):
            b = w + Vector((sx * 0.007 * (k - 1), -0.003, 0.0))
            crisp.append((kit.cone(b, b + Vector((sx * 0.003 * (k - 1), -0.016, -0.006)), 0.0028, sides=5), MEM_EDGE))
    kit.eyes(mb, sp.eye, sp.eye_r, iris=sp.eye_color)
    for bm, col in crisp:
        mb.add(bm, col, smooth=False)
    return kit.finish(mb, sp.name, pivot="center")


# spine rows tail tip -> snout; the tail (flexible in Austriadactylus: no rod-like bundle of
# zygapophyses) sags gently instead of running dead straight; skull ~11 cm = 0.09 of the span
SPEC = fl.Spec(
    name="Austriadactylus",
    rows=[(0, 0.68, -0.030, 0, 0), (0, 0.58, -0.024, 0.005, 0.005), (0, 0.45, -0.014, 0.007, 0.007),
          (0, 0.30, -0.005, 0.010, 0.010), (0, 0.15, 0.0, 0.021, 0.021),
          (0, 0.05, 0.0, 0.048, 0.043), (0, -0.05, 0.005, 0.052, 0.047), (0, -0.13, 0.012, 0.032, 0.032),
          (0, -0.19, 0.020, 0.020, 0.022), (0, -0.26, 0.028, 0.023, 0.025), (0, -0.30, 0.028, 0.025, 0.026),
          (0, -0.36, 0.018, 0.016, 0.018), (0, -0.42, 0.011, 0.010, 0.011), (0, -0.46, 0.006, 0.006, 0.006),
          (0, -0.475, 0.005, 0, 0)],
    paint=kit.paint(back=(0.34, 0.30, 0.26), flank=(0.50, 0.44, 0.38), belly=(0.86, 0.80, 0.70)),
    wing=[(0.03, -0.08), (0.3, -0.1), (0.3, 0.1)],   # unused (membrane built in build())
    wing_color=wing_color,
    arm=[(x, y, z) for x, y, z in LEAD],
    arm_r=[0.018, 0.013, 0.011, 0.008, 0.0055, 0.004, 0.0025, 0.001],
    legs=[(0.03, 0.04, -0.01), (0.08, 0.088, -0.02), (0.12, 0.128, -0.026)], leg_r=[0.014, 0.009, 0.0055],
    eye=(0.020, -0.295, 0.040), eye_r=0.011,
    extras=extras, max_tris=9000,
)

if __name__ == "__main__":
    nh.run(lambda: build(SPEC), "Austriadactylus", **fl.PREVIEW)
