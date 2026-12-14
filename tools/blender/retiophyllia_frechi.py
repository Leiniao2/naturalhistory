"""
Procedural Retiophyllia frechi (Late Triassic reef-building stony coral) for map colonies.

One of the first modern-type (scleractinian) reef corals, common in the Late Triassic reefs
of the Northern Calcareous Alps, about 210 million years ago: a bushy, "phaceloid" colony of
separate, finger-thick tubes that branch again and again and grow upward side by side, each
tube ending in a cup with a star of radiating septa where one polyp sat. Fixed, pivot on the
ground (base of the colony at z = 0).

Output: Assets/Resources/Models/Species/Retiophyllia.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402

TUBE = (0.80, 0.72, 0.56)
TUBE_DARK = (0.54, 0.45, 0.32)
RIM = (0.93, 0.88, 0.74)
CUP = (0.34, 0.25, 0.17)
TISSUE = (0.50, 0.36, 0.22)      # living tissue in the cup (zooxanthellate, brown; inferred)
ORAL = (0.52, 0.66, 0.36)        # greenish oral disc (as in living phaceloid Caulastraea; inferred)
ROCK = (0.56, 0.50, 0.40)
SEED = 5
RIBS = 6                         # costae: ridges running down each corallite wall


def frames(pts):
    """Parallel-transport frames (side, other) along a polyline."""
    out = []
    t0 = (pts[1] - pts[0]).normalized()
    side = t0.cross(Vector((0.0, 0.0, 1.0)) if abs(t0.z) < 0.9 else Vector((1.0, 0.0, 0.0))).normalized()
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = (side - t * side.dot(t)).normalized()
        out.append((side.copy(), t.cross(side).normalized()))
    return out


def ribbed_tube(pts, radii, ribs=RIBS):
    """Open tube whose wall carries `ribs` rounded costae (star-shaped cross-section)."""
    import bmesh
    bm = bmesh.new()
    n = ribs * 2
    rings = []
    for p, (sd, ot), r in zip(pts, frames(pts), radii):
        ring = []
        for k in range(n):
            a = k / n * math.tau
            rr = r * (1.0 + (0.07 if k % 2 == 0 else -0.03))
            ring.append(bm.verts.new(p + (sd * math.cos(a) + ot * math.sin(a)) * rr))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new([r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def tube_col(co, n):
    # faint growth bands (rejuvenation rings) and a darker, older base
    ring = 0.5 + 0.5 * math.sin(co.z * 120.0 + noise.noise(co * 20.0) * 2.0)
    c = nh.lerp(TUBE, TUBE_DARK, 0.30 * nh.smoothstep(0.75, 1.0, ring))
    return nh.lerp(c, TUBE_DARK, 0.55 * nh.smoothstep(0.18, 0.02, co.z))


def calyx(mb, p, d, r):
    """Open, slightly flared cup: rim collar, shallow tissue-lined well, 12 radiating septa
    (alternating long and short) and a small central columella / oral disc."""
    side, other = frames([p - d, p])[1]
    rim = r * 1.22
    mb.add(nh.tube([p - d * 0.016, p], [r * 1.04, rim], sides=12, cap_start=False, cap_end=False), tube_col)
    mb.add(nh.tube([p - d * 0.001, p + d * 0.004], [rim, rim * 0.96], sides=14, cap_start=False, cap_end=False), RIM)
    floor = p - d * 0.008
    mb.add(nh.tube([floor, floor + d * 0.002], [rim * 0.95, rim * 0.9], sides=12, cap_start=False), TISSUE)
    for k in range(12):
        a = k / 12 * math.tau
        v = side * math.cos(a) + other * math.sin(a)
        inner = 0.22 if k % 2 == 0 else 0.55
        mb.add(nh.tube([floor + d * 0.002 + v * rim * inner, p + d * 0.003 + v * rim * 0.97],
                       [0.0026, 0.0018], sides=3, cap_start=False, cap_end=False), RIM, smooth=False)
    mb.add(nh.tube([floor, floor + d * 0.004, floor + d * 0.006], [rim * 0.22, rim * 0.16, 0.0], sides=6, cap_start=False), ORAL)


def grow(mb, rng, p, d, length, r, depth, tips):
    """One corallite segment, then dichotomous budding; daughters splay a little, then turn
    upward again so the branches grow side by side (phaceloid bush)."""
    steps = 2
    pts, d = [p - d * r * 0.6], d.normalized()
    pts.append(p.copy())
    for i in range(steps):
        d = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * 0.05 + Vector((0, 0, 0.45))).normalized()
        p = p + d * (length / steps)
        pts.append(p.copy())
    rads = [r * (1.0 + 0.04 * i / len(pts)) for i in range(len(pts))]
    mb.add(ribbed_tube(pts, rads), tube_col)
    if depth == 0 or rng.random() < 0.10:
        tips.append((p, d, rads[-1]))
        return
    a = rng.uniform(0, math.tau)
    perp = Vector((math.cos(a), math.sin(a), 0.0))
    for sg in (1, -1):
        grow(mb, rng, p, (d + perp * sg * 0.55).normalized(), length * rng.uniform(0.75, 0.95),
             r * 0.97, depth - 1, tips)


def rock_deform(n):
    return 1.0 + 0.10 * noise.noise(n * 2.5) + 0.04 * noise.noise(n * 7.0)


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    # low mound of reef limestone the colony is cemented to
    mb.add(nh.ellipsoid((0, 0, -0.01), (0.26, 0.25, 0.07), subdivisions=3, deform=rock_deform),
           lambda co, n: nh.lerp(ROCK, TUBE_DARK, 0.4 + 0.4 * noise.noise(co * 12.0)))
    tips = []
    # broad bouquet: ~13 founder corallites fanning out from the base, each forking twice
    for i in range(13):
        a = i / 13 * math.tau + rng.uniform(-0.25, 0.25)
        r0 = rng.uniform(0.02, 0.16)
        start = Vector((math.cos(a) * r0, math.sin(a) * r0, 0.035))
        lean = 0.35 + r0 * 3.0
        d = Vector((math.cos(a) * lean, math.sin(a) * lean, 1.0))
        grow(mb, rng, start, d, rng.uniform(0.15, 0.19), 0.021, 2, tips)
    for p, d, r in tips:
        calyx(mb, p, d, r)
    obj = mb.to_object("Retiophyllia", roughness=0.7)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Retiophyllia", background=(0.05, 0.16, 0.20), ground=(0.70, 0.66, 0.54),
           views=((30, 25), (0, 75), (-90, 6)))
