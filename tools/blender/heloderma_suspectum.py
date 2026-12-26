"""
Procedural Gila monster (Heloderma suspectum) for map colonies.

A heavy, slow venomous lizard of the deserts of the south-western USA and north-west Mexico,
30-56 cm long: a broad, blunt, black head, a stout sausage of a body held low on short,
sprawled, strong-clawed legs, and a short, fat tail that stores fat. The whole skin is covered
in bead-like osteoderm scales, painted as a black ground with a reticulate network of
pink-orange beads: an almost black head and throat (a few pink speckles on the crown), black
cross-bands (saddles) breaking the orange net across the back, black legs and feet with a few
orange spots, a tail ringed with four to five broad black and pink-orange bands, and a dark
belly. Crisp details: small black eyes, nostrils near the snout tip, the dark, forked tongue
and blunt black claws. Built with nh_co_land_quad. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/heloderma_suspectum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HelodermaSuspectum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_co_land_quad as q  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "HelodermaSuspectum"

C = q.srgb
BLACK = C(0.07, 0.06, 0.06)
BLACK_BROWN = C(0.16, 0.11, 0.09)
ORANGE = C(0.94, 0.55, 0.26)     # pink-orange beads (photos: from yellowish orange to salmon pink)
PINK = C(0.93, 0.45, 0.36)
SALMON_BELLY = C(0.62, 0.38, 0.30)
TONGUE = C(0.30, 0.16, 0.24)
CLAW = C(0.12, 0.10, 0.09)
EYE = (0.004, 0.003, 0.003)

# centre line, snout -> tail tip, and the body radius along it (x, y = width, height factor below)
CENTRE = [(0, -0.76, 0.115), (0, -0.62, 0.125), (0, -0.50, 0.130), (0, -0.30, 0.135), (0, -0.05, 0.135),
          (0, 0.20, 0.130), (0, 0.36, 0.120), (0.02, 0.52, 0.105), (0.07, 0.66, 0.090), (0.13, 0.76, 0.075)]
AX = q.Axis(CENTRE, 8)
S_HEAD = 0.21        # arc length where the head ends
S_TAIL = 1.10        # where the tail begins (vent)
LEGS = []            # (sx, front, shoulder, elbow, wrist, palm, forward)


def body_radius(s):
    """Half-width of the trunk at arc length s."""
    t = s / AX.total
    pts = [(0.0, 0.03), (0.05, 0.075), (0.12, 0.085), (0.17, 0.080), (0.22, 0.095), (0.32, 0.145),
           (0.50, 0.165), (0.64, 0.145), (0.72, 0.105), (0.86, 0.075), (1.0, 0.035)]
    for (t0, r0), (t1, r1) in zip(pts, pts[1:]):
        if t <= t1:
            return r0 + (r1 - r0) * (t - t0) / (t1 - t0)
    return pts[-1][1]


def body_parts():
    parts = []
    # trunk and tail: one flattened tube along the centre line (head end added separately)
    pts = [p for p, s in zip(AX.pts, AX.len) if s >= S_HEAD - 0.06]
    ss = [s for s in AX.len if s >= S_HEAD - 0.06]
    rr = [body_radius(s) for s in ss]
    rr[-1] = 0.0
    parts.append(nh.tube(pts, rr, sides=22, scale_xy=(1.0, 0.80)))
    parts.append(nh.uv_ellipsoid((0, -0.12, 0.10), (0.15, 0.36, 0.08), 20, 12))       # sagging belly
    # broad, blunt head: wide flat skull, heavy jaw muscles, rounded snout
    parts.append(nh.uv_ellipsoid((0, -0.62, 0.125), (0.10, 0.13, 0.064), 22, 12,
                                 deform=lambda v: 1.0 - 0.15 * max(0.0, v.z) ** 2))
    parts.append(nh.uv_ellipsoid((0, -0.715, 0.112), (0.074, 0.062, 0.047), 16, 10))
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid((sx * 0.058, -0.56, 0.113), (0.064, 0.085, 0.058), 14, 10))   # jowls
    parts.append(nh.uv_ellipsoid((0, -0.58, 0.08), (0.08, 0.11, 0.04), 14, 8))                  # throat
    # short, sprawled, stout legs
    for sx in (1, -1):
        LEGS.append((sx, True, Vector((sx * 0.10, -0.40, 0.12)), Vector((sx * 0.20, -0.39, 0.10)),
                     Vector((sx * 0.225, -0.44, 0.035)), Vector((sx * 0.235, -0.47, 0.012)),
                     Vector((sx * 0.35, -1, 0)).normalized()))
        LEGS.append((sx, False, Vector((sx * 0.10, 0.20, 0.115)), Vector((sx * 0.22, 0.17, 0.10)),
                     Vector((sx * 0.245, 0.23, 0.035)), Vector((sx * 0.255, 0.25, 0.012)),
                     Vector((sx * 0.6, -0.8, 0)).normalized()))
    for sx, front, sh, el, wr, palm, fwd in LEGS:
        r0, r1, r2 = (0.062, 0.052, 0.040) if front else (0.07, 0.055, 0.042)
        parts.append(nh.tube([sh, el, wr], [r0, r1, r2], sides=12))
        parts.append(nh.uv_ellipsoid(sh.lerp(el, 0.55), (0.06, 0.05, 0.05), 12, 8))
        parts.append(nh.uv_ellipsoid(palm + fwd * 0.012, (0.04, 0.045, 0.018), 10, 6))
    return parts


# ---------------------------------------------------------------- paint

def beads(co, scale=26.0):
    """(edge, value): bead-like Voronoi cells; edge -> 0 on the black seams between cells."""
    d, pts = noise.voronoi(co * scale, distance_metric="DISTANCE", exponent=2.5)
    return d[1] - d[0], noise.cell(pts[0])


def saddle(t):
    """1 inside the black cross-bands of the back (t: 0..1 along the trunk)."""
    centres = (0.04, 0.33, 0.62, 0.92)
    w = 0.075
    return max(1.0 - nh.smoothstep(w * 0.6, w, abs(t - c)) for c in centres)


def is_leg(co):
    s, d, _i = AX.at(co)
    return d > body_radius(s) * 1.18 and S_HEAD < s < S_TAIL + 0.12 and co.z < 0.16


def net(co, k=21.0):
    """Reticulation: ~0 on the black network lines, larger inside the orange rosettes."""
    a = abs(noise.noise(co * k))
    b = abs(noise.noise(co * k * 1.3 + Vector((7.1, 3.3, 1.7))))
    return min(a, b * 0.9)


def paint(co, n):
    s, d, _i = AX.at(co)
    edge, val = beads(co, 30.0)
    wobble = 0.03 * noise.noise(co * 7.0)
    up = n.z
    r = net(co)
    if is_leg(co):
        # black legs and feet, orange blotches on the upper arm and thigh
        hi = nh.smoothstep(0.05, 0.10, co.z)
        if r > 0.16 and hi > 0.5 and up > -0.2:
            return ORANGE
        return BLACK
    if s < S_HEAD + 0.02:
        # black head, a few pink speckles on the crown behind the eyes
        if s > 0.12 and up > 0.35 and val > 0.6 and edge > 0.15:
            return PINK
        return BLACK if up > -0.3 else BLACK_BROWN
    if s > S_TAIL:
        # tail: broad black and pink-orange rings, blunt black tip, a few beads crossing
        t = (s - S_TAIL) / (AX.total - S_TAIL) + wobble
        ring = math.sin(t * math.tau * 2.4 + 1.2)
        if t > 0.92 or ring < -0.2:
            return ORANGE if (r > 0.3 and t < 0.85) else BLACK
        return ORANGE if r > 0.05 else BLACK
    # trunk: a net of orange rosettes on black, broken by black saddles, darker low on the flanks
    t = (s - S_HEAD) / (S_TAIL - S_HEAD) + 2.0 * wobble
    sad = saddle(t)
    if up < -0.45:
        return SALMON_BELLY if val > 0.6 and edge > 0.12 else BLACK_BROWN
    w = 0.045 + 0.17 * sad + 0.10 * nh.smoothstep(0.1, -0.45, up) + 0.08 * nh.smoothstep(0.3, 0.0, s / AX.total - 0.12)
    if r > w:
        return nh.lerp(ORANGE, PINK, nh.smoothstep(0.3, 1.0, val) * 0.7)
    return BLACK


# ---------------------------------------------------------------- crisp details

def details(surf):
    out = []
    for sx in (1, -1):
        hit, nrm = surf.ray((sx * 0.3, -0.665, 0.148), (-sx, 0.0, -0.15))
        if hit is not None:
            out.append((nh.ellipsoid(hit - nrm * 0.004, (0.013, 0.012, 0.010), 2), BLACK_BROWN))
            out.append((nh.ellipsoid(hit + nrm * 0.0005, (0.0085, 0.008, 0.0075), 2),
                        lambda co, n, h=hit, nr=nrm: C(0.75, 0.72, 0.68) if (co - h).normalized().dot(
                            (nr + Vector((0, -0.4, 0.6))).normalized()) > 0.93 else EYE))
        hit, nrm = surf.ray((sx * 0.2, -0.745, 0.13), (-sx, 0.0, 0.0))
        if hit is not None:
            out.append((nh.ellipsoid(hit, (0.005, 0.006, 0.004), 1), (0.01, 0.01, 0.01)))
    out += q.fork_tongue((0, -0.765, 0.095), 0.08, 0.009, TONGUE, droop=0.01)
    for sx, front, sh, el, wr, palm, fwd in LEGS:
        lengths = (0.03, 0.045, 0.05, 0.046, 0.032) if front else (0.032, 0.048, 0.055, 0.052, 0.034)
        out += q.toes(palm, fwd, lengths, 1.6, 0.011, BLACK, claw=CLAW, claw_len=0.018)
    return out


def build():
    return q.build(NAME, body_parts(), paint, details, voxel=0.0165, smooth=3, max_tris=None,
                   contrast=0.25, passes=1, roughness=0.55)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.62, 0.50, 0.36), background=(0.55, 0.58, 0.60),
           views=((35, 30), (-90, 8), (0, 80)))
