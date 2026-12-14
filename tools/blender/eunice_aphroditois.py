"""
Procedural Eunice aphroditois (the bobbit worm, a living eunicid bristle worm of warm seas,
usually about a metre long and sometimes up to three) for map colonies (Swim).

A very long, thick, many-segmented worm, iridescent purple-bronze with darker bands; just
behind the head a white ring. Its head carries five short, banded antennae above two
wide-open, scissor-like toothed jaws, ready to snap shut on a passing fish; red feathery
gills along the back of most segments. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/eunice_aphroditois.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EuniceAphroditois.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402

NAME = "EuniceAphroditois"
BODY = (0.36, 0.22, 0.24)
SHEEN = (0.52, 0.38, 0.46)
BRONZE = (0.56, 0.40, 0.22)
BELLY = (0.66, 0.50, 0.44)
RING = (0.95, 0.93, 0.88)
PARA = (0.46, 0.30, 0.28)
CHAETA = (0.80, 0.70, 0.50)
GILL = (0.56, 0.17, 0.15)          # dark red-brown, small (inconspicuous in photos)
JAW = (0.10, 0.07, 0.06)
ANT = (0.86, 0.80, 0.70)
SEG = 96                            # real worms have several hundred short segments


def color(t, s, up):
    if s == 4:
        return RING
    c = nh.lerp(BODY, SHEEN, 0.6 if s % 2 else 0.0)
    c = nh.lerp(c, BRONZE, 0.35 * t)
    return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def ant_col(co, n):
    """Five long antennae banded pale and dark (photos)."""
    k = 0.5 + 0.5 * math.sin(co.z * 260.0 + co.y * 120.0)
    return nh.lerp(ANT, (0.22, 0.16, 0.12), nh.smoothstep(0.35, 0.65, k))


def build():
    mb = nh.MeshBuilder()
    # lying straight, head just off the ground (the map's wriggle bends it)
    ctrl = [(0, -0.8, 0.02), (0, -0.62, 0.01), (0, -0.42, 0), (0, -0.12, 0), (0, 0.18, 0), (0, 0.46, 0), (0, 0.74, 0)]  # straight at rest: the map's wriggle bends it (mapUndulate)
    body = aw.worm_body(mb, ctrl, lambda t: 0.034 * (1 - 0.45 * t ** 1.5), SEG, color, flat=(1.0, 0.8),
                        pinch=0.1)
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.08, t1=0.99, length=0.5, chaetae=3, chaeta_len=0.8,
                 biramous=False, spread=40, chaeta_r=0.1)
    aw.gills(mb, body, GILL, 0.1, 0.8, length=0.6, filaments=2, r_frac=0.1)
    aw.eunicid_head(mb, body, BODY, JAW, ant_col=ant_col, antennae=5, ant_len=3.4, jaw_len=2.6,
                    jaw_open=0.8, jaw_r=0.4)
    return aw.centre(mb.to_object(NAME, roughness=0.3))


if __name__ == "__main__":
    aw.export(build, NAME)
