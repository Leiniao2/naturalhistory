"""
Procedural Canadaspis perfecta (Burgess Shale bivalved arthropod, ~5 cm).

The head and thorax are enclosed in a large, smooth bivalved carapace (0.64 of body
length, as wide as 0.47 L) whose two valves meet in a roof-like dorsal hinge; out of the
front poke small stalked eyes and short spiny antennules, and eight pairs of biramous thoracic
limbs (spiny endopods, fringed flap exopods) show beneath and beside the valve margins.
Behind it a stout, down-curving abdomen of eight spine-edged rings ends in a short
spiny furca. Reddish-brown valves, paler abdomen (colour inferred). Faces -Y, pivot at the
body centre (Swim).

Output: Assets/Resources/Models/Species/Canadaspis.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b2_cambrian_kit as ck  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

VALVE = (0.60, 0.36, 0.26)
VALVE_RIM = (0.80, 0.58, 0.42)
ABD = (0.80, 0.56, 0.34)
ABD_DARK = (0.56, 0.34, 0.20)
LEG = (0.82, 0.60, 0.40)
FLAP = (0.74, 0.44, 0.30)
EYE = (0.05, 0.04, 0.03)

# proportions from the diagrammatic reconstruction (Jun 2022, after Briggs 1978):
# carapace 0.64 of body length, both valves together 0.47 L wide, abdomen 0.36 L, stout
CAR_Y0, CAR_Y1 = -0.50, 0.14
CAR_W, CAR_H, HINGE_Z = 0.235, 0.40, 0.17
ABD_Y0, ABD_Y1 = 0.08, 0.47


def valves():
    """Two large valves hinged along the dorsal midline (a roof from the front): an oval D from
    the side, an elongate oval pointed in front from above. Outer + inner sheets, faces oriented
    explicitly away from / toward the valve axis."""
    bm = bmesh.new()
    nu, nv, phimax = 22, 11, math.radians(122)
    for s in (-1, 1):
        for sheet in (0, 1):
            g = []
            for i in range(nu + 1):
                u = 0.004 + 0.992 * (0.5 - 0.5 * math.cos(math.pi * i / nu))   # denser at the ends
                y = CAR_Y0 + (CAR_Y1 - CAR_Y0) * u
                # elliptical outline (rounded ends), widest/deepest ~60% back, narrower in front
                e = math.sqrt(max(0.0, 1 - (2 * u ** 1.3 - 1) ** 2))
                w, h = CAR_W * e ** 0.85, CAR_H * e ** 0.9
                zh = HINGE_Z - 0.4 * CAR_H * (1 - e ** 0.6)      # hinge dips at both ends: oval side view
                h *= 0.6 + 0.4 * e ** 0.3
                row = []
                for j in range(nv + 1):
                    phi = phimax * j / nv
                    x = s * w * math.sin(phi) * (1 + 0.08 * math.sin(phi * 1.6))
                    z = zh - h * (1 - math.cos(phi)) / (1 - math.cos(phimax))
                    if sheet:
                        x, z = x * 0.95, z - 0.01
                    row.append(bm.verts.new((x, y, z)))
                g.append(row)
            for i in range(nu):
                for j in range(nv):
                    f = bm.faces.new([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]])
                    f.normal_update()
                    c = f.calc_center_median()
                    away = Vector((c.x, 0.0, c.z - (HINGE_Z - 0.55 * CAR_H)))
                    if (f.normal.dot(away) < 0) != bool(sheet):
                        f.normal_flip()
    return bm


def limb(mb, s, y, k):
    """Biramous trunk limb: a spiny jointed endopod reaching out-down past the valve margin
    and a fringed flap exopod above it."""
    r0 = Vector((s * 0.05, y, -0.05))
    knee = Vector((s * 0.17, y - 0.01, -0.11))
    tip = Vector((s * 0.22, y - 0.03, -0.17))
    mb.add(ec.jointed_leg([r0, r0.lerp(knee, 0.5), knee, knee.lerp(tip, 0.5), tip], 0.016, 0.005, sides=5), LEG)
    for q in (0.2, 0.5, 0.8):
        c = r0.lerp(knee, q) if q < 0.6 else knee.lerp(tip, q)
        mb.add(ec.spike(c, c + Vector((-s * 0.01, -0.02, -0.03)), r=0.004, sides=3), LEG, smooth=False)
    f = ec.paddle(0.2, 0.03, n=12, taper=0.4, thickness=0.006, comb=1)
    nh.transform(f, Matrix.Rotation(math.radians(12), 4, "Z") @ Matrix.Rotation(math.radians(28), 4, "Y"))
    ec.mirror(f, s)
    nh.transform(f, Matrix.Translation((s * 0.06, y + 0.01, -0.03)))
    mb.add(f, FLAP)


def build():
    mb = nh.MeshBuilder()
    abd_z = lambda y: 0.02 - 0.18 * max(0.0, (y - ABD_Y0) / (ABD_Y1 - ABD_Y0)) ** 1.8   # noqa: E731
    # head + thorax inside the carapace, then a stout, down-curving abdomen of 8 rings
    mb.add(ec.segmented_trunk(CAR_Y0 + 0.06, ABD_Y0 + 0.02, 10, lambda t: 0.08, flat=0.9, sides=12),
           ec.banded(ABD, ABD_DARK, ABD, CAR_Y0, 0.06, amount=0.4))
    mb.add(ec.segmented_trunk(ABD_Y0, ABD_Y1, 8, lambda t: 0.105 * (1 - 0.32 * t), z_fn=abd_z,
                              flat=0.85, sides=14, pinch=0.84, tip=0.05),
           ec.banded(ABD, ABD_DARK, ABD, ABD_Y0, (ABD_Y1 - ABD_Y0) / 8, amount=0.7))
    mb.add(valves(), lambda co, n: nh.lerp(VALVE, VALVE_RIM, nh.smoothstep(-0.05, -0.22, co.z) * 0.8))
    zt = abd_z(ABD_Y1)
    for s in (-1, 1):
        # spiny posterior margins on the abdominal rings
        for k in range(8):
            y = ABD_Y0 + (k + 0.95) * (ABD_Y1 - ABD_Y0) / 8
            w = 0.105 * (1 - 0.32 * (k + 1) / 8)
            z = abd_z(y)
            mb.add(ec.spike((s * w * 0.8, y - 0.01, z - 0.02), (s * (w * 0.8 + 0.02), y + 0.025, z - 0.04),
                            r=0.006, sides=3), ABD_DARK, smooth=False)
        # telson furca: short, flat, spine-fringed rami
        b = Vector((s * 0.02, ABD_Y1 - 0.01, zt))
        tip = b + Vector((s * 0.05, 0.11, -0.05))
        mb.add(nh.tube([b, b.lerp(tip, 0.5) + Vector((s * 0.01, 0, 0)), tip], [0.022, 0.016, 0.0], sides=6,
                       scale_xy=(1.0, 0.5)), ABD_DARK)
        for q in (0.35, 0.65):
            c = b.lerp(tip, q)
            mb.add(ec.spike(c, c + Vector((s * 0.035, 0.02, -0.01)), r=0.005, sides=3), ABD_DARK, smooth=False)
        # 8 pairs of biramous thoracic limbs (Wikipedia, Briggs 1978)
        for k in range(8):
            limb(mb, s, CAR_Y0 + 0.15 + k * 0.05, k)
        # small stalked eyes and short spiny antennules at the front
        ck.stalked_eye(mb, (s * 0.025, CAR_Y0 + 0.05, 0.0), (s * 0.05, CAR_Y0 + 0.0, 0.015), 0.016, ABD, EYE)
        ck.antenna(mb, (s * 0.03, CAR_Y0 + 0.03, -0.02), s, 0.16, 0.014, LEG, spread=0.5)
        for q in range(3):
            c = Vector((s * (0.035 + 0.025 * q), CAR_Y0 - 0.03 - 0.04 * q, -0.02))
            mb.add(ec.spike(c, c + Vector((s * 0.01, -0.01, -0.03)), r=0.004, sides=3), LEG, smooth=False)
    return ec.centre(mb.to_object("Canadaspis", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Canadaspis")
