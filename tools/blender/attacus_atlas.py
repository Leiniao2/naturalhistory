"""
Procedural Attacus atlas (Atlas moth, forests of South and Southeast Asia) in flight, for the
map.

One of the largest moths, its wings spanning up to about 25 cm. The broad wings are rich
russet brown with a white-and-black band across them, pinkish-lilac and dark zigzag lines,
and a clear, triangular, black-rimmed "window" in the middle of each wing. The forewing tips
are hooked and coloured yellow-buff with a dark eye mark, so each looks like a snake's head.
The body is small and furry, reddish brown banded with white; the antennae are broad and
feathery. Adults have no working mouth and live only a week or two.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/attacus_atlas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AtlasMoth.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

RUSSET = (0.56, 0.20, 0.08)
RUSSET_DARK = (0.36, 0.12, 0.05)
LILAC = (0.72, 0.52, 0.55)
WHITE = (0.92, 0.88, 0.80)
BLACK = (0.08, 0.05, 0.04)
WINDOW = (0.88, 0.80, 0.60)
BUFF = (0.88, 0.70, 0.34)
BODY = (0.60, 0.26, 0.10)


def fore_chord(u):
    """Broad forewing narrowing to a hooked, slightly forward-curved tip."""
    # the outer margin runs diagonally back from the apex (trailing edge recedes over the outer
    # half) and the apex curls forward into the falcate "snake head"
    w = 0.42 * (0.55 + 0.45 * nh.smoothstep(0.0, 0.3, u)) * (1.0 - 0.78 * nh.smoothstep(0.45, 1.0, u))
    hook = -0.16 * nh.smoothstep(0.7, 1.0, u) ** 1.5
    return (-0.08 + hook, -0.08 + hook + w)


def hind_chord(u):
    w = 0.42 * (0.6 + 0.4 * math.sin(min(1.0, u * 1.2) * math.pi * 0.5)) * math.sqrt(max(0.0, 1 - max(0.0, u - 0.45) ** 2 / 0.3))
    return (-0.02, -0.02 + max(w, 0.02))


def common(u, v, window_u, window_v):
    c = nh.lerp(RUSSET, RUSSET_DARK, 0.3 * v)
    # white and black transverse band
    band = 0.56 + 0.12 * v
    if abs(u - band) < 0.025:
        c = WHITE
    elif abs(u - band) < 0.045:
        c = BLACK
    elif u > band + 0.045:
        c = nh.lerp(c, LILAC, 0.45)                     # paler outer field
    if abs(u - (band + 0.15)) < 0.012:
        c = BLACK                                       # zigzag submarginal line
    # triangular window rimmed in black
    du, dv = u - window_u, v - window_v
    d = max(abs(du) * 1.4 + dv * 0.6, -dv * 1.2)
    if d < 0.085:
        c = WINDOW
    elif d < 0.11:
        c = BLACK
    return c


def fore_col(u, v):
    c = common(u, v, 0.40, 0.45)
    if u > 0.86:
        c = BUFF                                        # the snake-head tip
        if 0.9 < u < 0.95 and 0.3 < v < 0.55:
            c = BLACK
    if v > 0.93:
        c = nh.lerp(c, RUSSET_DARK, 0.6)
    return c


def hind_col(u, v):
    c = common(u, v, 0.38, 0.42)
    if v > 0.85 and u > 0.3:
        c = nh.lerp(BUFF, BLACK, 0.3 if int(u * 18) % 2 else 0.0)  # scalloped border
    return c


def build():
    mb = nh.MeshBuilder()
    fur = ik.shade(BODY, 0.15, mottle=0.12, mscale=60.0)

    def body_col(co, n):
        c = fur(co, n)
        if co.y > 0.0 and (co.y * 14) % 1.0 < 0.2:
            c = WHITE                                   # white abdominal rings
        return c
    mb.add(ik.body([(0, -0.17, 0.0, 0.0, 0.0), (0, -0.16, 0.0, 0.04, 0.04), (0, -0.10, 0.0, 0.06, 0.06),
                    (0, 0.0, 0.0, 0.065, 0.065), (0, 0.15, -0.01, 0.06, 0.055), (0, 0.27, -0.02, 0.03, 0.03),
                    (0, 0.30, -0.02, 0.0, 0.0)], sides=14), body_col)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.035, -0.155, 0.0), (0.018, 0.018, 0.02), BLACK)
        # broad feathery antenna: a shaft with comb branches
        base = Vector((s * 0.02, -0.17, 0.03))
        tip = Vector((s * 0.12, -0.30, 0.05))
        ik.antenna(mb, [base, base.lerp(tip, 0.5), tip], 0.006, 0.004, (0.55, 0.36, 0.18), segs=6)
        for k in range(7):
            p = base.lerp(tip, (k + 1) / 8)
            for side in (-1, 1):
                d = Vector((side * 0.6 * s, -0.4, 0.0)) * 0.035 * (1.0 - abs(k - 3) / 6)
                mb.add(ik.nh.tube([p, p + d], [0.003, 0.002], sides=4), (0.62, 0.42, 0.20))
    ik.place_wing(mb, lambda: ik.wing(0.80, fore_chord, fore_col, nu=40, nv=18, thickness=0.006),
                  hinge=(0.05, -0.10, 0.045), sweep=-8, lift=6)
    ik.place_wing(mb, lambda: ik.wing(0.62, hind_chord, hind_col, nu=30, nv=18, thickness=0.006),
                  hinge=(0.05, 0.03, 0.012), sweep=14, lift=4)
    return ik.flier_finish(mb, "AtlasMoth", roughness=0.7)


if __name__ == "__main__":
    nh.run(build, "AtlasMoth", **ik.FLIER_VIEWS)
