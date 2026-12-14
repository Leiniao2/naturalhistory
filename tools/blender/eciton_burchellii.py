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

HEAD = (0.88, 0.70, 0.40)
BODY = (0.55, 0.28, 0.10)
GASTER = (0.46, 0.24, 0.09)
LEG = (0.60, 0.34, 0.14)
MANDIBLE = (0.78, 0.50, 0.22)

PARAMS = dict(
    # soldier head: as deep as it is long (near-globular in profile, AntWeb CASENT0009218),
    # broad and heart-shaped from above with a deep posterior median notch
    head_w=0.150, head_l=0.150, head_h=0.135, head_heart=0.70, head_pitch=5.0, head_z=0.150,
    neck=0.92,
    eye_r=0.009, eye_y=-0.20,
    mandible=0.18, mandible_teeth=0,
    scape=0.20, funiculus=0.26, fun_segs=11, club_segs=0, ant_r=0.010,
    meso_len=0.38, meso_h=0.105, meso_w=0.80, groove=0.18,
    waist="two", pet_h=0.050, pet_w=0.040, post_w=0.048,
    gaster_l=0.150, gaster_w=0.110, gaster_h=0.098, gaster_bands=4,
    band_col=tuple(x * 0.82 for x in GASTER),
    sting=True, legs=1.30, knee_rise=0.15,
    head_col=HEAD, meso_col=BODY, waist_col=BODY, gaster_col=GASTER,
    leg_col=LEG, scape_col=(0.50, 0.28, 0.11), antenna_col=(0.45, 0.24, 0.09), mandible_col=MANDIBLE,
    gloss=0.6,
)

MAND_BASE = (0.36, 0.15, 0.06)   # dark reddish-brown at the root
MAND_TIP = (0.10, 0.04, 0.02)    # almost black hooks


def sickles(ant):
    """The soldier's long ice-tong mandibles (~1.6x the head length): from the lower front
    corners of the head forward and down, then the distal third curves up, back and inward
    into a hook whose tips nearly meet (head-on AntWeb photo, live photos)."""
    p = ant.p
    w, l, h = p["head_w"], p["head_l"], p["head_h"]
    for s in (-1, 1):
        local = [(s * w * 0.40, -l * 0.78, -h * 0.50), (s * w * 0.62, -l * 1.35, -h * 0.76),
                 (s * w * 0.68, -l * 1.95, -h * 0.90), (s * w * 0.55, -l * 2.45, -h * 0.80),
                 (s * w * 0.28, -l * 2.62, -h * 0.52), (s * w * 0.07, -l * 2.45, -h * 0.30)]
        pts = [ant.head_point(q) for q in local]
        # smooth Catmull-Rom through the control points
        mb_pts = []
        ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
        for i in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
            for k in range(5):
                t = k / 5
                mb_pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                     + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        mb_pts.append(pts[-1])
        n = len(mb_pts)
        radii = [0.020 * (1 - i / (n - 1)) ** 0.45 + 0.002 for i in range(n)]
        radii[0] = 0.024
        radii[-1] = 0.0
        root = mb_pts[0]
        arc = [0.0]
        for a, b in zip(mb_pts, mb_pts[1:]):
            arc.append(arc[-1] + (b - a).length)

        def grad(co, nrm, root=root, total=arc[-1]):
            t = min(1.0, (Vector(co) - root).length / max(total * 0.75, 1e-6))
            base = nh.lerp(MAND_BASE, MAND_TIP, nh.smoothstep(0.2, 0.9, t))
            return nh_ant.shade(base, 0.7)(co, nrm)
        ant.mb.add(nh.tube(mb_pts, radii, sides=10, scale_xy=(0.85, 1.0)), grad)
        print(f"mandible lowest z {min(q.z for q in mb_pts):.3f} (hip {ant.hip:.3f})")


if __name__ == "__main__":
    nh_ant.run(PARAMS, "EcitonArmyAnt", extra=sickles)
