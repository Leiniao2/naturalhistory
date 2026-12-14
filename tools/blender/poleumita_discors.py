"""
Procedural Poleumita discors (mid-Silurian euomphalid sea snail from the Wenlock reefs
of Dudley, England, and Gotland, Sweden, a few centimetres across) for map colonies
(Swim style on the map).

A thick, low, almost disc-shaped shell: a nearly flat spire of three and a half angular
whorls, each with a strong keel round its shoulder studded with blunt nodes, fine spiral
cords and growth lines, a wide open umbilicus underneath, and a large angular aperture.
The animal creeps out of it on a broad foot with two head tentacles. Cream shell with
red-brown spiral bands; grey-orange foot. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/poleumita_discors.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PoleumitaDiscors.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

NAME = "PoleumitaDiscors"
SHELL = (0.86, 0.78, 0.62)
CORD = (0.64, 0.52, 0.38)
BAND = (0.58, 0.28, 0.16)
NODE = (0.94, 0.88, 0.74)
FOOT = (0.66, 0.54, 0.46)
FOOT_DARK = (0.46, 0.36, 0.30)

TURNS, W, SPIRE, SECTION, SIDES, STEPS = 4.5, 1.72, 0.10, 0.50, 22, 48
KEEL_A = 0.95          # angle of the shoulder keel on the whorl section (0 = outward, pi/2 = up)
NODES = 15             # blunt knobs per turn along the shoulder keel
RIBS = 34              # growth ribs per turn on the upper surface


def section_r(a, th):
    d = math.atan2(math.sin(a - KEEL_A), math.cos(a - KEEL_A))
    knob = 0.55 + 0.45 * max(0.0, math.cos(th * NODES)) ** 2
    keel = 0.24 * knob * math.exp(-(d / 0.30) ** 2)
    base = 0.10 * math.exp(-((math.atan2(math.sin(a + 0.7), math.cos(a + 0.7))) / 0.35) ** 2)   # basal angulation
    flat_top = -0.16 * math.exp(-((math.atan2(math.sin(a - 1.9), math.cos(a - 1.9))) / 0.5) ** 2)
    rib = 0.035 * max(0.0, math.sin(a)) * (0.5 + 0.5 * math.cos(th * RIBS)) ** 3
    return 1.0 + keel + base + flat_top + rib


def build():
    mb = nh.MeshBuilder()
    n = int(TURNS * STEPS)
    r_end = 0.3
    rings, cols, cens = [], [], []
    for i in range(n + 1):
        th = i / STEPS * math.tau
        R = r_end * W ** ((i - n) / STEPS)
        c = Vector((R * math.cos(th), R * math.sin(th), -SPIRE * R))
        rt = R * SECTION
        out = Vector((math.cos(th), math.sin(th), 0))
        up = Vector((0, 0, 1))
        ring, rc = [], []
        for j in range(SIDES):
            a = j / SIDES * math.tau
            p = c + (out * math.cos(a) + up * math.sin(a)) * rt * section_r(a, th)
            ring.append(p)
            s = 0.5 + 0.5 * math.cos(a * 9)
            col = nh.lerp(SHELL, CORD, 0.5 * nh.smoothstep(0.7, 1.0, s))
            if abs(math.sin(a) - 0.25) < 0.15 or abs(a - 2.2) < 0.15:
                col = nh.lerp(col, BAND, 0.7)
            if abs(a - KEEL_A) < 0.25 and math.cos(th * NODES) > 0.6:
                col = nh.lerp(col, NODE, 0.6)
            g = 0.5 + 0.5 * math.sin(th * RIBS)
            rc.append(tuple(x * (0.90 + 0.10 * g) for x in col))
        rings.append(ring)
        cols.append(rc)
        cens.append(c)
    # thickened aperture lip, then a recessed dark interior
    ap = cens[-1]
    tang = (cens[-1] - cens[-2]).normalized()
    lip = [ap + (p - ap) * 1.025 + tang * (0.006 + 0.35 * (p.z - ap.z)) for p in rings[-1]]   # prosocline lip
    inner = [ap + (p - ap) * 0.80 for p in rings[-1]]
    rings += [lip, inner]
    cols += [[tuple(min(1, x * 1.05) for x in SHELL)] * SIDES, [SHELL] * SIDES]
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]

    def quad(vs, cs):
        f = bm.faces.new(vs)
        for lp, c3 in zip(f.loops, cs):
            lp[cl] = (c3[0], c3[1], c3[2], 1.0)
    for i in range(len(rings) - 1):
        for j in range(SIDES):
            jj = (j + 1) % SIDES
            quad([vr[i][j], vr[i][jj], vr[i + 1][jj], vr[i + 1][j]],
                 [cols[i][j], cols[i][jj], cols[i + 1][jj], cols[i + 1][j]])
    dark = (0.14, 0.10, 0.08)
    hole = bm.verts.new(ap - tang * cens[-1].x * 0 - tang * r_end * SECTION * 0.9)
    for j in range(SIDES):
        jj = (j + 1) % SIDES
        quad([vr[-1][j], vr[-1][jj], hole], [dark, dark, dark])
    apex = bm.verts.new(cens[0])
    for j in range(SIDES):
        jj = (j + 1) % SIDES
        quad([vr[0][jj], vr[0][j], apex], [SHELL] * 3)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, None)
    ap_r = r_end * SECTION
    # broad creeping foot under the aperture, head with two tentacles in front
    fz = ap.z - ap_r * 0.95
    mb.add(nh.ellipsoid((ap.x * 0.6, ap.y - ap_r * 0.9, fz), (ap_r * 1.05, ap_r * 2.0, ap_r * 0.28), 2), FOOT)
    hd = Vector((ap.x * 0.6, ap.y - ap_r * 2.3, fz + ap_r * 0.25))
    mb.add(nh.ellipsoid(tuple(hd), (ap_r * 0.5, ap_r * 0.7, ap_r * 0.30), 2), FOOT)
    for sx in (-1, 1):
        b = hd + Vector((sx * ap_r * 0.3, -ap_r * 0.2, ap_r * 0.15))
        mb.add(nh.tube([b, b + Vector((sx * 0.05, -0.08, 0.09)), b + Vector((sx * 0.08, -0.13, 0.15))], [0.008, 0.006, 0.0025], sides=6), FOOT)
        mb.add(nh.ellipsoid(tuple(b + Vector((sx * 0.012, 0.0, 0.01))), (0.010,) * 3, 1), (0.05, 0.04, 0.04))
    obj = mb.to_object(NAME, roughness=0.5)
    nh.ground_to_zero(obj)
    vs = obj.data.vertices
    xs, ys = [v.co.x for v in vs], [v.co.y for v in vs]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for v in vs:
        v.co.x -= cx
        v.co.y -= cy
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, **ec.VIEWS)
