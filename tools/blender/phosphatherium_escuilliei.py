"""
Procedural Phosphatherium escuilliei (Ouled Abdoun phosphates, Morocco, early Eocene ~56-55 Ma)
for map colonies.

One of the oldest and smallest proboscideans: about 30 cm at the shoulder and ~17 kg, a body
roughly 60 cm long. Known from several near-complete skulls and jaws (Gheerbrant et al. 1996,
2005): a low, long skull with a long straight dorsal profile, strong sagittal and nuchal crests,
the nasal opening at the front (no trunk) and a high, wide nasal cavity suggesting a large,
mobile snout pad; small eyes; enlarged, procumbent but not ever-growing lower first incisors.
The body is not known: it is inferred from its relatives (Eritherium, Moeritherium, early
paenungulates) as a compact, pig/hyrax-like barrel on short legs with small hoof-like nails and
a short tail. Colour unknown: a brownish grey with a paler belly is used.

Rebuilt 2026-12 (model-iterate): the old shared nh_vg_proboscid blob is replaced by an own fused
body using the helpers of numidotherium_koholense.py, with the head after D. Visset's restoration
(Wikipedia) and the skulls. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/phosphatherium_escuilliei.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/PhosphatheriumEscuilliei.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402
from numidotherium_koholense import oriented, decimate, smooth_tube, lerp_table, Surface, Parts  # noqa: E402

SKIN = (0.36, 0.30, 0.25)       # brownish grey
SKIN_BACK = (0.27, 0.22, 0.18)  # darker back
SKIN_BELLY = (0.55, 0.48, 0.40)  # paler belly, throat and chin
LEGS_DARK = (0.24, 0.20, 0.17)
NOSE = (0.22, 0.17, 0.155)
EAR_INNER = (0.48, 0.38, 0.35)
IVORY = (0.92, 0.88, 0.76)
IVORY_BASE = (0.72, 0.62, 0.46)
NAIL = (0.30, 0.26, 0.22)

VOXEL = 0.0036
BODY_TRIS = 8000

LEGS = {
    "lf": (-0.068, -0.13, -0.025), "rf": (0.068, -0.13, 0.02),
    "lh": (-0.066, 0.165, 0.02), "rh": (0.066, 0.165, -0.025),
}
FOOT_R = {"front": 0.024, "hind": 0.025}

# long, straight back, a little higher at the hips (as in Moeritherium/hyraxes), round belly
SPINE = [(-0.215, 0.235, 0.045), (-0.19, 0.225, 0.075), (-0.14, 0.215, 0.088), (-0.05, 0.205, 0.095),
         (0.05, 0.205, 0.097), (0.14, 0.212, 0.092), (0.21, 0.215, 0.075), (0.255, 0.21, 0.045), (0.27, 0.205, 0.0)]
GIRTH = [(-0.21, 0.92), (-0.12, 1.0), (0.0, 1.12), (0.12, 1.10), (0.24, 1.0)]

MOUTH = [(-0.335, 0.208), (-0.37, 0.202), (-0.40, 0.198), (-0.425, 0.197)]


def torso(b):
    bm = smooth_tube([(0, y, z) for y, z, _r in SPINE], [r for _y, _z, r in SPINE], steps=4, sides=32)
    for v in bm.verts:
        v.co.x *= lerp_table(GIRTH, v.co.y)
    b.add(bm)
    b.add(oriented((0, 0.02, 0.15), (0.085, 0.16, 0.045)))              # belly
    b.add(oriented((0, 0.20, 0.215), (0.085, 0.07, 0.075)))             # rump
    for s in (-1, 1):
        b.add(oriented((s * 0.06, -0.13, 0.205), (0.04, 0.06, 0.07), pitch=-8))   # shoulder
        b.add(oriented((s * 0.06, 0.165, 0.20), (0.045, 0.07, 0.075), pitch=8))   # thigh


def leg(b, name):
    x, y, stride = LEGS[name]
    front = y < 0
    r_foot = FOOT_R["front" if front else "hind"]
    if front:
        pts = [(x * 0.95, y, 0.19), (x * 1.04, y + 0.01 + stride * 0.2, 0.13), (x, y + stride * 0.5, 0.085),
               (x, y + stride * 0.8, 0.04), (x, y + stride, 0.012), (x, y + stride, 0.0)]
        radii = [0.040, 0.030, 0.022, 0.019, r_foot * 0.85, r_foot * 0.9]
    else:
        pts = [(x * 0.95, y, 0.19), (x * 1.04, y - 0.025 + stride * 0.3, 0.125), (x, y + 0.012 + stride * 0.6, 0.07),
               (x, y + stride * 0.85, 0.032), (x, y + stride, 0.012), (x, y + stride, 0.0)]
        radii = [0.044, 0.030, 0.021, 0.019, r_foot * 0.85, r_foot * 0.9]
    b.add(smooth_tube(pts, radii, steps=3, sides=16))
    if not front:
        b.add(oriented((x * 1.02, y + 0.022 + stride * 0.7, 0.06), (0.014, 0.016, 0.016)))  # hock
    b.add(oriented((x, y + stride - 0.006, 0.01), (r_foot * 1.05, r_foot * 1.35, 0.013)))


def head(b):
    b.add(smooth_tube([(0, -0.17, 0.225), (0, -0.21, 0.24), (0, -0.25, 0.255), (0, -0.28, 0.26)],
                      [0.085, 0.07, 0.058, 0.05], steps=3, sides=20))
    b.add(oriented((0, -0.24, 0.19), (0.045, 0.05, 0.035)))                 # throat
    # long, low skull with a straight dorsal profile, crests behind
    b.add(oriented((0, -0.285, 0.262), (0.048, 0.06, 0.045), segments=22, rings=14))
    b.add(oriented((0, -0.265, 0.292), (0.018, 0.05, 0.014)))              # sagittal crest ridge
    b.add(smooth_tube([(0, -0.29, 0.265), (0, -0.34, 0.255), (0, -0.39, 0.24), (0, -0.425, 0.228)],
                      [0.042, 0.036, 0.03, 0.026], steps=3, sides=18, scale_xy=(1.0, 0.92)))   # muzzle
    for s in (-1, 1):
        b.add(oriented((s * 0.038, -0.30, 0.238), (0.02, 0.04, 0.02)))       # cheek arch
        b.add(oriented((s * 0.03, -0.29, 0.205), (0.024, 0.045, 0.03)))      # deep jaw
        b.add(oriented((s * 0.02, -0.38, 0.214), (0.017, 0.05, 0.016), pitch=6))  # lips
    # the big, mobile snout pad at the tip (high, wide nasal cavity)
    b.add(oriented((0, -0.430, 0.231), (0.023, 0.018, 0.021), pitch=-15, segments=18, rings=12))
    # lower jaw, slightly shorter than the snout
    b.add(smooth_tube([(0, -0.27, 0.205), (0, -0.33, 0.196), (0, -0.38, 0.192), (0, -0.415, 0.192)],
                      [0.03, 0.024, 0.018, 0.014], steps=3, sides=14, scale_xy=(1.1, 0.8)))


def tail(b):
    pts = [(0, 0.255, 0.245), (0, 0.28, 0.225), (0, 0.295, 0.195), (0, 0.30, 0.17)]
    b.add(smooth_tube(pts, [0.016, 0.012, 0.008, 0.004], steps=3, sides=8))


def sculpt(bm):
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        d = 0.0004 * noise.noise(p * 160.0) + 0.0006 * noise.noise(p * 30.0)
        # faint short-haired coat along the back and sides
        d += 0.0006 * nh.smoothstep(-0.2, 0.6, n.z) * noise.noise(p * Vector((200, 50, 200)))
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def skin_color(p, n):
    c = nh.lerp(SKIN, SKIN_BACK, 0.7 * nh.smoothstep(0.2, 0.8, n.z) * nh.smoothstep(0.22, 0.28, p.z))
    belly = nh.smoothstep(-0.1, -0.7, n.z) * nh.smoothstep(0.24, 0.16, p.z)
    c = nh.lerp(c, SKIN_BELLY, 0.65 * belly)
    chin = nh.smoothstep(-0.30, -0.36, p.y) * nh.smoothstep(0.215, 0.195, p.z)
    c = nh.lerp(c, SKIN_BELLY, 0.5 * chin)
    c = nh.lerp(c, LEGS_DARK, 0.6 * nh.smoothstep(0.10, 0.02, p.z))
    pad = nh.smoothstep(-0.42, -0.44, p.y)
    c = nh.lerp(c, NOSE, 0.85 * pad)
    m = noise.noise(p * 30.0) * 0.07 + noise.noise(p * 120.0) * 0.04
    return tuple(max(0.0, v * (1.0 + m)) for v in c)


def ear(mb, surf, s):
    """Small, round, cupped ear at the back of the head (Visset restoration)."""
    root, n = surf.hit((s * 0.2, -0.255, 0.29), (-s, 0, 0))
    L, W = 0.022, 0.021
    bm = nh.uv_ellipsoid((0, 0, 0), (W, L, 0.005), segments=16, rings=10)
    for v in bm.verts:
        u, w = v.co.x / W, v.co.y / L
        if v.co.z > 0:
            v.co.z -= 0.006 * max(0.0, 1.0 - (u * u + w * w) * 1.1)
        v.co.y += L * 0.85
    rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Rotation(math.radians(s * 35), 4, "Y"))
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 35), 4, "Z"))
    nh.transform(bm, Matrix.Translation(root - n * 0.003))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, nn):
        inner = nh.smoothstep(0.0, 0.6, nn.x * s * -0.3 - nn.y * 0.9 + 0.1)
        return nh.lerp(skin_color(co, nn), EAR_INNER, inner * 0.7)
    mb.add(bm, color)


def incisors(mb):
    """The enlarged, procumbent lower first incisors jutting from the chin."""
    for s in (-1, 1):
        base = Vector((s * 0.006, -0.412, 0.196))
        pts = [base, base + Vector((s * 0.001, -0.008, 0.002)), base + Vector((s * 0.0015, -0.015, 0.005)),
               base + Vector((s * 0.002, -0.019, 0.008))]
        col = nh.horn_gradient(pts[0], pts[-1], nh.contrast(IVORY_BASE, SKIN, 0.3), IVORY, start=0.3)
        mb.add(smooth_tube(pts, [0.0032, 0.003, 0.0024, 0.0], steps=3, sides=8), col, alpha=nh.IVORY_ALPHA)


def build():
    b = Parts()
    torso(b)
    for name in LEGS:
        leg(b, name)
    head(b)
    tail(b)
    fused = b.fuse(voxel=VOXEL, smooth=8, smooth_factor=0.5)
    sculpt(fused)
    fused = decimate(fused, BODY_TRIS)
    surf = Surface(fused)
    mb = nh.MeshBuilder()
    for s in (-1, 1):
        ear(mb, surf, s)
    incisors(mb)
    mb.add(fused, skin_color)
    for name, (x, y, stride) in LEGS.items():
        r = FOOT_R["front" if y < 0 else "hind"]
        for k in range(4):
            a = math.radians(-45 + k * 30)
            cx, cy = x + math.sin(a) * r * 0.95, y + stride - 0.006 - math.cos(a) * r * 1.3
            mb.add(oriented((cx, cy, 0.006), (0.0065, 0.0055, 0.0055), yaw=math.degrees(a), segments=8, rings=5), NAIL)
    obj = mb.to_object("PhosphatheriumEscuilliei", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


FACE = dict(
    eye=dict(at=(0.035, -0.335, 0.268), out=(1, -0.3, 0.35), r=0.0078, sink=0.6, lid=0.35, brow=0.4, bulge=0.1,
             iris=(0.30, 0.19, 0.09), skin=(0.33, 0.27, 0.23)),
    nostrils=dict(at=(0.009, -0.449, 0.235), out=(0.3, -1.0, 0.1), r=0.0055, depth=0.9, shape=(0.6, 0.45, 0.95)),
    lip=dict(path=MOUTH, depth=0.002, width=0.002, x_min=0.006, col=(0.12, 0.09, 0.08)),
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, "PhosphatheriumEscuilliei", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
