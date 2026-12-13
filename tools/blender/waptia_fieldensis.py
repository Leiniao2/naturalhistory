"""
Procedural low-poly Waptia fieldensis (Burgess Shale bivalved arthropod).

Shrimp-like (Vannier et al. 2018): a large bivalved carapace (0.36 of length) over the
head and thorax, D-shaped from the side and heart-shaped from above; stalked eyes and
long many-jointed antennae in front; four pairs of jointed, spiny cephalic limbs reaching
forward and down; six pairs of setose swimming flaps fanning out behind and below the
carapace; a six-segment abdomen ending in two leaf-shaped, three-segmented caudal rami in a V.
Pale amber carapace, darker abdomen bands, reddish setal fans (colour inferred).
Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Waptia.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

CARAPACE = (0.80, 0.66, 0.46)
CARAPACE_EDGE = (0.56, 0.40, 0.26)
BODY = (0.76, 0.56, 0.40)
BODY_DARK = (0.48, 0.32, 0.22)
BELLY = (0.90, 0.78, 0.62)
LEG = (0.78, 0.60, 0.46)
FAN = (0.70, 0.36, 0.30)
FAN_EDGE = (0.92, 0.66, 0.56)
EYE = (0.05, 0.04, 0.04)
EYE_RIM = (0.70, 0.30, 0.24)

# body plan (Vannier et al. 2018 diagram, lateral + dorsal; length = eye front to rami tip = 1)
CAR_Y0, CAR_Y1 = -0.47, -0.11        # carapace 0.36 of length
CAR_W, CAR_H, HINGE_Z = 0.16, 0.21, 0.075
ABD_Y0, ABD_Y1 = -0.13, 0.34         # thorax rear + 5 abdominal segments
RAMI_L = 0.17


def valves():
    """Two thin valves hinged along the dorsal midline: D-shaped from the side (straight hinge,
    convex ventral margin), heart-shaped from above (rounded lobes, notch behind). Each valve is
    an outer and an inner sheet, every face oriented explicitly away from / toward the valve's
    axis so nothing depends on normal recalculation."""
    bm = bmesh.new()
    nu, nv, phimax = 18, 9, math.radians(118)
    for s in (-1, 1):
        for sheet in (0, 1):
            g = []
            for i in range(nu + 1):
                u = 0.02 + 0.96 * i / nu
                y = CAR_Y0 + (CAR_Y1 - CAR_Y0) * u
                su = math.sin(math.pi * (u ** 0.85))
                w, h = CAR_W * su ** 0.45, CAR_H * su ** 0.6
                row = []
                for j in range(nv + 1):
                    phi = phimax * j / nv
                    x = s * w * math.sin(phi)
                    z = HINGE_Z - h * (1 - math.cos(phi)) / (1 - math.cos(phimax))
                    if sheet:
                        x, z = x * 0.93, z - 0.007
                    row.append(bm.verts.new((x, y, z)))
                g.append(row)
            for i in range(nu):
                for j in range(nv):
                    q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]
                    f = bm.faces.new(q)
                    f.normal_update()
                    c = f.calc_center_median()
                    away = Vector((c.x, 0.0, c.z - (HINGE_Z - 0.6 * CAR_H)))
                    if (f.normal.dot(away) < 0) != bool(sheet):
                        f.normal_flip()
    return bm


def antenna(s):
    pts, rad = [], []
    b = Vector((s * 0.02, CAR_Y0 - 0.02, 0.0))
    for k in range(13):
        u = k / 12
        pts.append(b + Vector((s * (0.06 * u + 0.2 * u ** 2), -0.52 * u, 0.05 * math.sin(u * 2.5) - 0.03 * u ** 2)))
        rad.append(0.009 * (1 - 0.75 * u))
    rad[-1] = 0.0
    return nh.tube(pts, rad, sides=5)


def build():
    mb = nh.MeshBuilder()
    # head + thorax under the carapace, then the abdomen (6 segments widening slightly backward)
    mb.add(ec.segmented_trunk(CAR_Y0 + 0.01, ABD_Y0 + 0.02, 6, lambda t: 0.05 + 0.005 * t, flat=0.8, sides=12,
                              z_fn=lambda y: 0.01), ec.banded(BODY, BODY_DARK, BELLY, CAR_Y0, 0.06, amount=0.5))
    mb.add(ec.segmented_trunk(ABD_Y0, ABD_Y1, 6, lambda t: 0.034 + 0.012 * math.sin(math.pi * t ** 0.8),
                              z_fn=lambda y: 0.012 + 0.03 * ((y - ABD_Y0) / (ABD_Y1 - ABD_Y0)) ** 2,
                              flat=0.8, sides=12, pinch=0.86, tip=0.022),
           ec.banded(BODY, BODY_DARK, BELLY, ABD_Y0, (ABD_Y1 - ABD_Y0) / 6, amount=0.7))
    mb.add(valves(), lambda co, n: nh.lerp(CARAPACE, CARAPACE_EDGE,
                                           nh.smoothstep(-0.02, -0.12, co.z) * 0.8))
    zt = 0.012 + 0.03
    for s in (-1, 1):
        # caudal rami: two leaf paddles in a V, each of three podomeres (Wikipedia, Vannier et al. 2018)
        r = ec.paddle(RAMI_L, 0.05, n=14, taper=0.3, thickness=0.01)
        nh.transform(r, Matrix.Rotation(math.radians(76), 4, "Z"))
        ec.mirror(r, s)
        nh.transform(r, Matrix.Translation((s * 0.012, ABD_Y1 - 0.01, zt)))
        mb.add(r, lambda co, n: BODY_DARK if min(abs(co.y - (ABD_Y1 + RAMI_L * f)) for f in (0.3, 0.62)) < 0.006 else
               nh.lerp(BODY, CARAPACE, 0.5))
        # six pairs of setose swimming flaps of the posterior thorax, fanning out below/behind
        for k in range(6):
            y = CAR_Y1 - 0.11 + k * 0.04
            f = ec.paddle(0.19 - 0.008 * k, 0.045, n=14, taper=0.35, thickness=0.006, comb=1)
            nh.transform(f, Matrix.Rotation(math.radians(14 + 7 * k), 4, "Z") @
                         Matrix.Rotation(math.radians(48 - 5 * k), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * 0.035, y, -0.025)))
            mb.add(f, lambda co, n: nh.lerp(FAN, FAN_EDGE, nh.smoothstep(-0.08, -0.18, co.z)))
        # four pairs of jointed cephalic appendages reaching forward and down
        for k in range(4):
            y = CAR_Y0 + 0.06 + k * 0.045
            r0 = Vector((s * 0.03, y, -0.03))
            knee = Vector((s * 0.085, y - 0.03, -0.08))
            foot = Vector((s * 0.07, y - 0.08 - 0.01 * k, -0.17 + 0.01 * k))
            leg = ec.jointed_leg([r0, r0.lerp(knee, 0.5), knee, knee.lerp(foot, 0.5), foot], 0.011, 0.004, sides=5)
            mb.add(leg, LEG)
            for q in (0.35, 0.7):
                c = knee.lerp(foot, q)
                mb.add(ec.spike(c, c + Vector((-s * 0.02, -0.01, -0.012)), r=0.003, sides=3), LEG, smooth=False)
        # stalked eyes and long many-jointed antennae
        e0 = Vector((s * 0.025, CAR_Y0 - 0.005, 0.03))
        e1 = e0 + Vector((s * 0.035, -0.035, 0.012))
        mb.add(nh.tube([e0, e1], [0.012, 0.01], sides=6), BODY)
        mb.add(nh.uv_ellipsoid(e1 + Vector((s * 0.008, -0.008, 0)), (0.02, 0.022, 0.02), segments=10, rings=6),
               lambda co, n, s=s: EYE if n.x * s > 0.2 or n.y < -0.4 else EYE_RIM)
        mb.add(antenna(s), lambda co, n: BODY_DARK if int(-co.y * 60) % 2 else LEG)
    return ec.centre(mb.to_object("Waptia", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "Waptia")
