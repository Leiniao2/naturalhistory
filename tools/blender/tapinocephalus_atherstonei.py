"""
Procedural Tapinocephalus atherstonei (Middle Permian tapinocephalid dinocephalian, ~3 m) for
map colonies.

The "humble-head" of the Karoo, one of the largest plant-eaters of its time (1.5-2 tonnes): a
stocky barrel body on short, sturdy, semi-sprawling limbs (forelimbs bowed out at the elbows,
hind limbs more upright), shoulders carried higher than the hips, a short thick neck and a short
tail. The head is short and very tall: a heavily pachyostotic skull roof - massive bony frontals
forming a broad dome up to 10 cm thick, used in head-butting - with thick bone around the orbits,
and a short, weak, Moschops-like snout carried downturned, with big interlocking chisel incisors
and small talon-and-heel cheek teeth; no tusks.
Built on estemmenosuchus_uralensis.py (body, limbs, toes, sculpt, paint and eye helpers; its
horns and cheek flanges are swapped out in this process only). Dun brown with a paler dome.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/tapinocephalus_atherstonei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Tapinocephalus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import estemmenosuchus_uralensis as base  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

NAME = base.NAME = "Tapinocephalus"
base.HIDE = (0.50, 0.41, 0.30)        # dun brown
base.HIDE_DARK = (0.33, 0.26, 0.19)
base.BELLY = (0.74, 0.66, 0.53)
base.MOTTLE = (0.28, 0.22, 0.16)
base.EYE = (0.50, 0.32, 0.12)
DOME = (0.66, 0.58, 0.46)             # paler, rough skin over the thickened skull roof

# ---------------------------------------------------------------- head
# short, tall skull: a high domed roof over the orbits, a short blunt snout
# (y, top z, lower edge z (closed jaw), half width), before the HEAD transform
SKULL = [
    (-0.54, 0.960, 0.615, 0.170),
    (-0.60, 1.000, 0.598, 0.188),
    (-0.66, 1.012, 0.588, 0.190),
    (-0.72, 0.988, 0.584, 0.172),
    (-0.78, 0.930, 0.588, 0.142),
    (-0.83, 0.865, 0.598, 0.114),
    (-0.865, 0.805, 0.610, 0.092),
    (-0.89, 0.750, 0.624, 0.070),
    (-0.903, 0.705, 0.634, 0.044),
    (-0.908, 0.672, 0.644, 0.012),
]
base.SKULL_ROWS = SKULL
base.EYE_Y, base.EYE_Z = -0.705, 0.875
# the snout is carried turned down (head held low, face near vertical in Moschops-like
# tapinocephalids); scaled about the occiput as in the base
TILT = 18.0
base.HEAD = (Matrix.Translation(base.HEAD_PIVOT + Vector((0.0, 0.0, 0.04))) @ Matrix.Rotation(math.radians(TILT), 4, "X")
             @ Matrix.Scale(1.0, 4) @ Matrix.Translation(-base.HEAD_PIVOT))
base.HEAD_INV = base.HEAD.inverted()
H = base.H


def lip_z(y):
    return 0.650 + 0.022 * nh.smoothstep(-0.80, -0.905, y) - 0.02 * nh.smoothstep(-0.72, -0.6, y)


base.lip_z = lip_z

DOMES = [   # skin-covered thickened bone: (centre, radii), +x side for the paired ones
    ((0.0, -0.670, 0.985), (0.175, 0.150, 0.055)),     # frontal dome, broad and low
    ((0.128, -0.700, 0.930), (0.058, 0.062, 0.050)),   # circumorbital boss
    ((0.150, -0.640, 0.860), (0.050, 0.070, 0.050)),   # postorbital / cheek boss
]


def antler(sx):
    return []


def cheek_flange(sx):
    parts = []
    for c, r in DOMES:
        if c[0] == 0.0:
            continue        # the frontal dome is the skull roof itself (SKULL rows), only painted
        else:
            parts.append(base.oriented((sx * c[0], c[1], c[2]), r))
    return parts


def bosses(sx):
    return [base.oriented((sx * 0.050, -0.880, 0.765), (0.030, 0.040, 0.030))]   # low snout boss


def ornament(co):
    return 0.0          # no bony horn material: the dome is skin-covered


def dome_amount(co):
    lc = base.local(co)
    best = 0.0
    for c, r in DOMES:
        d = ((abs(lc.x) - c[0]) / r[0]) ** 2 + ((lc.y - c[1]) / r[1]) ** 2 + ((lc.z - c[2]) / r[2]) ** 2
        best = max(best, 1.0 - nh.smoothstep(0.5, 1.5, d))
    return best


_paint = base.paint


def paint(co, n):
    c = _paint(co, n)
    if co.y < -0.5:
        t = dome_amount(co)
        if t > 0.0:
            c = nh.lerp(c, DOME, 0.75 * t * (0.85 + 0.3 * noise.noise(co * 25.0)))
    return c


base.antler, base.cheek_flange, base.bosses, base.ornament = antler, cheek_flange, bosses, ornament


def head(b):
    """Skull loft, domes and bosses, orbit rims; no canine root bulges (no tusks)."""
    HIDE = base.HIDE
    b.add(H(base.loft(base.densify(base.profile(SKULL), 3), sides=24, power=2.2)), HIDE)
    for sx in (1, -1):
        for part in cheek_flange(sx) + bosses(sx):
            b.add(H(part), HIDE)
        b.add(H(base.oriented((sx * 0.115, base.EYE_Y, base.EYE_Z + 0.02), (0.045, 0.055, 0.040))), HIDE)
        b.add(H(base.oriented((sx * 0.120, -0.60, 0.80), (0.070, 0.080, 0.080))), HIDE)   # jaw muscles


base.head = head
base.paint = paint

# ---------------------------------------------------------------- body
def body(b):
    """Estemmenosuchus' barrel (deeper belly, higher withers, short tail), with a slimmer neck so
    the head stands clear of the shoulders (Moschops 3D model and mounts)."""
    HIDE, oriented, tube = base.HIDE, base.oriented, nh.tube
    b.add(oriented((0, -0.02, 0.640), (0.300, 0.500, 0.285), pitch=4, segments=32, rings=22), HIDE)   # barrel
    b.add(oriented((0, -0.34, 0.700), (0.270, 0.260, 0.270)), HIDE)          # shoulders, chest
    b.add(oriented((0, -0.30, 0.520), (0.200, 0.200, 0.160)), HIDE)          # deep brisket
    b.add(oriented((0, 0.34, 0.640), (0.240, 0.220, 0.225), pitch=-6), HIDE)  # hips
    b.add(tube([(0, 0.46, 0.64), (0, 0.62, 0.56), (0, 0.76, 0.46), (0, 0.88, 0.36)],
               [0.12, 0.080, 0.042, 0.0], sides=16), HIDE)                   # short tail
    b.add(tube([(0, -0.40, 0.78), (0, -0.50, 0.81), (0, -0.58, 0.82)], [0.19, 0.165, 0.15], sides=18), HIDE)  # neck
    b.add(oriented((0, -0.57, 0.67), (0.12, 0.10, 0.085)), HIDE)              # throat
    b.add(oriented((0, 0.0, 0.500), (0.285, 0.47, 0.225), pitch=3, segments=28, rings=18), HIDE)   # belly
    b.add(oriented((0, -0.30, 0.800), (0.220, 0.26, 0.170)), HIDE)           # withers
    b.add(oriented((0, -0.10, 0.740), (0.250, 0.30, 0.170)), HIDE)           # back slope


base.body = body
_sculpt = base.sculpt
SLOPE = 0.15


STRETCH = 1.16


def warp(co):
    """Longer trunk (behind the shoulders, x STRETCH), and the back sloping down from the high
    withers to the hips and tail (Moschops 3D model, mounts); feet stay on the ground."""
    co = Vector(co)
    if co.y > -0.30:
        co.y = -0.30 + (co.y + 0.30) * STRETCH
    if co.y > -0.2:
        co.z -= SLOPE * (co.y + 0.2) * nh.smoothstep(0.20, 0.60, co.z)
    return co


def sculpt(bm):
    for v in bm.verts:
        v.co = warp(v.co)
    _sculpt(bm)


_toes = base.toes


def toes(b):
    return [(warp(tip), d, r) for tip, d, r in _toes(b)]


base.sculpt, base.toes = sculpt, toes


def teeth(mb, surf):
    """Big interlocking chisel incisors around the snout tip and a short row of small cheek teeth."""
    HEAD = base.HEAD
    tip_y = SKULL[-1][0]
    for a in (-0.60, -0.36, -0.12, 0.12, 0.36, 0.60):
        d = Vector((math.sin(a), -math.cos(a), 0.0))
        o = Vector((0.0, tip_y + 0.04, 0.0)) + d * 0.3
        z = lip_z(tip_y) + 0.010
        loc, nrm = surf.hit(HEAD @ Vector((o.x, o.y, z)), HEAD.to_3x3() @ -d)
        if loc is None:
            continue
        down = HEAD.to_3x3() @ Vector((0, 0, -1))
        out = (HEAD.to_3x3() @ d).normalized()
        base_p = loc - out * 0.006
        tip = loc + down * 0.040 + out * 0.008
        mb.add(nh.tube([base_p, base_p.lerp(tip, 0.5) + out * 0.003, tip], [0.011, 0.009, 0.002], sides=8),
               nh.horn_gradient(base_p, tip, base.TUSK_ROOT, base.TUSK_TIP), alpha=nh.IVORY_ALPHA)
    for sx in (1, -1):
        for y in (-0.86, -0.835, -0.81, -0.785):
            loc, nrm = surf.hit(HEAD @ Vector((sx * 0.4, y, lip_z(y) + 0.010)), HEAD.to_3x3() @ Vector((-sx, 0, 0)))
            if loc is None:
                continue
            down = HEAD.to_3x3() @ Vector((0, 0, -1))
            mb.add(nh.tube([loc - Vector((sx * 0.004, 0, 0)), loc + down * 0.016], [0.006, 0.0], sides=6),
                   base.TOOTH)


def head_details(mb, surf):
    HEAD = base.HEAD
    for sx in (1, -1):
        loc, nrm = surf.hit(HEAD @ Vector((sx * 0.4, base.EYE_Y, base.EYE_Z)), HEAD.to_3x3() @ Vector((-sx, 0, 0)))
        if loc is None:
            continue
        look = (HEAD.to_3x3() @ Vector((sx, -0.3, 0.0))).normalized()
        c = loc - look * 0.010
        mb.add(nh.ellipsoid(c, (0.019, 0.022, 0.018), subdivisions=2), base.EYE)
        mb.add(nh.ellipsoid(c + look * 0.013, (0.008, 0.009, 0.010), subdivisions=2), base.PUPIL)
        loc, _n = surf.hit(HEAD @ Vector((sx * 0.032, -1.2, 0.71)), HEAD.to_3x3() @ Vector((0, 1, 0)))
        if loc is not None:
            mb.add(nh.ellipsoid(loc, (0.010, 0.008, 0.010), subdivisions=1), base.PUPIL)


base.teeth, base.head_details = teeth, head_details


if __name__ == "__main__":
    nh.run(base.build, NAME, ground=(0.44, 0.38, 0.27), views=((35, 22), (-90, 6), (25, 65)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        base.render_head(argv[argv.index("--render") + 1])
