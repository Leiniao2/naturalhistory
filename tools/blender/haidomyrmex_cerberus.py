"""
Procedural Haidomyrmex cerberus (mid-Cretaceous hell ant, Burmese amber, Myanmar).

A haidomyrmecine "hell ant" worker about 5 millimetres long: a long head carrying a pair
of scythe-like mandibles that jut forward and sweep UP (not sideways, as in modern ants),
closing against the clypeus, a bristly pad on the front of the face; big compound eyes,
elbowed antennae, a slender mesosoma, a single-node waist, an oval gaster with a sting
and long legs. Glossy dark amber-brown with a darker gaster (colours from the amber
fossils are uncertain).
Faces -Y, pivot on the ground. Built with nh_ant.py.

Usage:
  blender --background --python tools/blender/haidomyrmex_cerberus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HellAnt.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ant  # noqa: E402
import nh_jur_kit as kit  # noqa: E402

BODY = (0.36, 0.17, 0.07)
GASTER = (0.16, 0.08, 0.04)
LEG = (0.42, 0.22, 0.10)
JAW = (0.24, 0.11, 0.05)
HORN = (0.30, 0.15, 0.07)

PARAMS = dict(
    head_w=0.10, head_l=0.15, head_h=0.11, head_pitch=-6.0, head_z=0.09,
    eye_r=0.03, eye_y=-0.05,
    mandible=0.05, mandible_teeth=0,
    scape=0.16, funiculus=0.26, fun_segs=10, club_segs=0,
    meso_len=0.38, meso_h=0.12, meso_w=0.85,
    waist="node", pet_h=0.06, pet_w=0.04,
    gaster_l=0.22, gaster_w=0.13, gaster_h=0.12, gaster_bands=4,
    sting=True, legs=1.1,
    head_col=BODY, meso_col=BODY, waist_col=BODY, gaster_col=GASTER,
    leg_col=LEG, antenna_col=BODY, mandible_col=JAW,
    gloss=0.55,
)


def extra(ant):
    p, mb = ant.p, ant.mb
    w, l, h = p["head_w"], p["head_l"], p["head_h"]
    jaw = nh_ant.shade(JAW, p["gloss"])
    # scythe-like mandibles: from the lower front of the head they run down and forward, then sweep
    # UP in front of the face, the tips reaching the clypeal pad (holotype BMNH P20182 side view;
    # H. scimitarus CT scan, Wikipedia)
    for sx in (-1, 1):
        pts = [ant.head_point(q) for q in ((sx * w * 0.38, -l * 0.78, -h * 0.55), (sx * w * 0.36, -l * 1.05, -h * 1.2),
                                           (sx * w * 0.32, -l * 1.55, -h * 1.2), (sx * w * 0.24, -l * 1.85, -h * 0.45),
                                           (sx * w * 0.15, -l * 1.72, h * 0.40), (sx * w * 0.08, -l * 1.36, h * 0.62))]
        smooth = [Vector(q) for q in kit.catmull([tuple(q) for q in pts], 4)]   # a smooth sickle curve
        rr = [0.032, 0.03, 0.026, 0.021, 0.013, 0.002]
        n = len(smooth) - 1
        rad = [rr[min(4, int(5 * i / n))] + (rr[min(5, int(5 * i / n) + 1)] - rr[min(4, int(5 * i / n))]) * (5 * i / n % 1.0)
               for i in range(n + 1)]
        rad[-1] = 0.0
        mb.add(nh.tube(smooth, rad, sides=8, scale_xy=(0.7, 1.0)), jaw)
    # the clypeus: a bristly pad on the front of the face that the jaws snap against, with a comb
    # of setae and two long trigger hairs (Wikipedia; holotype front view)
    hc = nh_ant.shade(HORN, p["gloss"])
    pad = ant.head_point((0, -l * 0.98, -h * 0.05))
    mb.add(nh.ellipsoid(tuple(pad), (w * 0.42, 0.022, h * 0.32), subdivisions=2), hc)
    for kx in range(7):
        for kz in range(2):
            a = ant.head_point((w * (-0.33 + 0.11 * kx), -l * 1.08, -h * (0.10 + 0.15 * kz)))
            mb.add(nh.tube([a, a + Vector((0, -0.028, -0.012))], [0.0028, 0.0], sides=3), hc)
    for sx in (-1, 1):
        a = ant.head_point((sx * w * 0.12, -l * 1.08, h * 0.12))
        mb.add(nh.tube([a, a + Vector((sx * 0.01, -0.07, 0.005))], [0.003, 0.0], sides=3), hc)


if __name__ == "__main__":
    nh_ant.run(PARAMS, "HellAnt", extra=extra)
