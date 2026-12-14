"""
Procedural Websteroprion armstrongi (a giant Devonian jaw worm, a eunicid-like bristle worm
known from its jaws, which were up to a centimetre long; the whole animal was probably
over a metre long) for map colonies (Swim).

A long, thick, many-segmented worm like today's bobbit worms: a rounded head with a few
short antennae and a pair of big, curved, toothed black jaws thrust out of the mouth, a
body of many segments with short parapodia, bristle tufts and red gill tufts on the front
half, tapering to a slender tail. Iridescent dark bronze-brown above, paler below.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/websteroprion_armstrongi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/WebsteroprionArmstrongi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402

NAME = "WebsteroprionArmstrongi"
BODY = (0.36, 0.24, 0.22)
SHEEN = (0.56, 0.44, 0.30)
BELLY = (0.66, 0.50, 0.42)
COLLAR = (0.86, 0.80, 0.70)
ANT_DARK = (0.16, 0.11, 0.09)
PARA = (0.50, 0.36, 0.26)
CHAETA = (0.80, 0.72, 0.50)
GILL = (0.56, 0.16, 0.13)
JAW = (0.08, 0.06, 0.05)
SEG = 96


def color(t, s, up):
    c = nh.lerp(BODY, SHEEN, 0.5 if s % 2 else 0.0)
    if s == 4:  # pale collar ring of the bobbit worm
        c = COLLAR
    return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def banded(origin, step):
    """Ringed antennae: alternate dark/pale bands by distance from the head."""
    def fn(co, nrm):
        return ANT_DARK if int((co - origin).length / step) % 2 else SHEEN
    return fn


def antennae(mb, body):
    """Five erect, ringed head appendages (3 antennae + 2 palps), raised and arching forward like
    a bobbit worm's, the median one longest."""
    hp, (fwd, side, up), r = body.at(0.0)
    for k, (x, L) in enumerate(((-1, 2.6), (-0.5, 3.4), (0, 4.0), (0.5, 3.4), (1, 2.6))):
        b = hp - fwd * r * 0.25 + side * x * r * 0.75 + up * r * 0.55
        d0 = (up * 1.0 - fwd * 0.25 + side * x * 0.45).normalized()
        d1 = (up * 0.5 - fwd * 0.9 + side * x * 0.5).normalized()
        n = 7
        pts, rr = [], []
        q = b.copy()
        for i in range(n):
            u = i / (n - 1)
            pts.append(q.copy())
            rr.append(r * 0.15 * (1 - 0.75 * u))
            q = q + d0.lerp(d1, u).normalized() * (r * L / (n - 1))
        rr[-1] = 0.0
        mb.add(nh.tube(pts, rr, sides=6), banded(b, r * 0.5))


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.75, 0.04), (0, -0.5, 0), (0, -0.2, 0), (0, 0.12, 0), (0, 0.42, 0), (0, 0.7, 0)]  # straight at rest: the map's wriggle bends it (mapUndulate)
    # near-constant girth, only the last fifth tapering (bobbit worm), slightly flat below
    body = aw.worm_body(mb, ctrl, lambda t: 0.040 * (1 - 0.6 * nh.smoothstep(0.7, 1.0, t)), SEG, color,
                        sides=12, flat=(1.0, 0.82), pinch=0.12)
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.03, t1=0.99, length=0.5, chaetae=3, chaeta_len=0.8,
                 biramous=False, spread=40, chaeta_r=0.1, every=2)
    # short red comb gills lying along the back from segment ~6 over most of the body
    aw.gills(mb, body, GILL, 0.06, 0.85, length=0.38, filaments=2, r_frac=0.1)
    aw.eunicid_head(mb, body, BODY, JAW, antennae=0, jaw_len=2.4, jaw_open=0.6, jaw_r=0.42)
    antennae(mb, body)
    return aw.centre(mb.to_object(NAME, roughness=0.3))


if __name__ == "__main__":
    aw.export(build, NAME)
