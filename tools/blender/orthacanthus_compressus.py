"""
Procedural Orthacanthus compressus (Late Carboniferous coal-swamp lakes and rivers of North
America, a large freshwater xenacanth shark up to about 3 m long) for map colonies (Swim style).

An eel-like shark: a broad, flat head with small eyes and a mouth full of two-pronged teeth,
a long, low, ribbon-like dorsal fin running from mid-back right into the tapering, pointed
tail, broad paddle-shaped pectoral and pelvic fins and, its trademark, a long serrated spine
sticking up and back from the back of the skull. Olive-brown above, pale below. Built with
nh_car_fish (egg-section trunk and aerofoil fins from nh_foil). Faces -Y, pivot at the body centre.

Proportions (dossier tools/dossiers/animals/orthacanthus_compressus.md): trunk depth ~0.15 L
(O. texensis restoration, Orthacanths_of_USA.jpg), head ~0.2 L, broad flat skull (width ~1.5x
depth, AMNH skull mount), dorsal fin from ~0.4 L to the tail tip, pectorals ~0.15 L long.

Usage:
  blender --background --python tools/blender/orthacanthus_compressus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Orthacanthus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SPINE = (0.84, 0.78, 0.62)
FIN = (0.30, 0.27, 0.17)

# local swap: true elliptical trunk sections (slightly fuller belly) for this species only
cf.body = nf.egg_body(egg=-0.05)


def top(sp, y):
    return cf.zmid(sp, y) + cf.interp(sp.height, y)


def bot(sp, y):
    return cf.zmid(sp, y) - cf.interp(sp.height, y)


def ribbon(sp, y0, y1, fh, side=1, th=0.012, n=48, m=7):
    """A long median fin along the back (side=1) or belly (side=-1): lens-shaped sections whose
    root sinks into the body and whose free edge follows fh(y) beyond the body outline."""
    bm = bmesh.new()
    rings = []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        base = top(sp, y) if side > 0 else bot(sp, y)
        h = max(fh(y), 0.0)
        z0 = base - side * 0.012
        z1 = base + side * h
        ring = []
        for k in range(m + 1):
            t = k / m
            z = z0 + (z1 - z0) * t
            half = 0.5 * th * (1.0 - t) ** 0.55 + 0.0008
            ring.append((half, y, z))
        pts = [bm.verts.new(p) for p in ring] + [bm.verts.new((-x, yy, z)) for x, yy, z in reversed(ring[1:-1])]
        rings.append(pts)
    L = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(L):
            j = (k + 1) % L
            bm.faces.new([a[k], a[j], b[j], b[k]])
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
        for k in range(L):
            j = (k + 1) % L
            bm.faces.new([ring[j], ring[k], c] if rev else [ring[k], ring[j], c])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def key(pts):
    return lambda y: cf.interp(pts, y)


FIN_EDGE = (0.62, 0.56, 0.36)


def fin_paint(co, n):
    """Dark fin base fading to a paler, yellowish margin (as on the restorations)."""
    k = 0.88 + 0.24 * (0.5 + 0.5 * noise.noise(co * 55.0))
    y = max(min(co.y, 0.6), -0.6)
    out = max(co.z - top(SPEC, y), bot(SPEC, y) - co.z, 0.0) if abs(co.x) < 0.03 else 0.0
    t = nh.smoothstep(0.012, 0.05, out)
    if abs(co.x) >= 0.03:  # paired fins: paler towards the tip
        t = 0.55 * nh.smoothstep(0.09, 0.2, co.length - 0.0)
    c = nh.lerp(FIN, FIN_EDGE, t)
    return tuple(min(1.0, v * k) for v in c)


def fins(sp, tree):
    out = []
    # long ribbon dorsal from ~0.4 L running into the upper tail lobe, rising towards the rear
    out.append(ribbon(sp, -0.13, 0.605, key([(-0.13, 0.0), (-0.07, 0.03), (0.05, 0.048), (0.30, 0.068),
                                            (0.45, 0.074), (0.55, 0.052), (0.605, 0.0)]), 1, th=0.013))
    # lower tail lobe (diphycercal tail: fin above and below the tapering axis)
    out.append(ribbon(sp, 0.38, 0.605, key([(0.38, 0.0), (0.44, 0.03), (0.52, 0.038), (0.58, 0.022),
                                           (0.605, 0.0)]), -1, th=0.011))
    # two small anal fins (xenacanth hallmark), rounded leaves
    for y0, y1, hh in ((0.20, 0.27, 0.035), (0.29, 0.35, 0.03)):
        out.append(ribbon(sp, y0, y1, key([(y0, 0.0), (y0 + 0.02, hh * 0.9), ((y0 + y1) / 2 + 0.01, hh),
                                           (y1, 0.0)]), -1, th=0.01, n=16))
    for sx in (-1, 1):
        # pectoral: big rounded paddle low behind the gills, swept back, down and out
        root = Vector((sx * 0.07, -0.33, -0.055))
        out.append(nf.foil(root, (0, 1, 0.15), (sx * 0.55, 0.45, -0.70),
                           [(0.0, -0.02, 0.06), (0.04, -0.03, 0.075), (0.09, -0.022, 0.075),
                            (0.14, -0.005, 0.058), (0.17, 0.012, 0.038), (0.185, 0.025, 0.03)],
                           0.022, rows=14, th_min=0.006))
        # pelvic: broad paddle at ~0.55 L (claspers not shown)
        proot = Vector((sx * 0.045, 0.06, -0.06))
        out.append(nf.foil(proot, (0, 1, 0.1), (sx * 0.5, 0.35, -0.80),
                           [(0.0, -0.02, 0.05), (0.03, -0.022, 0.06), (0.07, -0.01, 0.05), (0.10, 0.012, 0.03),
                            (0.11, 0.022, 0.026)],
                           0.018, rows=12, th_min=0.005))
    return [(bm, fin_paint) for bm in out]


def head_spine(sp, tree):
    """The long occipital spine with a row of small barbs along its underside."""
    a = Vector((0, -0.40, top(sp, -0.40) - 0.01))
    b = Vector((0, -0.33, a.z + 0.035))
    c = Vector((0, -0.25, a.z + 0.06))
    out = [(nh.tube([a, b, c], [0.010, 0.0065, 0.0], sides=8), SPINE)]
    for k in range(7):
        t = 0.2 + 0.1 * k
        p = (a.lerp(b, t * 2) if t < 0.5 else b.lerp(c, (t - 0.5) * 2))
        for sx in (-1, 1):
            out.append((nh.tube([p, p + Vector((sx * 0.004, 0.006, -0.008))], [0.0025, 0.0], sides=3), SPINE))
    return out


def mouth(sp, tree):
    """Dark lip groove along the broad, near-terminal gape."""
    out = []
    for sx in (-1, 1):
        pts = []
        for k in range(10):
            y = -0.598 + k * 0.0085
            z = cf.zmid(sp, y) + sp.mouth_z + 0.004 + 0.006 * (k / 9) ** 1.5
            loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, y, z)), Vector((-sx, 0, 0)))
            if loc is not None:
                pts.append(loc + nrm * 0.0005)
        if len(pts) > 2:
            out.append((nh.tube(pts, [0.0028] * (len(pts) - 1) + [0.001], sides=5), (0.12, 0.08, 0.06)))
        # seven fine, slightly curved gill slits (xenacanths: separate slits, no operculum)
        for g in range(7):
            y0 = -0.47 + g * 0.017
            pts = []
            for k in range(6):
                t = k / 5
                y = y0 + 0.008 * math.sin(t * math.pi)
                z = cf.zmid(SPEC, y) + cf.interp(SPEC.height, y) * (0.35 - 0.75 * t)
                loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, y, z)), Vector((-sx, 0, 0)))
                if loc is not None:
                    pts.append(loc + nrm * 0.0004)
            if len(pts) > 2:
                out.append((nh.tube(pts, [0.0008] + [0.0017] * (len(pts) - 2) + [0.0008], sides=4),
                            (0.17, 0.14, 0.09)))
    return out


SPEC = cf.Spec(
    name="Orthacanthus",
    mid=[(-0.6, -0.012), (-0.45, 0.0), (0.3, 0.0), (0.6, 0.008)],
    height=[(-0.6, 0.0), (-0.595, 0.022), (-0.57, 0.040), (-0.50, 0.054), (-0.40, 0.070), (-0.25, 0.088),
            (-0.08, 0.090), (0.10, 0.078), (0.28, 0.056), (0.42, 0.034), (0.53, 0.016), (0.6, 0.0)],
    width=[(-0.6, 0.0), (-0.595, 0.034), (-0.57, 0.064), (-0.50, 0.088), (-0.40, 0.095), (-0.25, 0.086),
           (-0.08, 0.074), (0.10, 0.058), (0.28, 0.038), (0.42, 0.022), (0.53, 0.010), (0.6, 0.0)],
    fins=[],
    back=(0.30, 0.29, 0.19), flank=(0.48, 0.45, 0.31), belly=(0.84, 0.80, 0.66),
    fin_col=(0.28, 0.26, 0.17), pattern="mottle", pattern_col=(0.19, 0.17, 0.10), pattern_scale=0.45,
    eye=(-0.535, 0.026, 0.0115), iris=(0.78, 0.70, 0.30), gills=0,
    teeth=9, tooth_len=0.010, mouth_y=(-0.597, -0.53), mouth_z=-0.022,
    voxel=0.0045, max_tris=9000,
    extra=[fins, head_spine, mouth],
)

if __name__ == "__main__":
    cf.run(SPEC)
