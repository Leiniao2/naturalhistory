"""
Procedural Helicoprion bessonovi (Early Permian eugeneodont, ~5-6 m) for map colonies, swimming.

The "buzz-saw" fish, a cartilaginous relative of ratfishes: a long, shark-like body with a
pointed snout, a tall triangular dorsal fin, broad pectoral fins and a big crescent tail,
and its famous tooth-whorl - a coiled spiral of well over a hundred serrated teeth set in
the middle of the lower jaw, new teeth added at the tip of the coil while the old ones
rolled inward. Here the visible outer turn of the whorl fills the front of the lower jaw,
its teeth sticking up from the jaw line. Dark slate-grey above, pale below.
Uses the loft/fuse helpers of nh_per_tetra. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/helicoprion_bessonovi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Helicoprion.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402
from mathutils import Vector as V, noise  # noqa: E402

NAME = "Helicoprion"
BACK = (0.20, 0.23, 0.26)
FLANK = (0.36, 0.40, 0.44)
BELLY = (0.84, 0.84, 0.80)
FIN = (0.18, 0.20, 0.23)
TOOTH = (0.92, 0.88, 0.76)
WHORL = (0.70, 0.64, 0.54)

BODY = [  # y, z, half width, half height: fusiform, deeper than wide
    (-0.92, -0.01, 0.0, 0.0),
    (-0.88, -0.01, 0.040, 0.040),
    (-0.78, -0.005, 0.085, 0.092),
    (-0.60, 0.0, 0.130, 0.158),
    (-0.35, 0.0, 0.150, 0.188),
    (-0.05, 0.0, 0.140, 0.170),
    (0.25, 0.0, 0.098, 0.118),
    (0.50, 0.0, 0.052, 0.066),
    (0.68, 0.0, 0.028, 0.040),
    (0.78, 0.0, 0.020, 0.030),
]
JAW = [(-0.52, -0.09, 0.10, 0.05), (-0.64, -0.13, 0.075, 0.038), (-0.76, -0.15, 0.045, 0.03),
       (-0.82, -0.155, 0.02, 0.018), (-0.835, -0.155, 0.0, 0.0)]  # lower jaw, mouth slightly open
GILLS = [-0.61 + 0.04 * k for k in range(5)]


def paint(co, n):
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.55, -0.05, n.z))
    c = nh.lerp(c, BACK, nh.smoothstep(0.05, 0.7, n.z))
    # pale spots over the back and upper flanks (inferred, after the Wikipedia restoration)
    if co.y > -0.80 and abs(co.x) < 0.2:
        v = noise.cell(co * 34.0)
        c = nh.lerp(c, (0.62, 0.66, 0.70), 0.45 * nh.smoothstep(0.90, 0.96, v) * nh.smoothstep(-0.1, 0.4, n.z))
    k = 1.0 + 0.06 * noise.noise(co * 18.0)
    return tuple(min(1.0, x * k) for x in c)


def foil(rows, chord_pts=14):
    """A fin with an aerofoil cross-section: rows (leading edge, trailing edge, thickness) from
    root to tip. Thick rounded leading edge, thin trailing edge; the outline comes from the rows."""
    import bmesh
    bm = bmesh.new()
    us = [0.5 - 0.5 * math.cos(math.pi * i / (chord_pts - 1)) for i in range(chord_pts)]

    def half(u):  # NACA 4-digit thickness shape, max 0.5 at u ~ 0.3
        return 2.5 * (0.2969 * math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4)
    rings = []
    for i, (le, te, th) in enumerate(rows):
        le, te = V(le), V(te)
        j0, j1 = max(i - 1, 0), min(i + 1, len(rows) - 1)
        span = (V(rows[j1][0]) + V(rows[j1][1]) - V(rows[j0][0]) - V(rows[j0][1])).normalized()
        nrm = (te - le).cross(span).normalized()
        ring = []
        for u in us[::-1]:
            ring.append(bm.verts.new(le.lerp(te, u) + nrm * th * half(u)))
        for u in us[1:-1]:
            ring.append(bm.verts.new(le.lerp(te, u) - nrm * th * half(u)))
        rings.append(ring)
    n = len(rings[0])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new([ra[k], ra[(k + 1) % n], rb[(k + 1) % n], rb[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def fins(b):
    # eugeneodonts: one tall, swept dorsal fin, broad triangular pectorals, a tall homocercal-looking
    # crescent tail with peduncle keels; no pelvic or anal fins (Wikipedia, after caseodontids)
    b.add(foil([((0, -0.37, 0.13), (0, 0.03, 0.12), 0.055), ((0, -0.25, 0.24), (0, 0.00, 0.21), 0.038),
                ((0, -0.13, 0.35), (0, -0.01, 0.31), 0.024), ((0, -0.03, 0.43), (0, 0.01, 0.405), 0.014),
                ((0, 0.02, 0.465), (0, 0.035, 0.455), 0.007)]), FIN)
    for sz in (1, -1):
        b.add(foil([((0, 0.70, 0.0), (0, 0.90, 0.0), 0.045),
                    ((0, 0.81, sz * 0.15), (0, 0.925, sz * 0.11), 0.03),
                    ((0, 0.91, sz * 0.27), (0, 0.985, sz * 0.235), 0.019),
                    ((0, 0.99, sz * 0.365), (0, 1.025, sz * 0.345), 0.011),
                    ((0, 1.035, sz * 0.405), (0, 1.048, sz * 0.40), 0.006)]), FIN)
    for sx in (1, -1):
        b.add(foil([((sx * 0.09, -0.52, -0.07), (sx * 0.09, -0.29, -0.09), 0.045),
                    ((sx * 0.19, -0.43, -0.12), (sx * 0.18, -0.25, -0.14), 0.032),
                    ((sx * 0.28, -0.32, -0.165), (sx * 0.27, -0.21, -0.18), 0.021),
                    ((sx * 0.35, -0.22, -0.20), (sx * 0.345, -0.165, -0.205), 0.012),
                    ((sx * 0.375, -0.165, -0.212), (sx * 0.37, -0.145, -0.214), 0.006)]), FIN)
        # lateral keel along the tail stock
        b.add(pt.oriented((sx * 0.022, 0.68, 0.0), (0.030, 0.15, 0.010)), FLANK)


def whorl(mb):
    """Outer turn of the tooth spiral standing in the front of the lower jaw (midline, YZ plane)."""
    c = V((0.0, -0.74, -0.14))
    n = 26
    for i in range(n):
        t = i / (n - 1)
        a = math.radians(200 - 250 * t)       # from behind/below, over the top, down to the front
        r = 0.030 + 0.035 * t                  # spiral grows toward the front
        p = c + V((0, -math.cos(a) * r, math.sin(a) * r))
        out = V((0, -math.cos(a), math.sin(a)))
        h = 0.016 + 0.020 * t
        mb.add(pt.cone(p - out * 0.004, p + out * h, 0.007 + 0.003 * t, sides=5), TOOTH, smooth=False)
    mb.add(pt.oriented(c, (0.016, 0.05, 0.05)), WHORL)


def build():
    b = nh.MeshBuilder()
    b.add(pt.loft(pt.densify(BODY, 4), sides=24, power=2.0), FLANK)
    b.add(pt.loft(pt.densify(JAW, 3), sides=16, power=2.0), FLANK)
    fused = b.fuse(voxel=0.0075, smooth=4, smooth_factor=0.5)
    fused = pt.decimate(fused, 10000)
    fused_copy = fused.copy()
    mb = nh.MeshBuilder()
    mb.add(fused, paint)
    fins(mb)  # crisp aerofoil fins, roots sunk into the body (voxel fusing saws thin edges)
    surf = pt.Surface(fused_copy)
    for sx in (1, -1):  # a large dark eye set into the side of the head, near the front
        loc, _n = surf.hit((sx * 0.5, -0.74, 0.03), (-sx, 0, 0))
        if loc is not None:
            mb.add(nh.ellipsoid(loc + V((-sx * 0.007, 0, 0)), (0.014, 0.018, 0.016), subdivisions=2),
                   (0.04, 0.04, 0.05))
    for sx in (1, -1):  # five gill slits: thin dark grooves lying on the skin
        for gy in GILLS:
            for gz in (-0.055, -0.025, 0.005):  # three short pieces that follow the curved skin
                loc, n = surf.hit((sx * 0.5, gy, gz), (-sx, 0, 0))
                if loc is not None:
                    mb.add(pt.oriented(loc - n * 0.0008, (0.003, 0.0045, 0.019), segments=8, rings=6),
                           (0.07, 0.08, 0.09))
    whorl(mb)
    obj = mb.to_object(NAME, roughness=0.5)
    corners = [V(c) for c in obj.bound_box]
    centre = sum(corners, V()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.04, 0.10, 0.13), views=((35, 15), (-90, 4), (-60, 5)))
