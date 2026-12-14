"""
Procedural Gigantoscorpio willsi (Early Carboniferous of Glencartholm, Scotland, a large
scorpion about 30 cm long that may have lived partly in water) for map colonies (Ground style).

Uses the slender Kirkton scorpion body of pulmonoscorpius_kirktonensis.py (k_mesosoma,
k_metasoma, k_legs) with its own carapace (two median eyes on a raised disc, no lateral
eyes), long slender pedipalps with long thin chelae and large triangular pectines, in
Gigantoscorpio's own colours: warm amber-brown body with paler segment rims, rust-red
pincers and a dark red-black sting. Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/gigantoscorpio_willsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Gigantoscorpio.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import pulmonoscorpius_kirktonensis as pk  # noqa: E402
from mathutils import Vector  # noqa: E402

# Gigantoscorpio's own colours. Only this process's copy of the pk module changes: when
# pulmonoscorpius_kirktonensis.py runs on its own, nothing here is applied.
pk.BODY = (0.34, 0.20, 0.09)
pk.RIM = (0.62, 0.42, 0.20)
pk.CLAW = (0.46, 0.16, 0.06)
pk.FINGER = (0.14, 0.06, 0.03)
pk.LEG = (0.44, 0.30, 0.15)
pk.LEG_TIP = (0.62, 0.46, 0.24)
pk.STING = (0.20, 0.05, 0.03)
pk.K_BODY = (0.30, 0.18, 0.08)
pk.K_DARK = (0.09, 0.05, 0.025)
pk.K_RIM = (0.55, 0.37, 0.18)
pk.K_CLAW = (0.42, 0.15, 0.06)
pk.K_LEG = (0.44, 0.30, 0.15)

# Gigantoscorpio (Stormer 1963; Wikipedia): a slender-bodied Carboniferous scorpion like its
# Kirkton relatives (built on pk's k_* slender body, not the old squat Pandinus-like build()):
# two median eyes on a small raised cylindrical disc, NO lateral eyes; long, slender pedipalps
# with long thin chelae (inner rows of denticles); large triangular pectines with ~60 teeth.
# The metasoma and telson are unknown in the holotype: inferred from Pulmonoscorpius.


def g_prosoma(mb):
    import math
    K_BASE = pk.K_BASE
    y0, y1 = -0.40, -0.22
    rows = [(y0 - 0.004, K_BASE + 0.030, 0.0, 0.0)]
    for i in range(9):
        t = i / 8
        w = 0.054 + 0.018 * t ** 0.8          # subquadrate, a little broader in front than Pulmonoscorpius
        h = 0.027 + 0.010 * math.sin(t * math.pi * 0.9)
        rows.append((y0 + t * (y1 - y0), K_BASE + 0.030, w * (0.84 if i == 0 else 1.0), h * (0.8 if i == 0 else 1.0)))
    rows.append((y1 + 0.006, K_BASE + 0.030, 0.0, 0.0))

    def col(co, n):
        g = pk.glossy(pk.K_BODY, pk.K_DARK, 0.35)(co, n)
        if abs(co.x) < 0.006 and n.z > 0.6 and co.y > y0 + 0.08:
            g = pk.K_DARK
        return g
    mb.add(pk.loft_y(rows, 20), col)
    # raised cylindrical eye disc with the two median eyes, a third back from the front edge
    t = Vector((0, y0 + 0.06, K_BASE + 0.054))
    mb.add(nh.tube([t - Vector((0, 0, 0.008)), t + Vector((0, 0, 0.006))], [0.014, 0.013], sides=12), pk.K_DARK)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid(t + Vector((s * 0.006, -0.001, 0.007)), (0.0055, 0.006, 0.0045), 8, 5), pk.EYE)
        mb.add(nh.uv_ellipsoid(Vector((s * 0.016, y0 - 0.010, K_BASE + 0.022)), (0.012, 0.019, 0.010), 8, 5), pk.K_CLAW)


def g_pedipalps(mb):
    K_BASE = pk.K_BASE
    for s in (-1, 1):
        root = Vector((s * 0.032, -0.395, K_BASE + 0.022))
        troch = root + Vector((s * 0.040, -0.016, 0.012))
        femur = troch + Vector((s * 0.120, -0.010, 0.026))
        patella = femur + Vector((s * 0.006, -0.120, 0.004))
        pk.jointed(mb, [root, troch, femur, patella], [0.014, 0.016, 0.017, 0.019],
                   [pk.glossy(pk.K_CLAW)] * 3, sides=8)
        # long, slender chela: a narrow elongate hand and long thin fingers
        d = Vector((-s * 0.10, -1.0, -0.05)).normalized()
        hand_c = patella + d * 0.070
        mb.add(nh.tube([patella, patella + d * 0.02, hand_c, patella + d * 0.125],
                       [0.019, 0.030, 0.030, 0.020], sides=12, scale_xy=(1.0, 0.72)), pk.glossy(pk.K_CLAW, gloss=0.5))
        base = patella + d * 0.120
        side = Vector((s, 0, 0))
        fixed = [base - side * 0.010, base + d * 0.075 - side * 0.012, base + d * 0.140 - side * 0.004 - Vector((s * 0.014, 0, 0))]
        movable = [base + side * 0.010, base + d * 0.075 + side * 0.008, base + d * 0.135 - Vector((s * 0.016, 0, 0))]
        mb.add(nh.tube(fixed, [0.011, 0.007, 0.0], sides=6), pk.FINGER)
        mb.add(nh.tube(movable, [0.011, 0.007, 0.0], sides=6), pk.FINGER)


def g_pectines(mb):
    # large triangular combs under the front of the mesosoma, tips splayed outward-back
    K_BASE = pk.K_BASE
    for s in (-1, 1):
        root = Vector((s * 0.012, -0.205, K_BASE + 0.004))
        tip = Vector((s * 0.075, -0.15, K_BASE - 0.004))
        mb.add(nh.tube([root, root.lerp(tip, 0.5), tip], [0.010, 0.008, 0.002], sides=6, scale_xy=(1.0, 0.4)), pk.K_RIM)
        for k in range(7):
            q = root.lerp(tip, 0.12 + 0.12 * k)
            mb.add(nh.tube([q, q + Vector((s * 0.004, 0.014, -0.003))], [0.0025, 0.0], sides=4), pk.K_RIM)


def build_giga():
    mb = nh.MeshBuilder()
    g_prosoma(mb)
    pk.k_mesosoma(mb)
    pk.k_metasoma(mb)
    g_pedipalps(mb)
    g_pectines(mb)
    pk.k_legs(mb)
    obj = mb.to_object("Gigantoscorpio", roughness=0.4)
    nh.ground_to_zero(obj)
    zs = [v.co.z for v in obj.data.vertices]
    print(f"height {max(zs):.3f}, hip {pk.K_BASE + 0.012:.3f} -> mapHip {(pk.K_BASE + 0.012) / max(zs):.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build_giga, "Gigantoscorpio", ground=(0.30, 0.26, 0.18), views=((35, 30), (0, 75), (-90, 10)))
