"""
Procedural Retiolites geinitzianus (Silurian retiolitid graptolite) for map colonies
(Drift style).

A planktonic graptolite colony that reduced its own skeleton to a delicate, open
latticework of rods instead of a solid-walled tube: a handful of longitudinal ribs
braced by periodic cross-hoops, carried by a fine thread (nema) from a small conical
sicula at one end, with a row of small simple cups (thecae) along one side, each housing
a tiny filter-feeding zooid. Amber-brown, translucent-looking organic skeleton. Pivot at
the colony centre.

Output: Assets/Resources/Models/Species/RetiolitesGeinitzianus.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

NAME = "RetiolitesGeinitzianus"
AMBER = (0.78, 0.54, 0.24)
AMBER_PALE = (0.94, 0.78, 0.48)
AMBER_DARK = (0.40, 0.22, 0.08)
THREAD = (0.90, 0.82, 0.64)

LEN = 1.3
RIBS = 6
HOOPS = 11
THECAE = 18
BEND = 0.035


def axis(t):
    x = -LEN / 2 + LEN * t
    z = BEND * (1 - (2 * t - 1) ** 2)
    dz = BEND * (-4 * (2 * t - 1)) / LEN
    tan = Vector((1.0, 0.0, dz)).normalized()
    down = Vector((tan.z, 0.0, -tan.x))
    return Vector((x, 0.0, z)), tan, down


def radius(t):
    return 0.02 + 0.028 * t


def ring_frame(t):
    p, tan, down = axis(t)
    side = tan.cross(down).normalized()
    return p, side, down


def build():
    mb = nh.MeshBuilder()
    nseg = 40
    # longitudinal ribs: thin rods following the taper, evenly spaced round the circumference
    for k in range(RIBS):
        a = k / RIBS * math.tau
        pts = []
        for i in range(nseg + 1):
            t = i / nseg
            p, side, down = ring_frame(t)
            r = radius(t)
            pts.append(p + side * math.cos(a) * r + down * math.sin(a) * r)
        mb.add(nh.tube(pts, [0.006] * (nseg + 1), sides=5), AMBER)
    # periodic cross-hoops bracing the ribs (thin rings, not solid discs)
    for h in range(HOOPS + 1):
        t = h / HOOPS
        p, side, down = ring_frame(t)
        r = radius(t)
        hoop = []
        for j in range(24):
            a = j / 24 * math.tau
            hoop.append(p + side * math.cos(a) * r + down * math.sin(a) * r)
        hoop.append(hoop[0])
        mb.add(nh.tube(hoop, [0.0045] * len(hoop), sides=4, cap_start=False, cap_end=False), AMBER_PALE)
    # sicula at the proximal end and the nema thread running on beyond it
    p0, tan0, down0 = axis(0.0)
    mb.add(nh.tube([p0 + tan0 * 0.015, p0 - tan0 * 0.04 + down0 * 0.02, p0 - tan0 * 0.08 + down0 * 0.06],
                   [0.012, 0.02, 0.026], sides=8), AMBER_DARK)
    p1, tan1, _ = axis(1.0)
    mb.add(nh.tube([p1, p1 + tan1 * 0.12 + Vector((0, 0, 0.025)), p1 + tan1 * 0.28 + Vector((0, 0, 0.015))],
                   [0.005, 0.004, 0.0], sides=4, cap_start=False), THREAD)
    # small, simple cups (thecae) along the lower side
    for k in range(THECAE):
        t = (k + 0.6) / (THECAE + 0.3)
        base, side, down = ring_frame(t)
        r = radius(t)
        root = base + down * r * 0.9
        tip = root + down * 0.03 + Vector((0, 0.012, 0))
        mb.add(nh.tube([root, root.lerp(tip, 0.5), tip], [0.016, 0.014, 0.0], sides=7, cap_start=False), AMBER_PALE)
    obj = mb.to_object(NAME, roughness=0.3)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 25), (0, 85), (90, 5)))
