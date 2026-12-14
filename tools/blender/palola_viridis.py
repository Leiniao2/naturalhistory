"""
Procedural Palola viridis (the palolo worm, a living eunicid bristle worm of Pacific coral
reefs, about 30-40 cm long) for map colonies (Swim).

A long, slender worm shown at spawning time: the front part, which stays hidden in the
reef rock, is reddish-brown with a small head, short antennae and small jaws; the back
part is the epitoke, a ribbon of many thin segments packed with eggs or sperm, blue-green
(female) with a dark eyespot on the underside of each segment, which breaks off and swims
up to the surface in the yearly spawning swarm. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/palola_viridis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalolaViridis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402

NAME = "PalolaViridis"
FRONT = (0.52, 0.26, 0.20)
FRONT_B = (0.62, 0.36, 0.26)
EPI = (0.26, 0.58, 0.48)
EPI_B = (0.18, 0.46, 0.40)
BELLY = (0.78, 0.66, 0.56)
EPI_BELLY = (0.50, 0.72, 0.62)
PARA = (0.56, 0.34, 0.26)
PARA_E = (0.34, 0.62, 0.52)
CHAETA = (0.88, 0.82, 0.66)
JAW = (0.12, 0.08, 0.06)
EYE = (0.06, 0.05, 0.08)
SEG = 70
SPLIT = 0.4


def color(t, s, up):
    if t < SPLIT:
        c = nh.lerp(FRONT, FRONT_B, 0.5 if s % 2 else 0.0)
        return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))
    c = nh.lerp(EPI, EPI_B, 0.5 if s % 2 else 0.0)
    return nh.lerp(EPI_BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.8, 0), (0, -0.55, 0), (0, -0.25, 0), (0, 0.05, 0), (0, 0.35, 0), (0, 0.62, 0), (0, 0.82, 0)]  # straight at rest: the map's wriggle bends it (mapUndulate)
    body = aw.worm_body(mb, ctrl, lambda t: 0.03 * ((1 - 0.2 * t) if t < SPLIT else 0.82 * (1 - 0.4 * t ** 2)),
                        SEG, color, flat=(1.0, 0.7), pinch=0.18)
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.03, t1=SPLIT, length=0.6, chaetae=3, chaeta_len=1.0,
                 biramous=False, chaeta_r=0.1)
    aw.parapodia(mb, body, PARA_E, CHAETA, t0=SPLIT, t1=0.99, length=0.8, chaetae=3, chaeta_len=1.4,
                 biramous=False, chaeta_r=0.1)
    for s in range(body.segments):        # ventral eyespots of the epitoke
        t = body.seg_t(s)
        if t < SPLIT + 0.02:
            continue
        p, (fwd, side, up), r = body.at(t)
        mb.add(nh.uv_ellipsoid(p - up * r * 0.62, (r * 0.28, r * 0.22, r * 0.12), 6, 4), EYE)
    aw.eunicid_head(mb, body, FRONT, JAW, ant_col=FRONT_B, antennae=3, ant_len=1.4, jaw_len=1.0,
                    jaw_open=0.2, jaw_r=0.25)
    return aw.centre(mb.to_object(NAME, roughness=0.4))


if __name__ == "__main__":
    aw.export(build, NAME)
