"""
Procedural Hybodus hauffianus (Early Jurassic hybodont shark, Holzmaden, Germany) for map colonies.

A hybodont, a shark from an extinct side branch, about 2 m long and known from complete
skeletons in the Posidonia Shale: a blunt, rounded snout with the mouth near the front,
two tall dorsal fins each with a stout, grooved bony spine at its leading edge, broad
pectoral fins, and a strongly heterocercal tail with a long upper lobe. Males had hooked
head spines above the eyes. Grey-brown above with a pale belly. Built with nh_jur_fish
(nh_fish). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/hybodus_hauffianus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hybodus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_fish as jf  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector  # noqa: E402

BACK = (0.30, 0.29, 0.26)
FLANK = (0.48, 0.46, 0.41)
BELLY = (0.88, 0.86, 0.80)
FIN = (0.32, 0.30, 0.27)
SPINE = (0.82, 0.76, 0.62)

OUT = jf.Outline([(-0.9, 0.0, -0.02, 0.01), (-0.86, 0.05, -0.06, 0.06), (-0.75, 0.1, -0.1, 0.1), (-0.55, 0.13, -0.12, 0.13),
                  (-0.3, 0.135, -0.12, 0.13), (0.0, 0.11, -0.1, 0.1), (0.3, 0.07, -0.06, 0.06), (0.5, 0.05, -0.03, 0.035),
                  (0.7, 0.06, 0.0, 0.02), (0.95, 0.12, 0.08, 0.008)])


def skin(co):
    z = (co.z - (OUT.top(co.y) + OUT.bot(co.y)) * 0.5) / max(0.01, (OUT.top(co.y) - OUT.bot(co.y)) * 0.5)
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.6, -0.1, z))
    return nh.lerp(c, BACK, nh.smoothstep(0.1, 0.7, z))


def fin_col(u, v, co):
    return nh.lerp(FIN, (0.2, 0.19, 0.17), v)


def bez(p0, c, p1, n=14):
    p0, c, p1 = Vector(p0), Vector(c), Vector(p1)
    return [p0 * (1 - t) ** 2 + c * (2 * t * (1 - t)) + p1 * t * t for t in [k / (n - 1) for k in range(n)]]


def foil(mb, lead, trail, col, th, hint):
    """Swept aerofoil fin: thick rounded leading edge thinning to the trailing edge; lead and
    trail run root -> tip and end close together in a narrow rounded tip."""
    mb.add(cc.membrane(lead, trail, nv=7, thickness=th, normal_hint=Vector(hint)), col)


def build():
    mb = nh.MeshBuilder()
    OUT.body(mb, skin, stations=80, ring=32)
    # two dorsal fins, each with a tall, ridged spine along its leading edge
    for y0, y1, h in ((-0.32, -0.1, 0.2), (0.2, 0.38, 0.16)):
        t0, t1 = OUT.top(y0) - 0.015, OUT.top(y1) - 0.015
        tip = (0, y0 + 0.14, t0 + h)
        foil(mb, bez((0, y0, t0), (0, y0 + 0.05, t0 + h * 0.6), tip),
             bez((0, y1, t1), (0, y1 - 0.03, t1 + h * 0.4), (0, tip[1] + 0.018, tip[2] - 0.012)), FIN, 0.022, (1, 0, 0))
        b = Vector((0, y0 - 0.005, t0 + 0.005))
        mb.add(nh.tube([b, b + Vector((0, 0.05, h * 0.55)), Vector((0, y0 + 0.12, t0 + h * 1.02))],
                       [0.013, 0.009, 0.002], sides=8), SPINE)
    # heterocercal caudal: the axis turns up into a long upper lobe; a deep web hangs under it
    # and ends forward in a smaller, pointed lower lobe
    bot, top = OUT.bot, OUT.top
    lead = [(0, 0.6, top(0.6) - 0.012), (0, 0.75, top(0.75) + 0.012), (0, 0.9, 0.125), (0, 1.0, 0.168), (0, 1.08, 0.205)]
    trail = [(0, 0.58, bot(0.58) + 0.012), (0, 0.67, -0.1), (0, 0.73, -0.165), (0, 0.755, -0.15), (0, 0.8, -0.09),
             (0, 0.86, -0.035), (0, 0.95, 0.06), (0, 1.03, 0.148), (0, 1.083, 0.198)]
    foil(mb, cc.polyline(lead, 22), cc.polyline(trail, 22), FIN, 0.018, (1, 0, 0))
    # small anal fin
    foil(mb, bez((0, 0.3, bot(0.3) + 0.012), (0, 0.33, bot(0.3) - 0.04), (0, 0.38, bot(0.36) - 0.065)),
         bez((0, 0.41, bot(0.41) + 0.012), (0, 0.4, bot(0.4) - 0.03), (0, 0.392, bot(0.37) - 0.06)), FIN, 0.014, (1, 0, 0))
    for sx in (1, -1):
        # broad, swept pectorals (~0.18 of body length), angled down
        foil(mb, bez((sx * 0.1, -0.56, -0.075), (sx * 0.24, -0.5, -0.12), (sx * 0.36, -0.3, -0.17)),
             bez((sx * 0.09, -0.38, -0.08), (sx * 0.2, -0.36, -0.11), (sx * 0.355, -0.275, -0.168)), FLANK, 0.02, (0, 0, 1))
        # pelvic fins
        foil(mb, bez((sx * 0.06, 0.06, -0.075), (sx * 0.13, 0.1, -0.1), (sx * 0.18, 0.21, -0.125)),
             bez((sx * 0.05, 0.2, -0.065), (sx * 0.11, 0.2, -0.09), (sx * 0.175, 0.225, -0.122)), FLANK, 0.014, (0, 0, 1))
        # hooked cephalic spines behind the eye (the male form)
        for k, yy in enumerate((-0.68, -0.64)):
            x = fish.surface_x(OUT.top, OUT.bot, OUT.width, yy, 0.08) * 0.55
            z = OUT.top(yy) - 0.008
            mb.add(nh.tube([(sx * x, yy, z), (sx * x * 1.1, yy + 0.012, z + 0.022), (sx * x * 1.15, yy + 0.03, z + 0.026)],
                           [0.006, 0.004, 0.0008], sides=6), SPINE)
    # gill slits, eyes, mouth
    for i in range(5):
        y = -0.62 + i * 0.035
        for sx in (1, -1):
            x = fish.surface_x(OUT.top, OUT.bot, OUT.width, y, -0.03)
            mb.add(nh.tube([(sx * x, y, 0.03), (sx * x, y + 0.01, -0.07)], [0.004, 0.004], sides=4), (0.14, 0.13, 0.12))
    fish.eyes(mb, -0.74, 0.04, fish.surface_x(OUT.top, OUT.bot, OUT.width, -0.74, 0.04), 0.014, (0.7, 0.6, 0.3))
    for sx in (1, -1):
        mb.add(nh.tube([(0, -0.86, -0.05), (sx * 0.06, -0.8, -0.075)], [0.006, 0.005], sides=4), (0.15, 0.08, 0.08))
    return kit.finish(mb, "Hybodus", pivot="center", roughness=0.5)


if __name__ == "__main__":
    nh.run(build, "Hybodus", **fish.PREVIEW)
