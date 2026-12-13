"""
Procedural Kylinxia zhangi (Chengjiang stem euarthropod, ~5 cm).

Shrimp-like body (Zeng et al. 2020; Jun restoration and size chart): a short head shield
with FIVE eyes - two large lateral eyes and three small median eyes in front (as in
Opabinia) - and a pair of large raptorial frontal appendages, robust, curving forward and
down with a rake of long spinulose spines (as in Anomalocaris); a gently arched trunk of
24 tergites whose broad pleurae droop over the limbs; fringed biramous limbs beneath;
a forked tail of two paddle lobes. Reddish orange, paler pleural edges (colour inferred). Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Kylinxia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b2_cambrian_kit as ck  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.74, 0.40, 0.20)
EDGE = (0.92, 0.70, 0.46)
DARK = (0.46, 0.20, 0.10)
LEG = (0.84, 0.58, 0.38)
SPINE = (0.96, 0.90, 0.76)
EYE = (0.03, 0.03, 0.03)


FRINGE = (0.90, 0.62, 0.40)
EYE_RIM = (0.66, 0.22, 0.18)

NSEG = 24
Y_HEAD, Y0, Y1 = -0.50, -0.36, 0.48


def tw(t):
    """Trunk half-width: broadest a third back, tapering to the tail."""
    return 0.105 * (1 - 0.55 * t ** 1.6) * (0.9 + 0.1 * math.sin(math.pi * min(1.0, t * 2.5)))


def arch(t):
    """Gentle dorsal arch of the trunk (highest about a third back)."""
    return 0.035 * math.sin(math.pi * min(1.0, t * 1.15))


def raptorial(mb, s):
    """Large raptorial frontal appendage: a slender shaft curving forward and down, the distal
    part curling back, with a rake of long spines on the concave side, each with spinules."""
    b = Vector((s * 0.05, Y_HEAD + 0.02, -0.03))
    pts, rad = [b.copy()], [0.019]
    p = b
    n = 11
    for k in range(n):
        u = (k + 1) / n
        pitch = math.radians(-10 - 150 * u ** 1.5)          # forward, then down and curling back
        yaw = s * (0.15 - 0.25 * u)
        d = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
        p = p + d.normalized() * (0.042 - 0.016 * u)
        pts.append(p.copy())
        rad.append(0.017 * (1 - 0.6 * u) + 0.004)
    rad[-1] = 0.003
    mb.add(nh.tube(pts, rad, sides=8), lambda co, n: DARK if int(((co - b).length) * 40) % 2 else SHELL)
    for k in range(2, n + 1):
        u = k / n
        c = pts[k]
        tang = (pts[k] - pts[k - 1]).normalized()
        inner = Vector((-s * 0.15, -tang.z, tang.y)).normalized()      # toward the curl's centre
        L = 0.12 * (1 - 0.45 * u) + 0.025 if k % 2 == 0 else 0.06 * (1 - 0.4 * u) + 0.015
        tip = c + (inner * 0.9 + tang * 0.25).normalized() * L
        mb.add(ec.spike(c, tip, r=0.009, sides=5), SPINE, smooth=False)
        for q in (0.3, 0.55, 0.8):
            m = c.lerp(tip, q)
            mb.add(ec.spike(m, m + (tang * 0.8 + inner * 0.2).normalized() * L * 0.2, r=0.002, sides=3),
                   SPINE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / NSEG
    # body core under the tergites
    mb.add(ec.segmented_trunk(Y_HEAD + 0.04, Y1 - 0.05, NSEG, lambda t: 0.06 * (1 - 0.5 * t), flat=0.8, sides=12,
                              z_fn=lambda y: arch((y - Y0) / (Y1 - Y0)) - 0.025), LEG)
    # head shield, then tergites whose broad pleurae droop down over the limbs
    mb.add(ec.plate(Y_HEAD + 0.07, 0.11, 0.1, 0.075, edge_droop=1.1), SHELL)
    for i in range(NSEG):
        t = i / (NSEG - 1)
        y = Y0 + (i + 0.5) * seg
        mb.add(ec.plate(y, tw(t), seg * 1.15, 0.08 * (1 - 0.4 * t), z=arch(t), segments=14, rings=6,
                        edge_droop=1.6),
               lambda co, n: nh.lerp(SHELL, EDGE, nh.smoothstep(0.4, 1.0, abs(co.x) / max(tw(t), 1e-3))))
    for s in (-1, 1):
        # biramous limbs: a fringed exopod flap and a short jointed endopod under each tergite
        for i in range(NSEG):
            t = i / (NSEG - 1)
            y = Y0 + (i + 0.4) * seg
            z = arch(t) - 0.05
            f = ec.paddle(0.12 * (1 - 0.4 * t), 0.03, n=10, taper=0.4, thickness=0.005, comb=1)
            nh.transform(f, Matrix.Rotation(math.radians(25), 4, "Z") @ Matrix.Rotation(math.radians(58), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * 0.035, y, z)))
            mb.add(f, FRINGE)
            r0 = Vector((s * 0.03, y, z))
            ft = Vector((s * (tw(t) * 0.8), y + 0.01, z - 0.09 * (1 - 0.3 * t)))
            mb.add(ec.jointed_leg([r0, r0.lerp(ft, 0.5) + Vector((s * 0.01, 0, 0.01)), ft], 0.008, 0.003, sides=4), LEG)
        # forked tail: a pair of broad paddle lobes beside a short telson
        tl = ec.paddle(0.15, 0.04, n=12, taper=0.35, thickness=0.01)
        nh.transform(tl, Matrix.Rotation(math.radians(80), 4, "Z") @ Matrix.Rotation(math.radians(-35), 4, "X"))
        ec.mirror(tl, s)
        nh.transform(tl, Matrix.Translation((s * 0.01, Y1 - 0.01, arch(1.0) - 0.01)))
        mb.add(tl, lambda co, n: nh.lerp(SHELL, EDGE, nh.smoothstep(Y1 + 0.03, Y1 + 0.14, co.y)))
        raptorial(mb, s)
        # two large lateral eyes on the head front, dark with a rim
        c = Vector((s * 0.072, Y_HEAD + 0.02, 0.035))
        mb.add(nh.uv_ellipsoid(c, (0.033, 0.036, 0.032), segments=14, rings=8),
               lambda co, n, s=s: EYE if n.x * s > 0.15 or n.y < -0.3 else EYE_RIM)
    # three small median eyes in front, between the lateral pair (Zeng et al. 2020; interpretation A)
    for x in (-0.03, 0.0, 0.03):
        mb.add(nh.uv_ellipsoid((x, Y_HEAD - 0.025, 0.005 + (0.006 if x == 0 else 0)), (0.016, 0.016, 0.016),
                               segments=10, rings=6), lambda co, n: EYE if n.y < -0.2 else EYE_RIM)
    return ec.centre(mb.to_object("Kylinxia", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Kylinxia")
