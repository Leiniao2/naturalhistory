"""
Procedural Esconites zelus (a Carboniferous jaw worm from the Mazon Creek beds of Illinois,
a few centimetres long, one of the few fossil eunicidan worms preserved with its body and
its whole jaw apparatus) for map colonies (Swim).

A slim, rounded worm of about thirty segments with small parapodia and bristle tufts, a
rounded head with three short antennae and a set of dark, hooked, toothed jaws pushed out
of the mouth. Tan-pink with darker segment bands. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/esconites_zelus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EsconitesZelus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402

NAME = "EsconitesZelus"
BODY = (0.74, 0.52, 0.40)
BAND = (0.56, 0.36, 0.28)
BELLY = (0.88, 0.72, 0.60)
PARA = (0.78, 0.56, 0.44)
CHAETA = (0.92, 0.84, 0.64)
JAW = (0.14, 0.09, 0.06)
SEG = 60
GILL = (0.72, 0.30, 0.26)


def color(t, s, up):
    c = nh.lerp(BODY, BAND, 0.45 if s % 2 else 0.0)
    return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def antennae(mb, body):
    """Five slender head appendages (3 antennae + 2 palps) arching forward and outward, the
    median longest (Auler's reconstruction in Wittry, Mazon Creek Fossil Fauna, fig. 7A.4)."""
    hp, (fwd, side, up), r = body.at(0.0)
    for x, L in ((-1, 2.4), (-0.5, 3.0), (0, 3.4), (0.5, 3.0), (1, 2.4)):
        b = hp - fwd * r * 0.25 + side * x * r * 0.7 + up * r * 0.5
        d0 = (-fwd * 0.6 + up * 0.6 + side * x * 0.5).normalized()
        d1 = (-fwd * 0.9 + up * 0.1 + side * x * 0.9).normalized()
        n = 6
        pts, rr, q = [], [], b.copy()
        for i in range(n):
            u = i / (n - 1)
            pts.append(q.copy())
            rr.append(r * 0.13 * (1 - 0.7 * u))
            q = q + d0.lerp(d1, u).normalized() * (r * L / (n - 1))
        rr[-1] = 0.0
        mb.add(nh.tube(pts, rr, sides=5), BELLY)


def anal_cirri(mb, body):
    """Two pairs of long, thin anal cirri at the pygidium ("several long hairs" at the rear)."""
    p, (fwd, side, up), r = body.at(1.0)
    back = -fwd if (body.at(1.0)[0] - body.at(0.95)[0]).dot(fwd) < 0 else fwd
    for sg in (-1, 1):
        for k, L in ((0, 0.16), (1, 0.09)):
            d = (back + side * sg * (0.25 + 0.25 * k) - up * 0.05).normalized()
            pts = [p + side * sg * 0.004, p + d * L * 0.5 + side * sg * 0.01, p + d * L]
            mb.add(nh.tube(pts, [0.005, 0.0035, 0.0], sides=4), BELLY)


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.55, 0.02), (0, -0.3, 0), (0, 0.0, 0), (0, 0.3, 0), (0, 0.56, 0)]  # straight at rest: the map's wriggle bends it (mapUndulate)
    # near-constant girth, only the last quarter tapering (eunicid; Auler fig. 7A.4 dorsal view)
    body = aw.worm_body(mb, ctrl, lambda t: 0.042 * (1 - 0.65 * nh.smoothstep(0.72, 1.0, t)), SEG, color,
                        sides=12, flat=(1.0, 0.85), pinch=0.12)
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.03, t1=0.99, length=0.55, chaetae=3, chaeta_len=1.1,
                 biramous=False, spread=45, chaeta_r=0.08)
    # comb-like (pectinate) branchiae standing above the parapodia over most of the body
    aw.gills(mb, body, GILL, 0.08, 0.88, length=0.75, filaments=3, r_frac=0.09)
    aw.eunicid_head(mb, body, BODY, JAW, ant_col=BELLY, antennae=0, jaw_len=1.9,
                    jaw_open=0.45, jaw_r=0.34)
    antennae(mb, body)
    anal_cirri(mb, body)
    return aw.centre(mb.to_object(NAME, roughness=0.45))


if __name__ == "__main__":
    aw.export(build, NAME)
