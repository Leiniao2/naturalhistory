"""
Procedural Castorocauda lutrasimilis (Middle Jurassic docodont, Daohugou beds, Inner Mongolia)
for map colonies.

A semi-aquatic mammaliaform about 45 cm long and the largest Jurassic mammal relative known
when described (2006): an otter-like body with dense fur (hair impressions are preserved),
sprawling, webbed limbs built for swimming and digging, a long, low head with seal-like
fish-catching teeth, and a broad, flat, beaver-like tail covered in scales toward its tip.
Dark brown fur, paler throat and belly, grey scaly tail. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/castorocauda_lutrasimilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Castorocauda.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

FUR = (0.26, 0.18, 0.12)
BELLY = (0.66, 0.54, 0.40)
TAIL = (0.32, 0.30, 0.27)
SCALE_LINE = (0.18, 0.17, 0.15)
NOSE = (0.10, 0.08, 0.07)


def fur(co, n):
    c = nh.lerp(BELLY, FUR, nh.smoothstep(-0.5, 0.2, n.z))
    m = noise.noise((co.x * 50, co.y * 110, co.z * 50))
    return tuple(v * (1 + 0.15 * m) for v in c)


def tail_col(co, n):
    s = math.sin(co.y * 90) * math.sin(co.x * 90)
    return SCALE_LINE if abs(s) < 0.12 else TAIL


def build():
    H = 0.095   # low-slung: short sprawling limbs, belly close to the ground
    rows = [(0, 0.32, H, 0.035, 0.03), (0, 0.22, H + 0.01, 0.1, 0.078), (0, 0.05, H + 0.02, 0.125, 0.093),
            (0, -0.12, H + 0.02, 0.113, 0.088), (0, -0.25, H + 0.03, 0.065, 0.06), (0, -0.33, H + 0.035, 0.06, 0.05),
            (0, -0.42, H + 0.025, 0.04, 0.035), (0, -0.49, H + 0.015, 0.02, 0.018), (0, -0.51, H + 0.012, 0, 0)]
    spine = kit.Spine(rows)
    fused = [spine.mesh(sides=18)]
    claws = []
    for sx in (1, -1):
        for y, st in ((-0.18, 0.04 * sx), (0.18, -0.04 * sx)):
            top = Vector((sx * 0.07, y, H))
            el = Vector((sx * 0.17, y + st, H * 0.62))
            ft = Vector((sx * 0.2, y + st - 0.03, 0.012))
            fused.append(kit.limb([top, el, ft], [0.04, 0.026, 0.018], sides=8))
            # webbed paddle foot
            fused.append(nh.ellipsoid((ft.x + sx * 0.01, ft.y - 0.035, 0.01), (0.035, 0.045, 0.01), subdivisions=2))
            for k in range(5):
                a = (k - 2) * 0.3
                d = Vector((math.sin(a) * sx * 0.6, -math.cos(a), 0)).normalized()
                b = Vector((ft.x + sx * 0.01, ft.y - 0.035, 0.012)) + d * 0.04
                claws.append((b, b + d * 0.015, 0.004))
    fused.append(nh.tube([(0, 0.2, H + 0.01), (0, 0.3, H - 0.005), (0, 0.38, H - 0.018)], [0.07, 0.045, 0.028], sides=14, scale_xy=(1.0, 0.75)))
    body = kit.fuse_parts(fused, 0.008, 9000)
    mb = nh.MeshBuilder()
    mb.add(body, fur)
    # broad, flat, beaver-like tail: a lens-section paddle (thick along the midline, thin at
    # the rim), broadest past its middle with a rounded tip, scaly toward the tip
    ys, ws = [], []
    for i in range(15):
        t = i / 14
        ys.append((0.0, 0.27 + 0.45 * t, H - 0.012 - 0.05 * t))
        ws.append(0.03 + 0.068 * math.sin(min(t / 0.62, 1.0) * math.pi * 0.5) * (1 - nh.smoothstep(0.7, 1.0, t) * 0.75) if t < 0.999 else 0.0)
    mb.add(nh.tube(ys, ws, sides=20, scale_xy=(1.0, 0.24)), tail_col)
    # face (eyes, nose, mouth, ears, whiskers): FACE below, applied by nh_face_post
    kit.claws(mb, claws, (0.5, 0.45, 0.4))
    return kit.finish(mb, "Castorocauda")


# Face (2026-12 face rework): otter-like (closest look-alike; the Daohugou fossil keeps fur and
# the long tapering snout): small eyes set high in the side under a low brow, a broad dark nose
# pad with side nostrils, a lip line along the muzzle, small cupped round ears low behind the
# eyes, and pale whiskers. Model units: H = 0.095 body line, snout tip at y -0.512.
FACE = dict(
    eye=dict(at=(0.036, -0.405, 0.142), out=(1, -0.25, 0.55), r=0.0075, sink=0.45, lid=0.2, brow=0.45,
             iris=(0.06, 0.04, 0.03), skin=FUR),
    sculpt=[((0.0, -0.49, 0.112), (0.03, 0.03, 0.02), 0.004, (0, 0, 1)),        # fuller nose pad mound
            ((0.03, -0.44, 0.11), (0.02, 0.05, 0.02), 0.004, (1, 0, 0)),        # broad whisker pads
            ((0.03, -0.375, 0.115), (0.02, 0.03, 0.025), 0.003, (1, 0, 0))],     # cheeks
    nostrils=dict(at=(0.0065, -0.503, 0.111), out=(0.5, -1, 0.35), r=0.0032, depth=0.8),
    lip=dict(path=[(-0.43, 0.097), (-0.46, 0.0975), (-0.49, 0.0995), (-0.505, 0.102), (-0.515, 0.104)],
             width=0.0025, depth=0.002, col=(0.10, 0.07, 0.05)),
    paint=[((0.0, -0.503, 0.108), (0.018, 0.014, 0.014), (0.05, 0.04, 0.04)),
           ((0.03, -0.45, 0.095), (0.035, 0.07, 0.018), BELLY, 0.85),
           ((0.0, -0.45, 0.086), (0.035, 0.065, 0.012), BELLY, 1.0)],   # pale chin and lips
    whiskers=[dict(at=(0.024, -0.47, 0.108), n=5, length=0.04, r=0.0007, col=(0.82, 0.78, 0.70), fan=0.8, droop=0.15)],
    ears=[dict(base=(0.043, -0.335, 0.158), up=(0.6, 0.25, 1), open=(1, -0.5, 0.1), length=0.024, width=0.011,
               cup=0.55, coat=FUR, inner=(0.40, 0.28, 0.22))],
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, "Castorocauda", ground=(0.33, 0.42, 0.24), views=((35, 22), (-90, 6), (25, 65)))
