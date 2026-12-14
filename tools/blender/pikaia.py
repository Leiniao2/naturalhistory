"""
Procedural low-poly Pikaia gracilens (Burgess Shale, Cambrian), an early chordate.

An eel-like, laterally flattened animal about 4 cm long: a small head bearing a pair of
slender tentacles, a row of tiny gill openings behind it, zig-zag (chevron) muscle blocks
(myomeres) along the flanks and the dark line of the notochord, and a low fin fold along the
back running into a paddle-shaped tail fin. Translucent olive-tan. Faces -Y, pivot at the body
centre (Swim). Straight along Y so the map's body wave can bend it.

Usage:
  blender --background --python tools/blender/pikaia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pikaia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402

BACK = (0.60, 0.58, 0.52)
BELLY = (0.86, 0.84, 0.78)
MYOMERE = (0.40, 0.38, 0.34)
CORD = (0.44, 0.38, 0.46)
GUT = (0.42, 0.34, 0.26)
APPENDAGE = (0.62, 0.22, 0.20)
FIN = (0.80, 0.80, 0.74)
TENTACLE = (0.66, 0.62, 0.54)


def half_depth(t):
    """Lanceolate side profile (Conway Morris & Caron 2012; Mussini et al. 2024): blunt small
    head, deepest at ~40% of length (depth ~0.15 L), tapering to a pointed tail."""
    u = min(1.0, max(0.0, t)) ** 0.8
    return 0.075 * math.sin(math.pi * u) ** 0.8 + 0.006 * (1.0 - t)


def build():
    mb = nh.MeshBuilder()
    n = 200
    pts, radii = [], []
    for i in range(n + 1):
        t = i / n
        pts.append((0.0, -0.5 + t, 0.0))
        radii.append(half_depth(t))
    radii[-1] = 0.0

    def col(co, nrm):
        t = co.y + 0.5
        h = max(half_depth(t), 1e-3)
        zr = co.z / h
        c = nh.lerp(BELLY, BACK, nh.smoothstep(-0.5, 0.4, zr))
        if 0.06 < t < 0.97:
            # myomeres: closely spaced, gently sigmoidal vertical bands
            ph = (co.y - 0.25 * h * math.sin(zr * 1.6)) / 0.02
            band = nh.smoothstep(0.55, 1.0, 0.5 + 0.5 * math.cos(ph * math.tau))
            c = nh.lerp(c, MYOMERE, 0.55 * band)
            c = nh.lerp(c, CORD, 0.5 * math.exp(-((zr - 0.35) / 0.08) ** 2))
            c = nh.lerp(c, GUT, 0.35 * math.exp(-((zr + 0.4) / 0.12) ** 2) * nh.smoothstep(0.1, 0.2, t))
        return c

    mb.add(nh.tube(pts, radii, sides=18, scale_xy=(0.36, 1.0)), col)
    # continuous median fin fold round the posterior half, meeting at the pointed tail
    top, bot = [], []
    for i in range(25):
        t = 0.42 + 0.58 * i / 24
        f = 0.014 * nh.smoothstep(0.42, 0.72, t) * (1.0 - 0.45 * nh.smoothstep(0.9, 1.0, t))
        top.append((half_depth(t) * 0.85 + f, -0.5 + t))
        bot.append((-(half_depth(t) * 0.85 + f * 0.8), -0.5 + t))
    outline = top + [(0.0, 0.515)] + bot[::-1]
    fin = nh.flat_panel([(z, y, 0) for (z, y) in outline], thickness=0.003)
    nh.transform(fin, nh.Matrix.Rotation(math.radians(-90), 4, "Y"))
    mb.add(fin, FIN, smooth=False)
    # paired row of short pharyngeal appendages behind the head (Mussini et al. 2024)
    for k in range(9):
        y = -0.47 + k * 0.011
        t = y + 0.5
        h = half_depth(t)
        for s in (-1, 1):
            x0 = s * 0.30 * h
            z0 = 0.35 * h
            app = [(x0, y, z0), (x0 + s * 0.006, y + 0.006, z0 + 0.010), (x0 + s * 0.010, y + 0.016, z0 + 0.024)]
            mb.add(nh.tube(app, [0.0028, 0.002, 0.0], sides=5), APPENDAGE)
    # two slender head tentacles curving forward and out
    for s in (-1, 1):
        ten = [(s * 0.004, -0.497, 0.006), (s * 0.014, -0.525, 0.012), (s * 0.026, -0.55, 0.012), (s * 0.034, -0.57, 0.006)]
        mb.add(nh.tube(ten, [0.003, 0.0024, 0.0018, 0.0], sides=5), TENTACLE)
    return ec.centre(mb.to_object("Pikaia", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "Pikaia")
