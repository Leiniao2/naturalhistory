"""
Procedural low-poly Globigerina bulloides, a spinose planktonic foraminifer.

A calcite test of four inflated, near-spherical chambers in the final whorl, each larger than the
last, set round a deep umbilicus in a low trochospiral (a bunch of four balloons of increasing
size, with a few tiny earlier chambers peeping out on the spiral side, +Z). The last and biggest
chamber opens into the umbilicus through one large, high, open arched aperture with a pale lip.
The wall is white-cream and finely pitted with pores. About 130 long, very fine calcite spines
stand out all over the chambers (G. bulloides carries no algal symbionts, so no golden dots). The
older chambers are tinted by amber cytoplasm; the newest one is paler.
Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/globigerina_bulloides.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Globigerina.fbx
About 1.6 units across including the spines (the test itself ~0.75). The test is tipped 50° so
its umbilical side and aperture face front-and-down (-Y), the spiral side up-and-back. Pivot at the centre (Drift).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 4
SPINES = 130
REACH = 0.78            # spine tips end about this far from the centre (the test is ~0.72 across)
TEST_TRIS = 5000
TILT = -50              # deg about X: the umbilical side and its aperture turn front-and-down

# final whorl radii, smallest (oldest) to the last chamber: diameters ~0.6 : 0.7 : 0.82 : 1 as on
# SEM umbilical views (four globular, rapidly enlarging, slightly embracing chambers)
RADII = [0.165, 0.195, 0.23, 0.285]
ZS = [0.06, 0.035, 0.005, -0.03]     # low trochospire: the older chambers sit a little higher
EMBRACE = 0.86                       # neighbour centres sit this fraction of (r1+r2) apart
# tiny chambers of the earlier whorls, peeking out on the spiral side (+Z)
EARLY = [(40, 0.10, 0.17, 0.10), (-30, 0.075, 0.20, 0.08), (-95, 0.05, 0.22, 0.062), (-150, 0.035, 0.23, 0.05)]

WALL = (0.95, 0.93, 0.86)
WALL_DEEP = (0.80, 0.77, 0.67)
PORE = (0.60, 0.56, 0.47)
SUTURE = (0.70, 0.66, 0.55)
CYTO = (0.83, 0.66, 0.42)            # amber-brown cytoplasm showing through the older chambers
APERTURE = (0.22, 0.17, 0.12)
LIP = (0.99, 0.98, 0.94)
SPINE = (0.97, 0.96, 0.91)


def chamber_list():
    """Final whorl solved so neighbours touch (slightly embracing) and the whorl closes round 360°."""
    def steps(k):
        ds = [r * k for r in RADII]
        out = []
        for i in range(4):
            j = (i + 1) % 4
            c = EMBRACE * (RADII[i] + RADII[j])
            cosv = (ds[i] ** 2 + ds[j] ** 2 - c * c) / (2 * ds[i] * ds[j])
            out.append(math.acos(max(-1.0, min(1.0, cosv))))
        return ds, out
    lo, hi = 0.6, 3.0
    for _ in range(60):   # bisection: how far from the axis (x radius) the chambers sit to close the whorl
        k = (lo + hi) / 2
        _ds, st = steps(k)
        if sum(st) > 2 * math.pi:
            lo = k
        else:
            hi = k
    print("whorl: centre distance / radius", round(k, 3))
    ds, st = steps(k)
    out = []
    for ang, d, z, r in EARLY:
        a = math.radians(ang)
        out.append((Vector((math.cos(a) * d, math.sin(a) * d, z)), r))
    a = math.radians(200)
    for i in range(4):
        out.append((Vector((math.cos(a) * ds[i], math.sin(a) * ds[i], ZS[i])), RADII[i]))
        a += st[i]
    return out


def build():
    rng = random.Random(SEED)
    chambers = chamber_list()
    last_c, last_r = chambers[-1]
    whorl = chambers[len(EARLY):]
    # the aperture: a high asymmetric arch on the last chamber, opening into the umbilicus
    umb = Vector((0.0, 0.0, -0.10))
    ap_dir = (umb - last_c).normalized()
    ap_dir = (ap_dir + Vector((0, 0, -0.25))).normalized()
    ap_side = ap_dir.cross(Vector((0, 0, 1))).normalized()
    ap_up = ap_side.cross(ap_dir).normalized()

    mb = nh.MeshBuilder()
    for c, r in chambers:
        mb.add(nh.ellipsoid(tuple(c), (r, r, r * 0.96), subdivisions=4), WALL)
    test = mb.fuse(voxel=0.008, smooth=3, max_tris=TEST_TRIS)

    def arch(co):
        """(inside, lip) 0..1 for the arched aperture on the last chamber."""
        d = co - last_c
        if d.length < 1e-6 or d.normalized().dot(ap_dir) < 0.25:
            return 0.0, 0.0
        u = d.dot(ap_side) / (last_r * 0.62)
        v = (d.dot(ap_up) + last_r * 0.25) / (last_r * 0.80)   # tall arch, its foot at the umbilicus
        if v < 0:
            v *= 1.6
        q = math.sqrt(u * u + v * v)
        return 1.0 - nh.smoothstep(0.75, 1.0, q), 1.0 - nh.smoothstep(1.0, 1.22, q)

    # the opening: the chamber wall inside the arch is set back onto a recessed plane (smooth,
    # dark), with a thin raised lip round it
    floor = last_r * 0.30
    for v in test.verts:
        inside, lip = arch(v.co)
        if lip > 0:
            d = v.co - last_c
            n = d.normalized()
            depth = d.dot(ap_dir)
            v.co += n * last_r * 0.06 * (lip - inside)
            if depth > floor:
                v.co -= ap_dir * (depth - floor) * inside

    def test_col(co, n):
        inside, lip = arch(co)
        dist = sorted(((co - c).length - r, i) for i, (c, r) in enumerate(chambers))
        suture = nh.smoothstep(-0.03, -0.004, dist[1][0]) if len(dist) > 1 else 0.0
        own = dist[0][1]
        # older chambers are full of amber cytoplasm, the newest is thin-walled and paler
        cyto = 0.0 if own == len(chambers) - 1 else (0.55 if own == len(chambers) - 2 else 0.8)
        c = nh.lerp(WALL, CYTO, cyto * 0.85)
        c = nh.lerp(c, WALL_DEEP, nh.smoothstep(0.2, -0.8, n.z) * 0.3)
        pit = noise.noise(co * 42.0)
        c = nh.lerp(c, PORE, nh.smoothstep(0.1, 0.45, pit) * 0.7)
        c = nh.lerp(c, SUTURE, suture * 0.6)
        c = nh.lerp(c, LIP, (lip - inside) * 0.9)
        # the deep open umbilicus between the chambers on the umbilical side
        axial = math.hypot(co.x, co.y)
        c = nh.lerp(c, APERTURE, nh.smoothstep(0.17, 0.08, axial) * nh.smoothstep(0.05, -0.08, co.z) * 0.8)
        return nh.lerp(c, APERTURE, inside)

    out = nh.MeshBuilder()
    out.add(test, test_col)

    # spines: many fine calcite needles standing straight out of the wall all over the test
    weights = [r * r for _c, r in whorl]
    placed = 0
    tries = 0
    centre = Vector((0.0, 0.0, 0.03))
    while placed < SPINES and tries < 20000:
        tries += 1
        c, r = rng.choices(whorl, weights=weights)[0]
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        p = c + d * r * 0.97
        if any((p - c2).length < r2 * 1.0 for c2, r2 in chambers if c2 is not c):
            continue
        if c is last_c and d.dot(ap_dir) > 0.5:
            continue
        radial = (p - centre).normalized()
        out_dir = (d * 0.55 + radial * 0.45).normalized()
        if radial.dot(out_dir) < 0.4:
            continue
        length = REACH * rng.uniform(0.82, 1.0) - (p - centre).length
        if length < 0.2:
            continue
        base = p - out_dir * 0.01
        tip = p + out_dir * length
        out.add(nh.tube([base, base + out_dir * length * 0.45, tip], [0.0055, 0.0038, 0.0], sides=3,
                        cap_start=False), SPINE)
        placed += 1

    nh.transform(out.bm, Matrix.Rotation(math.radians(TILT), 4, "X"))
    obj = out.to_object("Globigerina", roughness=0.55)
    lo = [min(v.co[a] for v in obj.data.vertices) for a in range(3)]
    hi = [max(v.co[a] for v in obj.data.vertices) for a in range(3)]
    for v in obj.data.vertices:
        for a in range(3):
            v.co[a] -= (lo[a] + hi[a]) / 2
    return obj


if __name__ == "__main__":
    nh.run(build, "Globigerina", views=((20, 15), (35, 40), (180, 30)))
