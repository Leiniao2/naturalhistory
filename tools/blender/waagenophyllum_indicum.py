"""
Procedural Waagenophyllum indicum (Permian colonial rugose coral) for map colonies.

A typical reef-building rugose coral of the warm Tethys Ocean: a bushy (phaceloid) colony
of many slender, cylindrical corallites a few millimetres thick that branch and grow
upward side by side, each ending in a cup with radiating septa around a small central
column, from which the polyp spread its tentacles. Cream-tan walls with fine growth
wrinkles, darker cups, a few polyps out (orange-pink). Only the colony is modelled (no mud).
Faces -Y, pivot on the sea floor (Fixed style).

Usage:
  blender --background --python tools/blender/waagenophyllum_indicum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Waagenophyllum.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as oe  # noqa: E402

WALL = (0.80, 0.70, 0.54)
WALL_DARK = (0.52, 0.42, 0.30)
RIM = (0.92, 0.87, 0.74)
CUP = (0.30, 0.22, 0.16)
SEPTUM = (0.86, 0.80, 0.66)
POLYP = (0.90, 0.56, 0.40)
POLYP_TIP = (0.98, 0.84, 0.68)
ROCK = (0.56, 0.52, 0.44)

# Phaceloid (fasciculate) colony: slender cylindrical corallites, 5-7 mm across with ~20 major
# septa, a thin wall with growth wrinkles (rugae), a lonsdaleoid dissepimentarium and an axial
# column; increase lateral, the buds turning up to grow parallel with their parents and
# 1-2 diameters apart (Hill 1981; Fontaine et al.; Slovenian W. indicum: round, separated
# sections). A colony some 30-50 cm across, dome-shaped. Corallites drawn ~2.5x thick here so
# they read at map size (diameter ~1/25 of the colony width).
R = 0.016
SIDES = 8
DOME_R, DOME_H = 0.40, 0.40


def dome(p):
    """Colony surface height over (x, y): the corallites stop here, so the bush is a dome."""
    q = (p.x / DOME_R) ** 2 + (p.y / (DOME_R * 0.92)) ** 2
    return DOME_H * math.sqrt(max(0.0, 1.0 - q)) + 0.03 * noise.noise(p * 6.0)


def frames(pts):
    out = []
    t0 = (pts[1] - pts[0]).normalized()
    side = t0.cross(Vector((0.0, 0.0, 1.0)) if abs(t0.z) < 0.9 else Vector((1.0, 0.0, 0.0))).normalized()
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = (side - t * side.dot(t)).normalized()
        out.append((side.copy(), t.cross(side).normalized()))
    return out


def wall_col(co, n):
    rug = 0.5 + 0.5 * math.sin(co.z * 260.0 + noise.noise(co * 25.0) * 2.0)
    c = nh.lerp(WALL, WALL_DARK, 0.30 * nh.smoothstep(0.6, 1.0, rug) + 0.15 * (0.5 + 0.5 * noise.noise(co * 12)))
    return nh.lerp(c, WALL_DARK, 0.5 * nh.smoothstep(0.12, 0.0, co.z))


def rugose_tube(pts, r):
    """Open tube with growth wrinkles: the radius swells in low rings (rugae) along its length."""
    import bmesh
    bm = bmesh.new()
    rings = []
    for i, (p, (sd, ot)) in enumerate(zip(pts, frames(pts))):
        rr = r * (1.0 + (0.07 if i % 2 else -0.02))
        rings.append([bm.verts.new(p + (sd * math.cos(k / SIDES * math.tau) + ot * math.sin(k / SIDES * math.tau)) * rr)
                      for k in range(SIDES)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(SIDES):
            bm.faces.new([r0[k], r0[(k + 1) % SIDES], r1[(k + 1) % SIDES], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def calice(p, d, r):
    """One mesh: a thin rim, 20 septa as alternating ridges and grooves sloping into a shallow
    cup, and a raised axial column."""
    import bmesh
    sd, ot = frames([p - d, p])[1]
    bm = bmesh.new()
    n = 14

    def ring(rad, depth, alt=0.0):
        out = []
        for k in range(n):
            a = k / n * math.tau
            rr = rad * (1.0 + (alt if k % 2 == 0 else -alt))
            out.append(bm.verts.new(p - d * depth + (sd * math.cos(a) + ot * math.sin(a)) * rr))
        return out
    outer = ring(r * 1.07, 0.0)
    sept = ring(r * 0.55, r * 0.35, alt=0.18)
    inner = ring(r * 0.25, r * 0.45)
    top = bm.verts.new(p - d * r * 0.22)
    for a, b in ((outer, sept), (sept, inner)):
        for k in range(n):
            bm.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
    for k in range(n):
        bm.faces.new([inner[k], inner[(k + 1) % n], top])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.dot(d) < -0.2:
            f.normal_flip()

    def col(co, nn, p=p, r=r):
        q = (co - p)
        q = (q - d * q.dot(d)).length / r
        if q > 0.86:
            return RIM
        if q < 0.32:
            return SEPTUM
        return nh.lerp(CUP, SEPTUM, 0.35)
    return bm, col


def polyp(mb, rng, p, d, r):
    sd, ot = frames([p - d, p])[1]
    for k in range(6):
        a = k / 6 * math.tau + rng.uniform(-0.2, 0.2)
        v = sd * math.cos(a) + ot * math.sin(a)
        base = p + v * r * 0.55 + d * r * 0.05
        tip = base + (v * 0.9 + d).normalized() * r * 1.6
        mb.add(nh.tube([base, base.lerp(tip, 0.5) + d * r * 0.15, tip], [r * 0.16, r * 0.11, 0.0], sides=4),
               lambda co, n, b=base: nh.lerp(POLYP, POLYP_TIP, min(1.0, (co - b).length / (r * 1.8))))


def grow(mb, rng, p, d, length, depth, tips):
    """A corallite: it bends upward to run parallel with its neighbours; lateral buds start a
    little way up, splay out briefly, then also turn upward (phaceloid lateral increase)."""
    pts = [p - d * R * 0.8, p.copy()]
    d = d.normalized()
    step = 0.045
    buds = []
    for i in range(40):
        d = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * 0.04 + Vector((0, 0, 0.16))).normalized()
        p = p + d * step
        pts.append(p.copy())
        top = dome(p) - rng.uniform(0.0, 0.02)
        if p.z >= top or (p.z > 0.06 and top < 0.05):
            break
        if depth > 0 and i >= 1 and p.z < top * 0.7 and rng.random() < 0.35:
            buds.append((p.copy(), d.copy()))
    mb.add(rugose_tube(pts, R), wall_col)
    tips.append((p, d))
    for bp, bd in buds[:2]:
        a = rng.uniform(0, math.tau)
        perp = Vector((math.cos(a), math.sin(a), 0.0))
        grow(mb, rng, bp, (bd + perp * 0.9).normalized(), 0.0, depth - 1, tips)


def build():
    rng = random.Random(11)
    mb = nh.MeshBuilder()
    # low limestone base the colony grew on
    mb.add(nh.ellipsoid((0, 0, -0.02), (0.31, 0.29, 0.05), subdivisions=3,
                        deform=lambda n: 1.0 + 0.10 * noise.noise(n * 2.5) + 0.04 * noise.noise(n * 7.0)),
           lambda co, n: nh.lerp(ROCK, WALL_DARK, 0.35 + 0.35 * noise.noise(co * 12.0)))
    tips = []
    # founders spread over the base; height falls off towards the rim -> a domed bush
    for i in range(44):
        a = rng.uniform(0, math.tau)
        rr = 0.30 * math.sqrt((i + rng.random()) / 44)
        start = Vector((math.cos(a) * rr, math.sin(a) * rr * 0.92, 0.02))
        lean = 0.3 * rr + 4.0 * rr ** 2
        d = Vector((math.cos(a) * lean, math.sin(a) * lean, 1.0))
        h = 0.42 * math.sqrt(max(0.0, 1.0 - (rr / 0.40) ** 2)) * rng.uniform(0.85, 1.05)
        grow(mb, rng, start, d, max(h, 0.10), 1, tips)
    for p, d in tips:
        bm, col = calice(p, d, R)
        mb.add(bm, col, smooth=False)
        if rng.random() < 0.28:
            polyp(mb, rng, p, d, R)
    return oe._finish(mb, "Waagenophyllum", roughness=0.7)


if __name__ == "__main__":
    nh.run(build, "Waagenophyllum", background=(0.05, 0.16, 0.20), ground=(0.62, 0.58, 0.48), views=((30, 25), (10, 70), (-100, 12)))
