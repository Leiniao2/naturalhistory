"""
Procedural Ernietta plateauensis (latest Ediacaran, Namibia, ~548 Ma): a sack-shaped animal
half buried in sand. The wall is a quilt of vertical tube-like units side by side, sewn
together along a zigzag seam that runs round the lower body; in life the rounded base sat in
the sand with only the open, slightly flaring rim above the seabed; here only the animal is
modelled (no sand mound), its rounded base resting on the ground. Ochre tubes with
darker seams and a dark interior. Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/ernietta_plateauensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Ernietta.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

TUBE = (0.80, 0.62, 0.38)
SEAM = (0.42, 0.28, 0.16)
INSIDE = (0.22, 0.14, 0.08)
TUBES = 70          # ~70 tubular modules (Wikipedia, after Elliott et al. 2016), 35 per wall
PER = 3             # vertices per module round the body
RX, RY = 0.36, 0.25  # oval cross-section: two walls (+Y / -Y) joined along the long (X) axis
# (scale, z) profile: a U/V-shaped sack widening up to a flaring frill like an upturned bell
PROF = [(0.04, 0.0), (0.34, 0.02), (0.56, 0.07), (0.71, 0.15), (0.80, 0.26), (0.85, 0.38),
        (0.86, 0.50), (0.87, 0.62), (0.91, 0.73), (0.98, 0.83), (1.06, 0.91), (1.15, 0.97), (1.22, 1.0)]


def shape(a, sc, z):
    """Body point for profile station (sc, z) at angle a. Above the sand the two walls open
    outward like a pair of wings (the frill, an 'upturned bell', Gibson et al. 2019) and rise
    higher in their middles than at the seams on the long axis."""
    up = nh.smoothstep(0.55, 1.0, z)
    sy = sc * (1.0 + 0.45 * up)
    zz = z * (1.0 + 0.14 * math.sin(a) ** 2 * up)
    return RX * sc, RY * sy, zz
WALL = 0.035


def module_phase(a):
    """Position (0..1) inside a module at angle a. The two walls are offset by half a module,
    so their tubes alternate along the zigzag median seam at the ends of the long axis."""
    half = TUBES // 2
    if math.sin(a) >= 0:
        u = a / math.pi * half
    else:
        u = (a - math.pi) / math.pi * half + 0.5
    return u % 1.0


def build():
    mb = nh.MeshBuilder()
    bm = bmesh.new()
    seg = TUBES * PER
    rows = []
    for sc, z in PROF:
        ring = []
        for k in range(seg):
            a = (k + 0.5) / seg * math.tau
            ph = module_phase(a)
            # each module is a rounded tube: bulges in its middle, creased at the joins
            bump = 1.0 + 0.035 * math.sin(ph * math.pi) * nh.smoothstep(0.0, 0.12, z)
            rx, ry, zz = shape(a, sc, z)
            ring.append(bm.verts.new((math.cos(a) * rx * bump, math.sin(a) * ry * bump, zz)))
        rows.append(ring)
    # inner wall: the open cup inside the frill, down to a dark floor
    inner = []
    for sc, z in reversed(PROF[6:]):
        ring = []
        for k in range(seg):
            a = (k + 0.5) / seg * math.tau
            rx, ry, zz = shape(a, sc, z)
            ring.append(bm.verts.new((math.cos(a) * (rx - WALL), math.sin(a) * (ry - WALL), zz - 0.015)))
        inner.append(ring)
    allrows = rows + inner
    for a, b in zip(allrows, allrows[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(inner[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        a = math.atan2(co.y, co.x) % math.tau
        ph = module_phase(a)
        join = 1.0 - nh.smoothstep(0.0, 0.22, min(ph, 1.0 - ph))
        # the median seam runs along the base and up both ends of the long axis
        seam = math.exp(-(min(abs(math.sin(a)), 1.0) / 0.05) ** 2)
        c = nh.lerp(TUBE, SEAM, max(join * 0.45, seam * 0.8))
        c = nh.lerp(c, nh.lerp(TUBE, (0.92, 0.78, 0.56), 0.6), nh.smoothstep(0.85, 1.0, co.z) * 0.5)
        # the sack lived buried in sand up to about the frill: stain the lower body sandy-grey
        c = nh.lerp(c, (0.62, 0.56, 0.46), (1.0 - nh.smoothstep(0.40, 0.62, co.z)) * 0.45)
        ex = (co.x / RX) ** 2 + (co.y / RY) ** 2
        if co.z > 0.45 and n.z > 0.3 and ex < 0.70:
            c = INSIDE
        return c
    mb.add(bm, col)
    return ec.ground(mb.to_object("Ernietta", roughness=0.7))


if __name__ == "__main__":
    ec.export(build, "Ernietta", fixed=True)
