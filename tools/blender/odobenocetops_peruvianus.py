"""
Procedural Odobenocetops peruvianus (Late Miocene of the Pisco Formation,
Sacaco, Peru) for map colonies: a small toothed whale related to narwhals
that converged on the walrus.

About 3-4 m long, beluga/narwhal-shaped body with a mobile neck, a short,
blunt, beakless head with a high rounded cranium, large eyes set high on the
face looking forward and up, a fleshy upper-lip pad for sucking molluscs, and
two tusks that leave fleshy sheaths at the lower corners of the face and run
back and down along the chest - in males the right one is the longer
(about half a metre in O. peruvianus, ~3x the left). Paddle flippers, wide
swept flukes, a low dorsal ridge. Grey-brown, paler belly, mottled (inferred
from narwhal and the Nobu Tamura restoration).
See tools/dossiers/animals/odobenocetops_peruvianus.md.

Custom geometry (elliptical/egg lofted body, aerofoil flippers and flukes) built
on nh_model helpers. Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/odobenocetops_peruvianus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OdobenocetopsPeruvianus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

NAME = "OdobenocetopsPeruvianus"
L = 1.8                       # model length, snout to fluke notch
BACK = (0.44, 0.41, 0.36)     # grey-brown
BELLY = (0.70, 0.66, 0.60)
SPOT = (0.22, 0.20, 0.17)
PAD = (0.62, 0.56, 0.48)      # paler whisker pad
MOUTH = (0.16, 0.12, 0.11)
TUSK_ROOT = (0.80, 0.72, 0.55)
TUSK_TIP = (0.95, 0.92, 0.84)
EYE_Y, EYE_Z = 0.064, 0.004          # ray origin inside the head (units of L)
EYE_DIR = (0.76, -0.62, 0.18)        # out, forward and up: eyes high on the face
EYE_R = 0.012

# body stations along the axis, in units of L: t (0 snout), half-width, top half-height,
# bottom half-height, centre height. Egg sections (fuller below at the chest).
STATIONS = [
    (0.004, 0.040, 0.040, 0.034, -0.030),
    (0.015, 0.068, 0.062, 0.050, -0.022),
    (0.035, 0.084, 0.072, 0.064, -0.010),
    (0.060, 0.096, 0.090, 0.074, 0.000),
    (0.090, 0.103, 0.104, 0.080, 0.004),   # cranium, widest part of the head
    (0.120, 0.101, 0.098, 0.084, 0.002),
    (0.150, 0.101, 0.096, 0.094, 0.000),   # neck: thick, only a soft crease (Lambert silhouettes)
    (0.185, 0.103, 0.096, 0.100, -0.002),
    (0.240, 0.115, 0.108, 0.120, -0.006),
    (0.320, 0.123, 0.116, 0.130, -0.006),
    (0.400, 0.122, 0.115, 0.128, -0.006),
    (0.480, 0.113, 0.108, 0.114, -0.003),
    (0.560, 0.097, 0.096, 0.092, 0.000),
    (0.640, 0.077, 0.083, 0.076, 0.003),
    (0.720, 0.056, 0.069, 0.059, 0.005),
    (0.790, 0.039, 0.056, 0.046, 0.006),
    (0.850, 0.027, 0.045, 0.035, 0.006),   # tail stock: laterally compressed
    (0.905, 0.019, 0.034, 0.026, 0.005),
    (0.950, 0.014, 0.022, 0.017, 0.004),
    (0.985, 0.010, 0.012, 0.010, 0.003),
]


def loft(stations, sides=28):
    """Closed loft of egg-shaped rings along -Y..+Y (no flat panels: smooth ellipses)."""
    bm = bmesh.new()
    y0 = -L / 2
    rings = []
    for t, hw, ht, hb, zc in stations:
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, s = math.cos(a), math.sin(a)
            h = ht if s > 0 else hb
            ring.append(bm.verts.new((hw * L * c, y0 + t * L, (zc + h * s) * L)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    for ring, t in ((rings[0], stations[0]), (rings[-1], stations[-1])):
        tip = bm.verts.new((0, y0 + (t[0] + (-0.004 if ring is rings[0] else 0.012)) * L, t[4] * L))
        for k in range(sides):
            bm.faces.new([ring[k], ring[(k + 1) % sides], tip])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def foil(root, span, chord, stations, n=14, thick=0.2):
    """Aerofoil-section fin. root: root leading-edge point; span/chord: unit directions
    (chord points leading -> trailing edge); stations: (u, lead offset along chord, chord
    length, lift along the fin normal) with u = 0..1 along `span` scaled by its length.
    Rounded leading edge, thin trailing edge, closed with a rounded tip."""
    span_v, chord_v = Vector(span), Vector(chord).normalized()
    length = span_v.length
    span_u = span_v.normalized()
    normal = span_u.cross(chord_v).normalized()
    bm = bmesh.new()
    xs = [(1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]

    def half_t(x):
        return 5 * thick * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)

    rings = []
    for u, lead, c, lift in stations:
        base = Vector(root) + span_u * (u * length) + chord_v * lead + normal * lift
        ring = []
        for x in xs:  # upper surface LE -> TE
            ring.append(bm.verts.new(base + chord_v * (x * c) + normal * (half_t(x) * c)))
        for x in reversed(xs[1:-1]):  # lower surface TE -> LE
            ring.append(bm.verts.new(base + chord_v * (x * c) - normal * (half_t(x) * c)))
        rings.append(ring)
    m = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(m):
            j = (k + 1) % m
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    last = stations[-1]
    tip = bm.verts.new(Vector(root) + span_u * (length * (last[0] + 0.04)) + chord_v * (last[1] + last[2] * 0.35)
                       + normal * last[3])
    for k in range(m):
        bm.faces.new([rings[-1][k], rings[-1][(k + 1) % m], tip])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def fold(co):
    """0..1 depth of the horizontal skin folds on the muzzle and jowls (sculpture)."""
    y0 = -L / 2
    w = (1 - nh.smoothstep(y0 + 0.09 * L, y0 + 0.12 * L, co.y)) * nh.smoothstep(-0.035 * L, -0.055 * L, co.z) \
        * nh.smoothstep(0.025 * L, 0.055 * L, abs(co.x))
    return w * (0.5 + 0.5 * math.cos(math.tau * co.z / (0.024 * L) + 2.0 * co.y / L))


def shade(co, n):
    """Grey-brown back, pale belly, soft darker mottling on the back and flanks; a plain face
    with a paler whisker pad dotted with vibrissa pits and a dark mouth line under it."""
    y0 = -L / 2
    c = nh.lerp(BACK, BELLY, nh.smoothstep(-0.05, -0.65, n.z))
    m = noise.noise(Vector((co.x * 34, co.y * 26, co.z * 34)))
    face = 1 - nh.smoothstep(y0 + 0.10 * L, y0 + 0.16 * L, co.y)      # 1 on the head
    spots = nh.smoothstep(0.15, 0.40, m) * nh.smoothstep(-0.4, 0.3, n.z) * (1 - 0.8 * face)
    c = nh.lerp(c, SPOT, 0.75 * spots)
    # whisker pad: the front of the lip pad, paler, with rows of dark vibrissa pits
    pad = (1 - nh.smoothstep(y0 + 0.012 * L, y0 + 0.035 * L, co.y)) * nh.smoothstep(-0.035 * L, -0.055 * L, co.z) \
        * (1 - nh.smoothstep(-0.098 * L, -0.108 * L, co.z))
    c = nh.lerp(c, PAD, 0.6 * pad)
    pit = noise.noise(Vector((co.x * 380, co.y * 380, co.z * 380)))
    c = nh.lerp(c, SPOT, 0.8 * pad * nh.smoothstep(0.42, 0.52, pit))
    # mouth: a dark crease along the underside of the lip pad
    mouth = (1 - nh.smoothstep(y0 + 0.040 * L, y0 + 0.06 * L, co.y)) * nh.smoothstep(-0.096 * L, -0.106 * L, co.z) \
        * nh.smoothstep(-0.55, -0.8, n.z)
    c = nh.lerp(c, SPOT, 0.35 * nh.smoothstep(0.6, 1.0, fold(co)))
    return nh.lerp(c, MOUTH, 0.6 * mouth)


def rimmed_eye(mb, at, out, r):
    """Big dark whale eye sunk in a raised, fleshy ring of skin (Parrish sculpture): a ring
    tube round the eye, a darker socket, a near-black glossy eyeball and a catchlight."""
    at, out = Vector(at), Vector(out).normalized()
    u = out.cross(Vector((0, 0, 1)))
    u = u.normalized() if u.length > 1e-4 else Vector((1, 0, 0))
    w = out.cross(u).normalized()
    ring = [tuple(at + (u * math.cos(a) * 1.05 + w * math.sin(a) * 0.85) * r * 1.25 - out * r * 0.15)
            for a in (k / 16 * math.tau for k in range(17))]
    mb.add(nh.tube(ring, [r * 0.42] * len(ring), sides=8, cap_start=False, cap_end=False), shade)
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.7), (r * 1.35, r * 1.35, r * 1.15), subdivisions=2),
           tuple(c * 0.5 for c in BACK))
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.35), (r, r, r * 0.85), subdivisions=3), (0.05, 0.035, 0.03))
    mb.add(nh.ellipsoid(tuple(at + out * r * 0.30 + Vector((0, -0.4, 0.6)).normalized() * r * 0.3),
                        (r * 0.16,) * 3, subdivisions=1), (0.92, 0.92, 0.9))


def build():
    y0 = -L / 2
    b = nh.MeshBuilder()
    b.add(loft(STATIONS), BACK)
    # walrus face (Parrish sculpture and drawing): a deep, blunt muzzle block that hangs below
    # the eyes, flat-fronted with squarish corners, two moustache lobes at its lower front, heavy
    # jowls on each side that carry the tusk sheaths down and back (one mass, not a separate stub)
    def boxy(n):  # superellipse-ish: flatter front and squarer corners than a plain ellipsoid
        return 1.0 / max(1e-3, (abs(n.x) ** 3 + abs(n.y) ** 3 + abs(n.z) ** 3)) ** (1 / 3)
    b.add(nh.ellipsoid((0, y0 + 0.034 * L, -0.032 * L), (0.094 * L, 0.048 * L, 0.074 * L), subdivisions=4,
                       deform=lambda n: 0.82 * boxy(n)), BACK)
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.034 * L, y0 + 0.014 * L, -0.074 * L), (0.040 * L, 0.030 * L, 0.034 * L)), BACK)
        b.add(nh.ellipsoid((sx * 0.058 * L, y0 + 0.054 * L, -0.076 * L), (0.050 * L, 0.052 * L, 0.058 * L)), BACK)
        b.add(nh.tube([(sx * 0.054 * L, y0 + 0.055 * L, -0.090 * L), (sx * 0.064 * L, y0 + 0.088 * L, -0.114 * L),
                       (sx * 0.068 * L, y0 + 0.110 * L, -0.126 * L)],
                      [0.030 * L, 0.022 * L, 0.015 * L], sides=12), BACK)
    # low dorsal ridge (narwhal-like) on the rear back
    b.add(nh.ellipsoid((0, y0 + 0.60 * L, 0.088 * L), (0.012 * L, 0.10 * L, 0.018 * L)), BACK)
    fused = b.fuse(voxel=0.010, smooth=4, smooth_factor=0.5, max_tris=14500)
    fused.normal_update()
    for v in fused.verts:  # horizontal skin folds across the jowls and muzzle sides
        v.co -= v.normal * (0.0035 * L * fold(v.co))

    from mathutils.bvhtree import BVHTree
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)
    eyes = []
    for sx in (-1, 1):  # put the eyes on the skin: cast from inside the head outward
        d = Vector(EYE_DIR) * Vector((sx, 1, 1))
        hit, nrm, _i, _d = tree.ray_cast(Vector((sx * 0.01 * L, y0 + EYE_Y * L, EYE_Z * L)), d.normalized())
        eyes.append((hit, nrm))
    mb = nh.MeshBuilder()
    mb.add(fused, shade)

    # paddle flippers: broad, swept back, rounded tips, aerofoil section
    for sx in (-1, 1):
        root = Vector((sx * 0.085 * L, y0 + 0.205 * L, -0.065 * L))
        span = Vector((sx * 0.130 * L, 0.060 * L, -0.105 * L))
        st = [(0.0, 0.000, 0.080 * L, 0), (0.30, 0.008 * L, 0.090 * L, 0), (0.60, 0.022 * L, 0.082 * L, 0),
              (0.85, 0.040 * L, 0.058 * L, 0), (1.0, 0.054 * L, 0.030 * L, 0)]
        mb.add(foil(root, span, (0, 1, 0), st, thick=0.22), shade)
    # flukes: wide, swept-back crescents with a median notch
    for sx in (-1, 1):
        root = Vector((sx * 0.006 * L, y0 + 0.905 * L, 0.004 * L))
        span = Vector((sx * 0.160 * L, 0.045 * L, 0))
        st = [(0.0, 0.000, 0.090 * L, 0), (0.25, 0.016 * L, 0.086 * L, 0), (0.55, 0.040 * L, 0.070 * L, 0),
              (0.80, 0.064 * L, 0.048 * L, 0), (1.0, 0.082 * L, 0.024 * L, 0)]
        mb.add(foil(root, span, (0, 1, 0), st, thick=0.16), shade)

    # tusks: from the sheaths back and down along the chest; the animal's right (-X) is
    # the long one (~0.16 L = ~55 cm at 3.5 m), the left ~1/3 of it
    for sx, length, r in ((-1, 0.165 * L, 0.0125 * L), (1, 0.060 * L, 0.011 * L)):
        root = Vector((sx * 0.067 * L, y0 + 0.100 * L, -0.121 * L))   # inside the sheath's end
        d = Vector((sx * 0.10, 1.0, -0.40)).normalized()
        pts, rr = [], []
        p = root.copy()
        for i in range(8):
            pts.append(tuple(p))
            rr.append(r * (1 - 0.75 * i / 7) if i < 7 else 0.002)
            d = (d + Vector((0, 0, 0.05))).normalized()   # curves gently up toward the belly line
            p = p + d * length / 7
        mb.add(nh.tube(pts, rr, sides=10), nh.horn_gradient(root, Vector(pts[-1]), TUSK_ROOT, TUSK_TIP),
               alpha=nh.IVORY_ALPHA)

    # large eyes high on the face, looking forward and up (binocular)
    for at, out in eyes:
        if at is not None:
            rimmed_eye(mb, at, out, EYE_R * L)
    return mb.to_object(NAME)


if __name__ == "__main__":
    nh.run(build, NAME, views=((40, 20), (-90, 5), (20, -25)))
