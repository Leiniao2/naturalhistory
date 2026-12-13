"""
Procedural low-poly Vetulicola cuneata (Chengjiang vetulicolian).

A two-part animal: a large, boxy, wedge-shaped front section built of stiff
cuticular plates (a dorsal and ventral pair meeting along the sides), with a
wide mouth opening at the front and a row of five round gill pouches (openings)
along each side; behind it a narrower, flattened tail of seven segments,
tapering to a pointed tip and bent slightly up. Olive grey plates with darker
seams and gill rims; paler tail bands. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Vetulicola.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

PLATE = (0.58, 0.58, 0.46)
SEAM = (0.30, 0.30, 0.24)
GILL = (0.30, 0.24, 0.20)
GILL_RIM = (0.46, 0.46, 0.36)
TAIL = (0.66, 0.62, 0.48)
TAIL_DARK = (0.44, 0.40, 0.30)
MOUTH = (0.28, 0.20, 0.17)


# Anterior section after Ou et al. 2012 (Commons "Ou et al. 2012 f07", lateral + dorsal
# reconstructions) and the Chengjiang fossil: length 0.56, depth 0.36 (h/l ~0.65),
# width 0.26 (w/l ~0.46): taller than wide, rounded-rectangular side profile, two plate
# pairs meeting at a lateral groove that carries five gill pouches; a pointed
# posterodorsal process; the 7-segment, laterally flattened tail ~0.8x as long.
A0, A1 = -0.50, 0.06
HW, HH = 0.13, 0.18


def _front_section():
    bm = bmesh.new()
    nu, nv = 40, 36
    rows = []
    for i in range(nu + 1):
        t = i / nu
        y = A0 + (A1 - A0) * t
        u = 2 * t - 1                                   # -1 front .. 1 back
        # rounded-rectangle side outline (superellipse in y), blunt front with the mouth
        prof = (1 - abs(u) ** 4.0) ** 0.25
        prof = max(prof, 0.0)
        w = HW * prof * (0.5 + 0.5 * math.sqrt(max(0.0, 1 - u * u))) * (1.0 - 0.04 * u)
        h = HH * prof * (1.0 - 0.06 * u)
        zc = 0.012 * u
        ring = []
        for k in range(nv):
            a = k / nv * math.tau
            c, sn = math.cos(a), math.sin(a)
            e = 2.6                                     # superellipse: full sides, never square
            x = w * math.copysign(abs(c) ** (2 / e), c)
            z = h * math.copysign(abs(sn) ** (2 / e), sn)
            # lateral groove between dorsal and ventral plates; dorsal + ventral midline seams
            g = math.exp(-(sn / 0.09) ** 2)
            x *= 1 - 0.07 * g
            m = math.exp(-(c / 0.07) ** 2)
            z *= 1 - 0.035 * m
            ring.append(bm.verts.new((x, y, z + zc)))
        rows.append(ring)
    for a, b in zip(rows, rows[1:]):
        for k in range(nv):
            q = (k + 1) % nv
            bm.faces.new([a[k], a[q], b[q], b[k]])
    for ring, rev in ((rows[0], True), (rows[-1], False)):
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
        for k in range(nv):
            q = (k + 1) % nv
            f = [ring[k], ring[q], c]
            bm.faces.new(list(reversed(f)) if rev else f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    mb = nh.MeshBuilder()

    def plate_col(co, n):
        c = nh.lerp(PLATE, nh.lerp(PLATE, (0.70, 0.70, 0.58), 0.6), nh.smoothstep(0.2, 0.9, n.z))
        sx = abs(co.x) / HW
        if abs(co.z) < 0.018 and sx > 0.6:
            c = nh.lerp(c, SEAM, 0.8)                   # lateral groove
        if abs(co.x) < 0.01:
            c = nh.lerp(c, SEAM, 0.6)                   # mid seams
        return c

    mb.add(_front_section(), plate_col)
    # wide oval mouth at the front, with a raised rim
    mo = nh.tube([(0, A0 + 0.03, 0.0), (0, A0 - 0.012, 0.0)], [0.075, 0.07], sides=20, scale_xy=(1.0, 0.7))
    mb.add(mo, GILL_RIM)
    mb.add(nh.tube([(0, A0 - 0.004, 0.0), (0, A0 - 0.016, 0.0)], [0.055, 0.05], sides=20, scale_xy=(1.0, 0.7)), MOUTH)
    # five gill pouches along each lateral groove: round rimmed pores
    for k in range(5):
        t = 0.24 + k * 0.13
        y = A0 + (A1 - A0) * t
        u = 2 * t - 1
        w = HW * (1 - abs(u) ** 4.0) ** 0.25 * (0.5 + 0.5 * math.sqrt(1 - u * u)) * (1.0 - 0.04 * u) * 0.93
        for sd in (-1, 1):
            mb.add(nh.tube([(sd * (w - 0.012), y, 0.004), (sd * (w + 0.008), y, 0.004)], [0.026, 0.022],
                           sides=12, scale_xy=(1.0, 0.8)), GILL_RIM)
            mb.add(nh.tube([(sd * (w + 0.004), y, 0.004), (sd * (w + 0.0095), y, 0.004)], [0.016, 0.014],
                           sides=12, scale_xy=(1.0, 0.8)), GILL)
    # pointed posterodorsal process
    base = Vector((0, A1 - 0.06, HH * 0.85))
    mb.add(nh.tube([base, base + Vector((0, 0.05, 0.04)), base + Vector((0, 0.09, 0.075))],
                   [0.045, 0.022, 0.0], sides=10, scale_xy=(0.5, 1.0)), PLATE)
    # tail: 7 laterally flattened segments, attached high at the rear, tipped up a little,
    # deepest in its middle and ending in a rounded lobe
    pts, radii = [], []
    n = 7 * 4
    y0, L = A1 - 0.04, 0.46
    for i in range(n + 1):
        t = i / n
        y = y0 + L * t
        pts.append((0, y, 0.07 + 0.10 * t * t))
        r = 0.065 * (0.75 + 0.5 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.7)
        if t > 0.9:
            r *= math.sqrt(max(0.0, 1 - ((t - 0.9) / 0.1) ** 2))
        if i % 4 == 0 and 0 < i < n:
            r *= 0.82
        radii.append(r)
    radii[-1] = 0.0
    mb.add(nh.tube(pts, radii, sides=14, scale_xy=(0.42, 1.0)),
           ec.banded(TAIL, TAIL_DARK, TAIL, y0, L / 7, amount=0.7))
    return ec.centre(mb.to_object("Vetulicola", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Vetulicola")
