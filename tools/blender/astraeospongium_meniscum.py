"""
Procedural Astraeospongium meniscum (a Silurian calcareous sponge, about 5-10 cm across,
common in the Silurian of Tennessee and also found in Europe) for map colonies (Fixed).

A thick, saucer- or meniscus-shaped sponge lying on the sea floor, its skeleton built
of large calcite spicules shaped like six-rayed stars (with a seventh and eighth ray
sticking up and down), packed loosely together so the star shapes cover the whole
surface. Water was drawn in through its pores and filtered for food. Two saucers
(no mud modelled), cream-grey with darker stars.
Fixed style: pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/astraeospongium_meniscum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AstraeospongiumMeniscum.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

NAME = "AstraeospongiumMeniscum"
# Shape after Roemer 1860 pl. II (top, side and oblique views) and Rigby et al. / Digital Atlas
# PRI 76744: a thick-walled bowl or saucer, flat-bottomed and rounded below, with a slightly
# flared, rounded rim and a shallow concave top; height ~0.3 of the diameter. The whole
# surface, inside and out, is a felt of small pale six-rayed star spicules (octactines) on a
# slightly darker matrix.
SPONGE = (0.70, 0.62, 0.47)
SPONGE_DARK = (0.52, 0.45, 0.33)
STAR = (0.90, 0.86, 0.74)
STAR_SHADE = (0.76, 0.71, 0.58)


def bowl_profile(R, H):
    """(r, z) points of the half-section: outer wall from the base centre up to the rim,
    round the rim, then the inner (top) surface back to the centre."""
    pts = []
    n_out = 14
    for i in range(n_out + 1):
        t = i / n_out
        r = R * 0.96 * t
        pts.append((r, H * 0.88 * t ** 2.3))
    rr, zr = R * 0.93, H * 0.92          # rim roll centre
    rad = H * 0.10
    for k in range(1, 7):
        a = -0.6 + (math.pi + 0.6) * k / 7
        pts.append((rr + rad * math.cos(a) * 0.9, zr + rad * math.sin(a)))
    n_in = 12
    for i in range(n_in + 1):
        t = 1.0 - i / n_in
        r = R * 0.86 * t
        pts.append((r, H * (0.42 + 0.48 * t ** 1.8)))
    return pts


def revolve(pts, na, wob, seed):
    bm = bmesh.new()
    rings = []
    for (r, z) in pts:
        ring = []
        for j in range(na):
            a = j / na * math.tau
            w = 1.0 + wob * math.sin(a * 3 + seed) + 0.5 * wob * math.sin(a * 5 + 2 * seed)
            ring.append(bm.verts.new((r * w * math.cos(a), r * w * math.sin(a), z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(na):
            jj = (j + 1) % na
            bm.faces.new([rings[i][j], rings[i][jj], rings[i + 1][jj], rings[i + 1][j]])
    # winding already faces outward (around x along-profile); no recalc, the poles confuse it
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return bm


def star(mb, c, n, L, rot):
    """Flat six-rayed star spicule lying on the surface (12-tri fan, slightly domed)."""
    n = n.normalized()
    t = n.cross(Vector((0.0, 0.0, 1.0)) if abs(n.z) < 0.9 else Vector((1.0, 0.0, 0.0))).normalized()
    b = n.cross(t)
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    ctr = bm.verts.new(c + n * L * 0.22)
    ring = []
    for k in range(12):
        a = rot + k * math.pi / 6
        rr = L if k % 2 == 0 else L * 0.30
        ring.append(bm.verts.new(c + (t * math.cos(a) + b * math.sin(a)) * rr + n * L * 0.02))
    for k in range(12):
        f = bm.faces.new([ctr, ring[k], ring[(k + 1) % 12]])
        for l in f.loops:
            cc = STAR if l.vert is ctr else STAR_SHADE
            l[col] = (cc[0], cc[1], cc[2], 1.0)
    mb.add(bm, None, smooth=False)


def build():
    mb = nh.MeshBuilder()
    rnd = random.Random(2)
    for x, y, R, tilt in ((-0.18, -0.10, 0.48, 5), (0.50, 0.40, 0.31, -9)):
        H = R * 0.62                     # height ~0.31 of the diameter
        m = Matrix.Translation(Vector((x, y, 0.0))) @ Matrix.Rotation(math.radians(tilt), 4, "X")
        seed = rnd.random() * 6
        pts = bowl_profile(R, H)
        bm = revolve(pts, 48, 0.035, seed)
        nh.transform(bm, m)

        def paint(co, n):
            g = 0.5 + 0.5 * math.sin(co.x * 97.0 + 1.3 * math.sin(co.y * 71.0)) * math.sin(co.y * 89.0)
            return nh.lerp(SPONGE, SPONGE_DARK, 0.25 * g + 0.12 * nh.smoothstep(0.0, -0.8, n.z))
        mb.add(bm, paint)
        # star spicules: dense jittered lattice over the inner (top) surface and the outer wall
        m3 = m.to_3x3()

        def surf(r, a, inner):
            w = 1.0 + 0.035 * math.sin(a * 3 + seed) + 0.0175 * math.sin(a * 5 + 2 * seed)
            if inner:
                z = H * (0.42 + 0.48 * (r / (R * 0.86)) ** 1.8)
                dz = H * 0.48 * 1.8 * (r / (R * 0.86)) ** 0.8 / (R * 0.86)
                nn = Vector((-dz * math.cos(a), -dz * math.sin(a), 1.0))
            else:
                tt = r / (R * 0.96)
                z = H * 0.88 * tt ** 2.3
                dz = H * 0.88 * 2.3 * tt ** 1.3 / (R * 0.96)
                nn = Vector((dz * math.cos(a), dz * math.sin(a), -1.0))
            p = Vector((r * w * math.cos(a), r * w * math.sin(a), z))
            return m @ p, m3 @ nn
        L = R * 0.10
        cell = L * 1.5
        for inner in (True, False):
            rmax = R * (0.84 if inner else 0.95)
            rmin = 0.0 if inner else R * 0.45
            nrow = int(rmax / (cell * 0.866)) + 1
            for row in range(-nrow, nrow + 1):
                for col_ in range(-nrow - 1, nrow + 2):
                    px = (col_ + 0.5 * (row % 2)) * cell + rnd.uniform(-0.25, 0.25) * cell
                    py = row * cell * 0.866 + rnd.uniform(-0.25, 0.25) * cell
                    r = math.hypot(px, py)
                    if r > rmax or r < rmin:
                        continue
                    # outer wall is steep near the rim: thin the lattice where it is foreshortened
                    a = math.atan2(py, px)
                    c, nn = surf(r, a, inner)
                    star(mb, c, nn, L * rnd.uniform(0.8, 1.15), rnd.uniform(0, math.pi / 3))
    obj = mb.to_object(NAME, roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, **ec.VIEWS)
