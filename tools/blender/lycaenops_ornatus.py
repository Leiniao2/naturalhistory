"""
Procedural Lycaenops ornatus (Late Permian gorgonopsian, ~1 m) for map colonies.

The "wolf-face": a small, lightly built gorgonopsian with a long, fairly deep but narrow skull
(~0.18 of total length), long sabre-like upper canines outside the closed jaw, a slim, narrow
trunk and notably long, slender, nearly upright limbs (AMNH 2240 mount, Colbert 1948: one of the
most cursorial Permian predators). Tail ~0.3 of length. Sandy grey-ochre with dark brown saddle
bands and a pale belly (colour inferred).

Built, like gorgonops_torvus.py, on inostrancevia_alexandri.py (its loft, sculpt, toe, claw and
paint helpers are reused; its tables are replaced only inside this process, so the Inostrancevia
models don't change). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/lycaenops_ornatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Lycaenops.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import inostrancevia_alexandri as base  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Lycaenops"

# I. alexandri's proportions (deep chest, blunt tall snout, nearly closed jaw) as the start point
base._alexandri_shape()

# ---------------------------------------------------------------- colours (rusty ochre, dark stripes)
base.BACK = (0.50, 0.41, 0.27)
base.FLANK = (0.66, 0.57, 0.40)
base.BELLY = (0.88, 0.83, 0.70)
base.STRIPE = (0.24, 0.17, 0.10)
base.LEG = (0.58, 0.49, 0.34)
base.MASK = (0.32, 0.24, 0.15)
FLANK, LEG = base.FLANK, base.LEG

# ---------------------------------------------------------------- anatomy

# trunk: Inostrancevia's, a little slimmer (lighter build), with a longer tail (~0.35 of total
# length: SAM-PK-K10591 skeletal reconstruction, Gorgonops_Scale.svg)
_TAIL = [
    ((base.tail_x(0.58), 0.58, 0.505), 0.074, 0.078),
    ((base.tail_x(0.74), 0.74, 0.452), 0.051, 0.054),
    ((base.tail_x(0.90), 0.90, 0.392), 0.033, 0.035),
    ((base.tail_x(1.04), 1.04, 0.334), 0.017, 0.018),
    ((base.tail_x(1.13), 1.13, 0.296), 0.006, 0.006),
    ((base.tail_x(1.16), 1.16, 0.286), 0.0, 0.0),
]
# slim, narrow trunk (light build): ~0.78 of Inostrancevia's width, 0.86 of its depth
base.TORSO = [(c, a * 0.78, b * 0.86) for c, a, b in base.TORSO if c[1] <= 0.44] + [
    (c, a * 0.85, b * 0.85) for c, a, b in _TAIL]


def _relax_tail(torso, y0, sag, power, sweep):
    """Relaxed tail: bend the tail sections (y > y0) along a curve instead of a straight slope.
    power > 1 -> free-hanging droop steepening toward the tip (sag lowers the tip further);
    power < 1 -> falls off the rump then levels out along the ground; sweep: extra sideways swing."""
    tail = [s for s in torso if s[0][1] > y0]
    if not tail:
        return torso
    base_z = max((s for s in torso if s[0][1] <= y0), key=lambda s: s[0][1])[0][2]
    y1, zt = tail[-1][0][1], tail[-1][0][2]
    out = []
    for c, a, b in torso:
        if c[1] > y0:
            u = (c[1] - y0) / (y1 - y0)
            dz = (zt - sag - base_z) * u ** power - (zt - base_z) * u
            c = (c[0] + sweep * u * u, c[1], c[2] + dz)
        out.append((c, a, b))
    return out


# relaxed tail: droops a little more toward the tip under its own weight instead of a straight slope
base.TORSO = _relax_tail(base.TORSO, 0.44, 0.04, 1.5, 0.0)


# short trunk and a high stance on long legs (AMNH 2240 mount: back height ~0.35 of length,
# limbs held close under the body)
DROP = -0.045     # whole body higher on long legs; feet stay on the ground
K = 1.04           # trunk stretch between the girdles (short-backed: skull ~0.18 of length)
HIP_SHIFT = (0.33 + 0.36) * (K - 1)  # hind limbs / tail moved back


def _stretch(y):
    if y < -0.36:
        return y
    if y <= 0.44:
        return -0.36 + (y + 0.36) * K
    return y + 0.80 * (K - 1)


base.TORSO = [((c[0], _stretch(c[1]), c[2] - DROP), a, b) for c, a, b in base.TORSO]

# skull (y, top z, upper lip z, half width): ~0.36 long (0.17 of total), deep (upper skull depth
# ~0.45 of its length at the back, ~0.33 at the canine), widest across the cheeks behind the
# orbits (width ~0.5 of length), a narrower, tall snout with a blunt front
# (SAM-PK-K10591 skull, G. whaitsi skull photo, Bogdanov's Gorgonops torvus1DB head)
base.SKULL_ROWS = [
    (-0.56, 0.650, 0.476, 0.084),
    (-0.61, 0.662, 0.464, 0.092),    # widest: the cheeks
    (-0.66, 0.652, 0.458, 0.082),
    (-0.70, 0.636, 0.456, 0.068),    # orbits
    (-0.75, 0.618, 0.456, 0.056),
    (-0.80, 0.606, 0.458, 0.051),
    (-0.845, 0.600, 0.460, 0.051),   # broad over the canine roots
    (-0.875, 0.592, 0.464, 0.046),
    (-0.898, 0.574, 0.468, 0.037),
    (-0.912, 0.548, 0.471, 0.025),
    (-0.919, 0.512, 0.473, 0.009),
]
# lower jaw (y, lip z, bottom z, half width), lip lifted into the skull's rounded edge (closed)
base.JAW_ROWS = [(y, t + 0.035, b, w) for y, t, b, w in (
    (-0.56, 0.476, 0.418, 0.074),
    (-0.64, 0.462, 0.424, 0.066),
    (-0.72, 0.455, 0.430, 0.052),
    (-0.80, 0.454, 0.432, 0.041),
    (-0.86, 0.455, 0.424, 0.037),
    (-0.892, 0.459, 0.416, 0.031),
    (-0.908, 0.463, 0.428, 0.020),
    (-0.915, 0.465, 0.448, 0.007),
)]
base.SKULL_ROWS = [(y, t - DROP, l - DROP, w * 0.80) for y, t, l, w in base.SKULL_ROWS]   # narrow skull
base.JAW_ROWS = [(y, t - DROP, b - DROP, w * 0.80) for y, t, b, w in base.JAW_ROWS]
base.EYE_Y = EYE_Y = -0.700
base.SABRE_Y = SABRE_Y = -0.845
row_at, oriented, loft, densify, profile = base.row_at, base.oriented, base.loft, base.densify, base.profile


LX = 0.80   # legs held close under the narrow body


def limbs(b):
    """Semi-erect limbs: Inostrancevia's skeleton with robust forelimbs and slender hindlimbs
    (SAM-PK-K10591: 'robust forelimbs and slender hindlimbs', short tibia)."""
    LEG_DATA = base.LEG_DATA
    kf, kh = 0.74, 0.70   # slender, long-legged
    for s in (-1, 1):
        sh = Vector((s * LX * 0.130, -0.36, 0.48 - DROP))
        el = Vector((s * LX * 0.192, -0.30, 0.285 - 0.6 * DROP))
        wr = Vector((s * LX * 0.186, -0.37, 0.065))
        b.add(oriented((s * LX * 0.105, -0.36, 0.48 - DROP), (0.050, 0.09, 0.10), pitch=-20), LEG)
        b.add(nh.tube([sh, sh.lerp(el, 0.5), el], [0.080 * kf, 0.065 * kf, 0.052 * kf], sides=14), LEG)
        b.add(oriented(el, (0.050 * kf, 0.055 * kf, 0.052 * kf)), LEG)
        b.add(nh.tube([el, el.lerp(wr, 0.45), wr], [0.050 * kf, 0.045 * kf, 0.031 * kf], sides=12), LEG)
        b.add(oriented((s * LX * 0.190, -0.33, 0.20 - 0.4 * DROP), (0.034, 0.040, 0.066), pitch=15), LEG)
        hand = Vector((s * LX * 0.189, -0.405, 0.022))
        b.add(nh.tube([wr, hand + Vector((0, 0.01, 0.006))], [0.030, 0.028], sides=10), LEG)
        b.add(oriented(hand, (0.038, 0.048, 0.021)), LEG)
        LEG_DATA.append((s, hand, (-30, -14, 0, 14, 30), (0.038, 0.048, 0.054, 0.050, 0.038), 0.0115))
        hip = Vector((s * LX * 0.118, 0.33 + HIP_SHIFT, 0.50 - DROP))
        kn = Vector((s * LX * 0.160, 0.22 + HIP_SHIFT, 0.31 - 0.6 * DROP))
        an = Vector((s * LX * 0.156, 0.36 + HIP_SHIFT, 0.090))
        b.add(oriented((s * LX * 0.104, 0.30 + HIP_SHIFT, 0.46 - DROP), (0.056, 0.13, 0.12), pitch=30), LEG)
        b.add(nh.tube([hip, hip.lerp(kn, 0.5), kn], [0.085 * kh, 0.070 * kh, 0.052 * kh], sides=14), LEG)
        b.add(oriented(kn, (0.052 * kh, 0.055 * kh, 0.055 * kh)), LEG)
        b.add(nh.tube([kn, kn.lerp(an, 0.5), an], [0.052 * kh, 0.042 * kh, 0.030 * kh], sides=12), LEG)
        b.add(oriented((s * LX * 0.160, 0.27 + HIP_SHIFT, 0.24 - 0.4 * DROP), (0.034, 0.052, 0.070), pitch=-35), LEG)
        foot = Vector((s * LX * 0.158, 0.325 + HIP_SHIFT, 0.022))
        b.add(nh.tube([an, foot + Vector((0, 0.012, 0.006))], [0.025, 0.023], sides=10), LEG)
        b.add(oriented(foot, (0.037, 0.054, 0.020)), LEG)
        LEG_DATA.append((s, foot, (-28, -12, 2, 16, 32), (0.042, 0.054, 0.062, 0.056, 0.041), 0.0110))


def teeth(mb):
    """Jaws closed: big upper incisors overhang the chin; 4-5 small upper post-canines."""
    cone = base.cone
    for y, ln, r in ((-0.913, 0.022, 0.0060), (-0.903, 0.027, 0.0068), (-0.892, 0.029, 0.0072),
                     (-0.879, 0.024, 0.0066)):
        _t, lip, w = row_at(base.SKULL_ROWS, y)
        for sx in (1, -1):
            root = Vector((sx * w * 0.74, y, lip + 0.010))
            mb.add(cone(root, Vector((sx * w * 0.80, y + 0.004, lip - ln)), r), base.TOOTH, smooth=False)
    for y in (-0.810, -0.790, -0.770, -0.750):
        _t, lip, w = row_at(base.SKULL_ROWS, y)
        for sx in (1, -1):
            root = Vector((sx * w * 0.86, y, lip + 0.008))
            mb.add(cone(root, Vector((sx * w * 0.90, y, lip - 0.010)), 0.0042), base.TOOTH, smooth=False)


def sabres(mb):
    """Long, blade-like, gently recurved ivory canines hanging outside the closed jaw."""
    for sx in (1, -1):
        _t, lip, w = row_at(base.SKULL_ROWS, SABRE_Y)
        _jt, _jb, jw = row_at(base.JAW_ROWS, SABRE_Y - 0.02)
        x0 = max(w * 0.80, jw + 0.004)
        pts = [Vector((sx * w * 0.70, SABRE_Y, lip + 0.026)),
               Vector((sx * x0, SABRE_Y + 0.002, lip - 0.008)),
               Vector((sx * (x0 + 0.003), SABRE_Y + 0.008, lip - 0.045)),
               Vector((sx * (x0 + 0.002), SABRE_Y + 0.019, lip - 0.080)),
               Vector((sx * x0, SABRE_Y + 0.032, lip - 0.108))]
        mb.add(nh.tube(pts, [0.017, 0.016, 0.013, 0.0085, 0.0], sides=10, scale_xy=(1.0, 0.45)),
               nh.horn_gradient(pts[1], pts[-1], nh.contrast(base.SABRE_ROOT, FLANK), base.SABRE_TIP, start=0.0),
               smooth=True, alpha=nh.IVORY_ALPHA)


def head_details(mb, surf):
    """Eyes set into the side of the head below the skull roof; nostrils near the snout tip."""
    top, _lip, _w = row_at(base.SKULL_ROWS, EYE_Y)
    for sx in (1, -1):
        loc, _n = surf.hit((sx * 0.6, EYE_Y, top - 0.040), (-sx, 0, 0))
        if loc is None:
            continue
        e = loc + Vector((-sx * 0.005, 0, 0))
        mb.add(nh.ellipsoid(e, (0.015, 0.019, 0.015), subdivisions=2), base.EYE)
        mb.add(nh.ellipsoid(e + Vector((sx * 0.010, -0.003, 0)), (0.005, 0.009, 0.010), subdivisions=2), base.PUPIL)
        t2, _l2, w2 = row_at(base.SKULL_ROWS, -0.908)
        mb.add(nh.ellipsoid((sx * w2 * 0.6, -0.912, t2 - 0.010), (0.006, 0.006, 0.005), subdivisions=1), base.PUPIL)


def build():
    base.LEG_DATA.clear()
    b = nh.MeshBuilder()
    b.add(loft(densify(base.TORSO, 4), sides=24, power=2.1), FLANK)
    b.add(loft(densify(profile(base.SKULL_ROWS), 3), sides=22, power=2.4), FLANK)
    b.add(oriented((0, -0.585, 0.515 - DROP), (0.068, 0.070, 0.075)), FLANK)                 # throat
    for sx in (1, -1):
        b.add(oriented((sx * 0.053, -0.60, 0.585 - DROP), (0.034, 0.055, 0.050)), FLANK)     # jaw muscles
        b.add(oriented((sx * 0.037, SABRE_Y, 0.515 - DROP), (0.016, 0.028, 0.036)), FLANK)   # canine root bulge
        b.add(oriented((sx * 0.052, -0.34, 0.50 - DROP), (0.064, 0.10, 0.11)), FLANK)        # chest
    b.add(loft(densify(profile(base.JAW_ROWS, 0.95), 3), sides=18, power=3.0), FLANK)
    limbs(b)
    claw_tips = base.toes(b)
    fused = b.fuse(voxel=0.0068, smooth=5, smooth_factor=0.5)
    base.sculpt(fused)
    fused = base.decimate(fused, 15000)

    surf = base.Surface(fused)
    mb = nh.MeshBuilder()
    teeth(mb)
    mb.add(fused, base.body_paint)
    sabres(mb)
    head_details(mb, surf)
    base.claws(mb, claw_tips)
    obj = mb.to_object(NAME, roughness=0.65)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.44, 0.38, 0.27), views=((35, 22), (-90, 6), (25, 65)))
