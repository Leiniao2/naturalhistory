"""
Procedural Embolotherium andrewsi (Mongolia, late Eocene, ~40-35 Ma) for map colonies.

A huge brontothere about 2.5 m at the shoulder. Instead of a forked horn its nasal
bones rose into one tall, broad, upturned bony shield above the snout, like a
battering ram, in front of a long, low skull; a hump over the shoulders (tall dorsal
spines), the back sloping down to the hips, a deep barrel body on long pillar legs.
Skin: slate grey-brown, nearly hairless (unknown).

Built with build_rhino() from ceratotherium_simum.py (nh_rhino lofted body, pillar legs,
skin folds, a lofted head with a sculpted face: eye sockets under a brow, nostrils, lip
line) plus the nasal ram, lofted here (ram_loft) and fused with the head. Replaces the old
nh_pal_quad version (balls-and-tubes body, a tiny drooping head, a cylinder for a ram).
build_bronto(R, F, ram) is shared with megacerops_coloradensis.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/embolotherium_andrewsi.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/EmbolotheriumAndrewsi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_rhino as r  # noqa: E402
import ceratotherium_simum as cs  # noqa: E402

COAT = (0.47, 0.43, 0.39)
RAM_COL = (0.44, 0.40, 0.36)       # skin-covered bone: the same hide as the face, a little darker

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged
                              # (build_bronto() passes this through cs.build_rhino's own REST
                              # mechanism unchanged; nothing here needed to change for it)

RHINO = r.Rhino(
    name="EmbolotheriumAndrewsiRest" if REST else "EmbolotheriumAndrewsi",
    rest=REST,
    # (y, belly z, back z, half-width). Shoulder ~2.5 m on a ~4.5 m body (Wikipedia; Megacerops
    # skeletal, Osborn 1929; N. Tamura restoration): the withers hump over the shoulders (tall
    # thoracic spines, y -0.45), the back sloping down to lower hips, a deep broad barrel, belly
    # ~0.38 of the shoulder height (longer legs than a rhino)
    body=[(0.92, 0.86, 0.96, 0.06), (0.86, 0.66, 1.14, 0.26), (0.70, 0.58, 1.21, 0.37),
          (0.40, 0.54, 1.23, 0.44), (0.05, 0.53, 1.31, 0.46), (-0.25, 0.55, 1.45, 0.44),
          (-0.45, 0.60, 1.55, 0.39), (-0.62, 0.66, 1.50, 0.33), (-0.78, 0.71, 1.32, 0.27),
          (-0.92, 0.72, 1.14, 0.23), (-1.02, 0.72, 1.04, 0.20)],
    low_full=0.45,
    # a long, low skull (~0.22 of the length), carried low and nearly level
    head0=(0, -1.0, 1.0), head_pitch=24, head_len=0.66,
    # (t, half-width, top, bottom): raised occiput, wide flaring cheek arches (t 0.25-0.35), the
    # dished face in front of the eyes, a narrow snout under the ram root, a broad upper lip
    head=[(-0.05, 0.14, 0.13, 0.12), (0.05, 0.165, 0.15, 0.16), (0.25, 0.20, 0.115, 0.185), (0.42, 0.17, 0.09, 0.16),
          (0.60, 0.125, 0.085, 0.125), (0.78, 0.11, 0.09, 0.105), (0.93, 0.10, 0.075, 0.085), (1.0, 0.085, 0.045, 0.055)],
    lip="square", ears=(0.13, 0.042, 0.03), eye_t=0.40, eye_u=0.02, eye_r=0.016,
    leg_y=(-0.46, 0.64), leg_x=0.25, leg_r=(0.17, 0.11, 0.13), stride=0.08,
    horns=[],
    folds=[dict(a=(-0.30, 0.56), b=(-0.38, 1.30), w=0.05, depth=0.010, lip=0.5),     # behind the shoulder
           dict(a=(0.42, 0.55), b=(0.50, 1.15), w=0.05, depth=0.010, lip=0.5),       # in front of the thigh
           dict(a=(-0.86, 0.72), b=(-0.82, 1.24), w=0.04, depth=0.012)],             # neck
    tail_len=0.30,
    coat=COAT, dark=(0.33, 0.30, 0.27), pale=(0.60, 0.56, 0.51), countershade=0.40,
    muzzle=(0.42, 0.39, 0.36), fold_dark=0.28,
    voxel=0.009, max_tris=24000,
)

FACE = dict(
    BODY_TRIS=9000, HEAD_TRIS=6000, K=1.0,
    EYE=dict(t=0.40, u=0.03, r=0.017),       # small eyes mid-side behind the ram base, under a brow
    NOSTRIL=dict(t=0.94, u=0.0),
    MOUTH_U=-0.035,
    HORN_RIMS=(),
    HEAD_W=[(-0.05, 0.12, 0.14), (0.05, 0.145, 0.17), (0.22, 0.175, 0.20), (0.40, 0.15, 0.175),
            (0.55, 0.115, 0.14), (0.68, 0.10, 0.12), (0.80, 0.10, 0.115), (0.90, 0.095, 0.11),
            (0.96, 0.09, 0.10), (1.0, 0.075, 0.085)],
    square=1.5,
    ear_shape=(0.7, 1.0),
)

# The nasal ram of E. andrewsi (Osborn 1929 skull A-D; AMNH 26000 skull; skulls in the Orlov
# Paleontological Museum): the co-ossified nasals rise from the FRONT of the snout as one tall
# plate, leaning forward ~20 deg from the vertical, height ~0.65 of the skull length; from the
# front a narrow stem widening into a broad U-topped paddle about as wide as the skull, its front
# face hollowed by a median groove; thin fore-and-aft, thickest at the root.
RAM = dict(t=0.80, u=0.06, height=0.66, lean=18.0, curve=0.10,
           w0=0.07, w1=0.165, d0=0.15, d1=0.045, groove=0.35)


def ram_loft(R, H, ram, rings=26, sides=28):
    """A plate lofted along a curve rising from the snout: each ring an ellipse, wide sideways
    (half-width w) and thin fore-and-aft (half-depth d), the front face hollowed by a median
    groove; the top rounded off into a thick U-shaped rim."""
    L = R.head_len
    root = H.at(ram["t"], 0.0, ram["u"])
    lean = math.radians(ram["lean"])
    up = Vector((0, -math.sin(lean), math.cos(lean)))
    fwd = Vector((0, -1, 0))
    hgt = ram["height"] * L
    bm = bmesh.new()
    loops = []
    prev = None
    for i in range(rings + 1):
        s = i / rings
        c = root + up * (s * hgt) + fwd * (ram["curve"] * hgt * s * s)
        tang = (up * hgt + fwd * (2 * ram["curve"] * hgt * s)).normalized()
        side = Vector((1, 0, 0))
        fa = tang.cross(side).normalized()          # fore-aft axis of the ring (points forward)
        if fa.y > 0:
            fa = -fa
        w = ram["w0"] + (ram["w1"] - ram["w0"]) * nh.smoothstep(0.0, 0.85, s) ** 1.2
        d = ram["d0"] + (ram["d1"] - ram["d0"]) * nh.smoothstep(0.0, 0.7, s)
        cap = 1.0 if s < 0.86 else math.sqrt(max(0.0, 1.0 - ((s - 0.86) / 0.14) ** 2))
        w *= 0.82 + 0.18 * cap
        d *= max(cap, 0.08)
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ca, sa = math.cos(a), math.sin(a)
            x = w * math.copysign(abs(ca) ** 0.8, ca)
            y = d * math.copysign(abs(sa) ** 0.9, sa)
            if sa > 0:   # the front face: a median groove, deepest on the upper paddle
                y -= d * ram["groove"] * math.exp(-(x / (w * 0.35)) ** 2) * nh.smoothstep(0.2, 0.6, s) * sa
            ring.append(bm.verts.new(c + side * x + fa * y))
        loops.append(ring)
        prev = c
    r._skin_rings(bm, loops)
    return bm


def build_bronto(R, F, ram=None, parts=None, extra=None):
    """cs.build_rhino with extra geometry fused into the skin: the ram (ram_loft) and/or
    parts(b, R, H) - added to the builder just before the fuse, through nh_rhino.tail."""
    orig = r.tail

    def tail_plus(b, R_, col, rest=False):
        orig(b, R_, col, rest=rest)
        H = r.Frame(R_, r.spec_of(R_))
        if ram:
            b.add(ram_loft(R_, H, ram), RAM_COL)
        if parts:
            parts(b, R_, H)
    r.tail = tail_plus
    try:
        return cs.build_rhino(R, F, extra)
    finally:
        r.tail = orig


def parts(b, R, H):
    """Broad root of the ram on the nasals and the slope from the forehead up into it."""
    L = R.head_len
    b.add(nh.ellipsoid(tuple(H.at(RAM["t"] - 0.05, 0, RAM["u"])), (0.08, 0.15, 0.06)), RAM_COL)
    b.add(nh.ellipsoid(tuple(H.at(0.58, 0, 0.065)), (0.10, 0.16 * L / 0.66, 0.045)), COAT)


def build():
    return build_bronto(RHINO, FACE, RAM, parts)


if __name__ == "__main__":
    nh.run(build, RHINO.name, ground=(0.52, 0.48, 0.34), views=((35, 20), (-90, 5), (0, 10)))
