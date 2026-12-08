"""
Procedural Eciton burchellii soldier (Burchell's army ant, Central and South American
rainforests) walking, for map colonies.

The soldier caste that guards the raiding columns: a big, pale cream-yellow head with only
tiny single-facet eyes (army ants are almost blind), and enormous, smooth, sickle-shaped
mandibles curving up and back into hooks - too specialised to eat with, they are for stabbing
attackers. Behind it an amber-brown, slim, spineless mesosoma on long legs, a two-segment
waist (petiole and postpetiole) and a glossy dark amber gaster with a sting.
Built with tools/blender/nh_ant.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eciton_burchellii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EcitonArmyAnt.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ant  # noqa: E402
from mathutils import Vector  # noqa: E402

HEAD = (0.86, 0.72, 0.42)
BODY = (0.55, 0.28, 0.10)
GASTER = (0.42, 0.20, 0.08)
LEG = (0.66, 0.40, 0.18)
MANDIBLE = (0.78, 0.50, 0.22)

PARAMS = dict(
    head_w=0.135, head_l=0.150, head_h=0.095, head_heart=0.35, head_pitch=4.0,
    eye_r=0.010, eye_y=-0.25,
    mandible=0.5, mandible_teeth=0,
    scape=0.17, funiculus=0.22, fun_segs=11, club_segs=0, ant_r=0.011,
    meso_len=0.36, meso_h=0.11, meso_w=0.85, groove=0.20,
    waist="two", pet_h=0.050, pet_w=0.040, post_w=0.050,
    gaster_l=0.18, gaster_w=0.12, gaster_h=0.105,
    sting=True, legs=1.25, knee_rise=0.14,
    head_col=HEAD, meso_col=BODY, waist_col=BODY, gaster_col=GASTER,
    leg_col=LEG, antenna_col=(0.55, 0.32, 0.12), mandible_col=MANDIBLE,
    gloss=0.6,
)


def sickles(ant):
    """The soldier's long hooked mandibles: forward and out, then curving up and back in."""
    p = ant.p
    w, l, h = p["head_w"], p["head_l"], p["head_h"]
    col = nh_ant.shade(MANDIBLE, 0.7)
    for s in (-1, 1):
        local = [(s * w * 0.45, -l * 0.85, -h * 0.35), (s * w * 0.85, -l * 1.6, -h * 0.15),
                 (s * w * 0.95, -l * 2.3, h * 0.25), (s * w * 0.55, -l * 2.65, h * 0.75),
                 (s * w * 0.15, -l * 2.5, h * 0.95)]
        pts = [ant.head_point(q) for q in local]
        mb_pts, radii = [], []
        for i in range(len(pts) - 1):
            for k in range(4):
                mb_pts.append(pts[i].lerp(pts[i + 1], k / 4))
        mb_pts.append(pts[-1])
        n = len(mb_pts)
        radii = [0.034 * (1 - i / (n - 1)) ** 0.6 + 0.003 for i in range(n)]
        radii[-1] = 0.0
        root, tip = mb_pts[0], mb_pts[-1]

        def grad(co, n, root=root, tip=tip):
            t = min(1.0, (Vector(co) - root).length / max((tip - root).length, 1e-6))
            return nh.lerp(col(co, n), (0.30, 0.12, 0.04), nh.smoothstep(0.3, 1.0, t))
        ant.mb.add(nh.tube(mb_pts, radii, sides=8), grad)


if __name__ == "__main__":
    nh_ant.run(PARAMS, "EcitonArmyAnt", extra=sickles)
