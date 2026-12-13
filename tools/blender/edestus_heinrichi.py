"""
Procedural Edestus heinrichi (Late Carboniferous, about 310 million years ago, a giant
eugeneodont fish of the United States and Russia, perhaps over 6 m long) for map colonies
(Swim style).

A long, streamlined shark-like body with a pointed snout and a tall, crescent tail, and
the animal's famous "scissor jaws": a curved, saw-edged whorl of big triangular teeth sticks
forward out of the tip of each jaw, the upper one arching down and the lower one up so they
meet like shears. Dark slate back, pale belly. Built with nh_car_fish.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/edestus_heinrichi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Edestus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

WHORL = (0.40, 0.33, 0.26)
TOOTH = (0.90, 0.86, 0.74)
FIN = (0.27, 0.27, 0.30)

# Proportions from Edestus_recon.png (side, modern restoration) and the DiBgd restoration
# (Edestus_protopirata1DB.jpg), checked against Wikipedia (Itano 2019 / Tapanila 2020): fusiform
# lamnid-like body (max depth ~0.185 L at 0.33 L), head ~1/5-1/4 L with an overhanging pointed
# snout, one tall falcate dorsal fin, triangular pectorals, NO pelvic or anal fins, a thin
# keeled caudal peduncle and a lunate tail with near-equal lobes. Whorls after Itano 2019 fig 9:
# upper whorl ~32 cm, a straight band of downward teeth; lower ~43 cm, curved, teeth up, its old
# end spiralling down below the chin.
cf.body = nf.egg_body(egg=0.04, flat=0.92)


def fins(sp):
    out = []
    # tall falcate first dorsal
    out.append(nf.foil((0, -0.27, 0.085), (0, 1, 0), (0, 0.5, 0.87),
                       [(0.0, -0.01, 0.17), (0.05, 0.025, 0.145), (0.11, 0.065, 0.12), (0.15, 0.095, 0.114),
                        (0.172, 0.112, 0.122)], 0.026, rows=14, th_min=0.004))
    for sx in (-1, 1):
        # triangular pectorals swept back and down
        out.append(nf.foil((sx * 0.055, -0.21, -0.06), (0, 1, 0), (sx * 0.62, 0.42, -0.66),
                           [(0.0, -0.01, 0.12), (0.06, 0.02, 0.105), (0.12, 0.055, 0.09), (0.165, 0.075, 0.085),
                            (0.178, 0.083, 0.09)], 0.026, rows=14, th_min=0.004))
        # caudal keel on each side of the peduncle
        out.append(nf.foil((sx * 0.012, 0.36, 0.0), (0, 1, 0), (sx, 0, 0),
                           [(0.0, 0.0, 0.14), (0.012, 0.02, 0.12), (0.022, 0.05, 0.095), (0.026, 0.065, 0.08)],
                           0.012, rows=6, th_min=0.003))
    # lunate tail, lobes nearly equal (upper a little longer)
    out.append(nf.foil((0, 0.43, 0.005), (0, 1, 0), (0, 0.55, 0.83),
                       [(0.0, -0.03, 0.11), (0.05, -0.012, 0.085), (0.11, 0.004, 0.065), (0.17, 0.016, 0.05),
                        (0.215, 0.024, 0.04), (0.235, 0.026, 0.034)], 0.024, rows=16, th_min=0.003))
    out.append(nf.foil((0, 0.43, -0.005), (0, 1, 0), (0, 0.55, -0.83),
                       [(0.0, -0.03, 0.11), (0.05, -0.012, 0.085), (0.10, 0.004, 0.065), (0.155, 0.016, 0.05),
                        (0.195, 0.024, 0.04), (0.212, 0.026, 0.034)], 0.024, rows=16, th_min=0.003))
    return out


def fin_paint(co, n):
    k = 0.9 + 0.2 * (0.5 + 0.5 * noise.noise(co * 50.0))
    c = nh.lerp(FIN, (0.70, 0.70, 0.68), 0.5 * nh.smoothstep(0.0, -0.8, n.z))
    return (c[0] * k, c[1] * k, c[2] * k)


def blade(path, h, th, up):
    """A thin whorl band along path [(y, z)], h tall, teeth along its edge pointing up (+1) or down (-1)."""
    out = []
    top = [(0.0, y, z) for y, z in path]
    bot = [(0.0, y, z - up * h) for y, z in reversed(path)]
    out.append((cf.panel(top + bot, (1, 0, 0), th), WHORL))
    return out


def teeth(path, n, size, up, th):
    out = []
    pts = [Vector((0.0, y, z)) for y, z in path]
    seg = [(a, b) for a, b in zip(pts, pts[1:])]
    total = sum((b - a).length for a, b in seg)
    for i in range(n):
        d = total * (i + 0.5) / n
        for a, b in seg:
            L = (b - a).length
            if d <= L:
                p = a + (b - a) * (d / L)
                t = (b - a).normalized()
                nrm = Vector((0, -t.z, t.y)) * up
                if nrm.z * up < 0:
                    nrm = -nrm
                s = size * (0.8 + 0.4 * i / max(n - 1, 1))
                tri = [p - t * s * 0.45, p + t * s * 0.45, p + nrm * s * 1.15 - t * s * 0.1]
                out.append((cf.panel([tuple(v) for v in tri], (1, 0, 0), th), TOOTH))
                break
            d -= L
    return out


def whorls(sp, tree):
    out = []
    # upper whorl: a near-straight band under the snout tip, teeth pointing down
    up_path = [(-0.585, -0.012), (-0.56, -0.022), (-0.53, -0.029), (-0.50, -0.033), (-0.47, -0.035)]
    out += blade(up_path, 0.012, 0.008, 1)
    out += teeth([(y, z - 0.012) for y, z in up_path], 9, 0.014, -1, 0.006)
    # lower whorl: curved, teeth up, its old end curling down in front of / below the chin
    lo_path = [(-0.45, -0.052), (-0.49, -0.050), (-0.53, -0.050), (-0.565, -0.056), (-0.59, -0.068),
               (-0.603, -0.085)]
    out += blade(lo_path, -0.014, 0.008, -1)
    out += teeth(lo_path, 11, 0.015, 1, 0.006)
    # gape groove each side from the snout tip back under the eye
    for sx in (-1, 1):
        pts = []
        for k in range(10):
            y = -0.575 + k * 0.022
            z = -0.03 - 0.012 * (k / 9)
            loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, y, z)), Vector((-sx, 0, 0)))
            if loc is not None:
                pts.append(loc + nrm * 0.0005)
        if len(pts) > 2:
            out.append((nh.tube(pts, [0.003] * (len(pts) - 1) + [0.001], sides=5), (0.12, 0.10, 0.10)))
    out += [(bm, fin_paint) for bm in fins(sp)]
    return out


SPEC = cf.Spec(
    name="Edestus",
    mid=[(-0.6, 0.012), (-0.45, 0.0), (0.3, 0.0), (0.6, 0.012)],
    height=[(-0.6, 0.0), (-0.595, 0.012), (-0.564, 0.03), (-0.48, 0.058), (-0.36, 0.088), (-0.204, 0.11),
            (0.0, 0.096), (0.18, 0.064), (0.336, 0.034), (0.42, 0.027), (0.48, 0.02), (0.53, 0.0)],
    width=[(-0.6, 0.0), (-0.595, 0.01), (-0.564, 0.024), (-0.48, 0.05), (-0.36, 0.076), (-0.204, 0.088),
           (0.0, 0.076), (0.18, 0.05), (0.336, 0.03), (0.42, 0.027), (0.48, 0.02), (0.53, 0.0)],
    y1=0.53,
    fins=[],
    back=(0.22, 0.24, 0.28), flank=(0.38, 0.40, 0.44), belly=(0.86, 0.85, 0.82),
    fin_col=FIN, pattern="none",
    eye=(-0.40, 0.03, 0.014), iris=(0.40, 0.45, 0.40), gills=5, gill_y=-0.335,
    voxel=0.005, max_tris=11000,
    extra=[whorls],
)

if __name__ == "__main__":
    cf.run(SPEC)
