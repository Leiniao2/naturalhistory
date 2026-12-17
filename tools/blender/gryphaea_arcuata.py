"""
Procedural Gryphaea arcuata (Early Jurassic oyster, Europe) for map colonies.

The "Devil's toenail": an oyster about 5-10 cm long whose thick, heavy left valve grew in a
tight, curling hook like a giant toenail, while the right valve was a small, flat lid
sitting in its mouth. Instead of cementing itself to rock like most oysters, it lay free on
soft mud, the curved weight keeping its opening clear of the sediment, and filtered plankton.
Grey-buff shell with rough growth lines; the lid darker. Fixed style: pivot on the sea
floor, faces -Y.

Usage:
  blender --background --python tools/blender/gryphaea_arcuata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Gryphaea.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_ord_echino as ech  # noqa: E402
import nh_ammonite as am  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SHELL = (0.70, 0.66, 0.56)
SHELL_DARK = (0.48, 0.44, 0.36)
LID = (0.42, 0.38, 0.32)
FLESH = (0.82, 0.70, 0.58)


def shell_col(co, n):
    g = 0.5 + 0.5 * math.sin(Vector((co.y, co.z)).length * 90 + noise.noise(co * 8) * 2)
    c = nh.lerp(SHELL, SHELL_DARK, 0.5 * nh.smoothstep(0.6, 0.95, g))
    return nh.lerp(c, SHELL_DARK, 0.3 * nh.smoothstep(0.3, 0.7, noise.noise(co * 12)))


# The left valve as Raup's coiled cone: the commissure outline (an elongate oval touching the
# hinge axis at the beak) swept about the hinge axis while shrinking exponentially back towards
# the beak, so the valve curls down, round under the body and up over the hinge (the "toenail").
THETA = 1.6 * math.pi           # how far the beak coils back from the commissure
APEX = 0.17                     # beak size as a fraction of the commissure
KCOIL = math.log(1.0 / APEX) / THETA
COMM_L, COMM_W = 0.62, 0.44     # commissure length (away from the hinge) and width (Arkell / Hallam)


def outline(t):
    """Commissure oval in (x across, r away from the hinge axis), beak at r = 0, with the
    shallow posterior sulcus pulling in one side."""
    a = t * math.tau
    r = COMM_L * 0.5 * (1 - math.cos(a))
    x = COMM_W * 0.5 * math.sin(a) * (1 - 0.12 * nh.smoothstep(0.3, 0.9, r / COMM_L) * (1 if math.sin(a) > 0 else 0))
    return x, r


def valve_rings(n_s=30):
    rings, cols = [], []
    steps = 96
    for i in range(steps + 1):
        f = i / steps
        th = -THETA * (1 - f)
        sc = math.exp(KCOIL * th)
        g = (f * 26.0) % 1.0                          # rough concentric growth lamellae
        lam = 1.0 + 0.035 * nh.smoothstep(0.75, 1.0, g) * nh.smoothstep(0.15, 0.4, f)
        ring, cs = [], []
        for k in range(n_s):
            x, r = outline(k / n_s)
            r *= sc * lam
            x *= sc * lam
            ring.append(Vector((x, r * math.cos(th), r * math.sin(th))))
            c = nh.lerp(SHELL, SHELL_DARK, 0.55 * nh.smoothstep(0.75, 1.0, g))
            cs.append(nh.lerp(c, SHELL_DARK, 0.25 * nh.smoothstep(0.3, 0.7, noise.noise(Vector((x, r, f)) * 9))))
        rings.append(ring)
        cols.append(cs)
    # thick rim, then the small flat right valve sunk into the mouth like a lid
    last = rings[-1]
    c0 = sum(last, Vector()) / len(last)
    for shrink, drop, col in ((0.95, 0.012, SHELL), (0.9, 0.03, LID)):
        rings.append([c0 + (p - c0) * shrink - Vector((0, 0, drop)) for p in last])
        cols.append([col] * len(last))
    return rings, cols


def one(mb, at, yaw, scale, tilt=0.0):
    """One shell lying on its heavy left valve, commissure (and lid) facing up."""
    from mathutils import Matrix
    rings, cols = valve_rings()
    bm = am.grid_mesh(rings, cols, cap_start=False, cap_end=True)
    m = (Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tilt, 4, "Y") @
         Matrix.Rotation(math.radians(-24), 4, "X") @ Matrix.Translation((0, -COMM_L * 0.5, 0)) @ Matrix.Scale(scale, 4))
    nh.transform(bm, m)
    mb.add(bm, None)


def build():
    mb = nh.MeshBuilder()
    one(mb, (0.0, 0.0, 0.0), 0.0, 1.0)
    one(mb, (0.5, 0.35, -0.05), 2.2, 0.62, 0.15)
    one(mb, (-0.48, 0.4, -0.06), -2.0, 0.52, -0.2)
    return ech._finish(mb, "Gryphaea", roughness=0.7)


if __name__ == "__main__":
    nh.run(build, "Gryphaea", ground=None, background=(0.05, 0.15, 0.18), views=((35, 30), (-90, 5), (30, 70)))
