"""
Procedural Eudimorphodon ranzii (Late Triassic pterosaur, Norian Zorzino Limestone of
northern Italy, wingspan ~1 m) for map colonies, flying with the wings spread.

A small, early, long-tailed pterosaur. The skull is short (~6 cm, 0.06 of the span) and
fairly deep, with big orbits and no crest; the closed jaws show a mixed dentition: two big
fangs at the front of each upper jaw and one in each lower jaw, then rows of small
multi-cusped cheek teeth (three to five cusps). Short neck, compact pycnofibre-covered body,
narrow membrane wings on the long fourth finger running back to the ankle, three clawed
fingers at the wrist, clawed feet, and a long, still flexible tail (no rod-like bundle of
zygapophyses, unlike later rhamphorhynchids) ending in a small diamond vane (speculative).

Same recipe as austriadactylus_cristatus.py: one Spine loft (tail tip -> snout) fused with
the arm bones and legs (nh_jur_kit), aerofoil membranes (nh_cre_core.membrane) and crisp
teeth, claws and vane. Faces -Y, pivot at the body centre (Soar style).

Usage:
  blender --background --python tools/blender/eudimorphodon_ranzii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eudimorphodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_flyer as fl  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector  # noqa: E402

VANE = (0.70, 0.30, 0.12)
VANE_EDGE = (0.22, 0.12, 0.08)
MEM = (0.42, 0.29, 0.20)
MEM_EDGE = (0.22, 0.15, 0.10)
CLAW = (0.12, 0.09, 0.07)
TOOTH = (0.93, 0.89, 0.78)

# spine rows tail tip -> snout (x, y, z, half width, half height); skull 0.105 long on a 1.7 span
ROWS = [(0, 0.62, -0.034, 0, 0), (0, 0.52, -0.027, 0.0045, 0.0045), (0, 0.40, -0.017, 0.006, 0.006),
        (0, 0.27, -0.007, 0.0085, 0.0085), (0, 0.14, -0.001, 0.017, 0.017),
        (0, 0.06, 0.0, 0.044, 0.040), (0, -0.04, 0.004, 0.050, 0.045), (0, -0.11, 0.012, 0.027, 0.027),
        (0, -0.17, 0.024, 0.017, 0.019), (0, -0.203, 0.031, 0.021, 0.027), (0, -0.222, 0.030, 0.022, 0.032),
        (0, -0.248, 0.024, 0.016, 0.026), (0, -0.276, 0.018, 0.0105, 0.018), (0, -0.300, 0.013, 0.006, 0.009),
        (0, -0.311, 0.011, 0, 0)]


def row_at(y):
    """(z, half width, half height) of the head rows at y (linear)."""
    for a, b in zip(ROWS, ROWS[1:]):
        if b[1] <= y <= a[1]:
            t = (a[1] - y) / (a[1] - b[1])
            return tuple(a[k] + (b[k] - a[k]) * t for k in (2, 3, 4))
    return ROWS[-1][2:]


def cusped_tooth(base, down, height, width, cusps=3):
    """Flat multi-cusped cheek tooth in the jaw's side plane, cusps pointing along `down` (+-Z)."""
    bm = bmesh.new()
    pts = [(base.y + width * 0.5, base.z)]
    for k in range(cusps):
        y0 = base.y + width * 0.5 - width * k / cusps
        y1 = y0 - width / cusps
        tip = height * (1.0 if k == cusps // 2 else 0.62)
        pts.append(((y0 + y1) * 0.5, base.z + down * tip))
        pts.append((y1, base.z + down * height * 0.35 if k < cusps - 1 else base.z))
    t = 0.0014
    left = [bm.verts.new((base.x - t, y, z)) for y, z in pts]
    right = [bm.verts.new((base.x + t, y, z)) for y, z in pts]
    bm.faces.new(left)
    bm.faces.new(list(reversed(right)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([left[i], left[j], right[j], right[i]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def vane_col(co, n):
    d = abs((co.z + 0.031) / 0.024) + abs((co.y - 0.585) / 0.045)
    return nh.lerp(VANE, VANE_EDGE, nh.smoothstep(0.8, 1.0, d))


def extras(spine):
    # small speculative diamond vane round the tail tip (no soft tissue known for Eudimorphodon)
    crisp = [(kit.blade([(0.535, -0.031), (0.582, -0.008), (0.632, -0.033), (0.585, -0.056)], 0.003), vane_col)]
    # slim lower jaw slung under the skull, hinge behind the orbit -> symphysis under the fangs
    ys = (-0.212, -0.235, -0.26, -0.285, -0.302)
    jr = (0.0085, 0.0078, 0.0065, 0.0048, 0.0028)
    pts = []
    for y in ys:
        z, hw, hh = row_at(y)
        pts.append((0.0, y, z - hh * 0.62))
    jaw = kit.limb(pts, jr, sides=10)

    def jaw_at(y):
        for (a, ra), (b, rb), (ya, yb) in zip(zip(pts, jr), zip(pts[1:], jr[1:]), zip(ys, ys[1:])):
            if yb <= y <= ya:
                t = (ya - y) / (ya - yb)
                return a[2] + (b[2] - a[2]) * t, ra + (rb - ra) * t
        return pts[-1][2], jr[-1]
    # heterodont teeth: upper row from the skull margin (mid-depth) hanging over the jaw,
    # lower row standing on the jaw rim; front fangs, then small multi-cusped teeth
    n = 12
    for i in range(n):
        y = -0.297 + i * 0.0052
        z, hw, hh = row_at(y)
        zj, rj = jaw_at(y)
        for sx in (1, -1):
            # upper
            b = Vector((sx * hw * 0.78, y, z - hh * 0.38))
            if i < 2:
                crisp.append((kit.cone(b, b + Vector((sx * 0.0015, -0.003, -0.013)), 0.0024, sides=5), TOOTH))
            elif i > 2:
                crisp.append((cusped_tooth(b, -1.0, 0.0045, 0.0050, cusps=3 if i % 2 else 5), TOOTH))
            # lower
            b = Vector((sx * max(rj * 1.0, 0.003), y + 0.0026, zj + rj * 0.2))
            if i == 1:
                crisp.append((kit.cone(b, b + Vector((sx * 0.0015, -0.003, 0.013)), 0.0024, sides=5), TOOTH))
            elif i > 2 and y < -0.24:
                crisp.append((cusped_tooth(b, 1.0, 0.0040, 0.0048, cusps=3 if i % 2 else 5), TOOTH))
    return [(jaw, (0.5,) * 3)], crisp


# membrane wing: wrist the most forward point, long wing finger swept back to a pointed tip,
# concave trailing edge running in to the ankle (as austriadactylus_cristatus.py); Triassic
# forms have relatively short, broad wings
LEAD = [(0.03, -0.065, 0.01), (0.14, -0.095, 0.012), (0.26, -0.125, 0.012), (0.30, -0.120, 0.01),
        (0.48, -0.072, 0.004), (0.66, 0.0, 0.0), (0.78, 0.07, 0.0), (0.84, 0.115, 0.0)]
TRAIL = [(0.04, 0.085, -0.01), (0.12, 0.135, -0.016), (0.22, 0.118, -0.01), (0.36, 0.072, 0.0),
         (0.52, 0.058, 0.0), (0.67, 0.074, 0.0), (0.79, 0.105, 0.0), (0.842, 0.12, 0.0)]


def wing_col(co, n):
    k = nh.smoothstep(-0.02, 0.08, co.y + 0.12 - abs(co.x) * 0.14)
    c = nh.lerp(MEM_EDGE, MEM, k)
    if n.z < -0.3:
        c = nh.lerp(c, (0.74, 0.64, 0.52), 0.4)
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
        mb.add(cc.membrane(ld, tr, nv=8, thickness=0.008, billow=0.006), wing_col, smooth=False)
        a = Vector((sx * 0.12, 0.135, -0.03))   # foot claws
        for k in (-1, 0, 1):
            crisp.append((kit.cone(a, a + Vector((sx * 0.006 * k, 0.017, -0.005)), 0.0024, sides=4), CLAW))
        w = Vector((sx * 0.26, -0.127, 0.012 + 0.26 * sp.dihedral))   # three hand claws at the wrist
        for k in range(3):
            b = w + Vector((sx * 0.007 * (k - 1), -0.003, 0.0))
            crisp.append((kit.cone(b, b + Vector((sx * 0.003 * (k - 1), -0.015, -0.006)), 0.0026, sides=5), CLAW))
    kit.eyes(mb, sp.eye, sp.eye_r, iris=sp.eye_color)
    for bm, col in crisp:
        mb.add(bm, col, smooth=False)
    return kit.finish(mb, sp.name, pivot="center")


SPEC = fl.Spec(
    name="Eudimorphodon",
    rows=ROWS,
    paint=kit.paint(back=(0.30, 0.24, 0.19), flank=(0.48, 0.38, 0.28), belly=(0.84, 0.76, 0.62),
                    stripe=(0.20, 0.15, 0.11), freq=60.0, y_range=(0.15, 0.6), stripe_amt=0.5),
    wing=[(0.03, -0.08), (0.3, -0.1), (0.3, 0.1)],   # unused (membrane built in build())
    wing_color=wing_col,
    arm=[(x, y, z) for x, y, z in LEAD],
    arm_r=[0.017, 0.012, 0.010, 0.0075, 0.0052, 0.0038, 0.0024, 0.001],
    legs=[(0.03, 0.045, -0.01), (0.08, 0.092, -0.02), (0.12, 0.133, -0.026)], leg_r=[0.013, 0.0085, 0.0052],
    eye=(0.0135, -0.219, 0.041), eye_r=0.0095,
    extras=extras, max_tris=9000, voxel=0.0042,
)

if __name__ == "__main__":
    nh.run(lambda: build(SPEC), "Eudimorphodon", **fl.PREVIEW)
