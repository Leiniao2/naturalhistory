"""
Procedural Lycosuchus vanderrieti (Middle-Late Permian lycosuchid therocephalian, ~1.2-1.5 m)
for map colonies.

A large early therocephalian of the Karoo: a long, fairly low skull 23-30 cm long (~0.18 of the
total length) with large orbits, a short, low, broad, round-tipped snout (half the skull length or
less), the zygomatic arches flaring a little behind the eyes, and the "double canine": a long
working upper canine with its replacement growing in right beside it; five upper incisors and a
few small post-canines. A lightly built, dog-like body on semi-erect limbs and a long tail.
Sandy grey-brown with darker brown stripes over the back and a pale belly (inferred).

Built on inostrancevia_alexandri.py (its loft, sculpt, toe, claw and paint helpers are reused; its
tables are replaced only inside this process, so the Inostrancevia models don't change), like
rubidgea_atrox.py and gorgonops_torvus.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/lycosuchus_vanderrieti.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Lycosuchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import inostrancevia_alexandri as base  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Lycosuchus"

# I. alexandri's proportions (deep chest, blunt tall snout, nearly closed jaw) as the start point
base._alexandri_shape()

# ---------------------------------------------------------------- colours (sandy grey-brown, dark stripes)
base.BACK = (0.36, 0.30, 0.22)
base.FLANK = (0.56, 0.48, 0.36)
base.BELLY = (0.84, 0.78, 0.64)
base.STRIPE = (0.22, 0.16, 0.11)
base.LEG = (0.46, 0.39, 0.29)
base.MASK = (0.28, 0.22, 0.16)
FLANK, LEG = base.FLANK, base.LEG

# ---------------------------------------------------------------- anatomy

# trunk: Inostrancevia's, slimmer (light, dog-like build), with a long tail (~0.38 of total length,
# as in scylacosaurid restorations such as Alopecognathus)
_TAIL = [
    ((base.tail_x(0.58), 0.58, 0.500), 0.066, 0.070),
    ((base.tail_x(0.76), 0.76, 0.462), 0.046, 0.049),   # sags in an arc rather than a straight line
    ((base.tail_x(0.94), 0.94, 0.392), 0.030, 0.032),
    ((base.tail_x(1.09), 1.09, 0.300), 0.016, 0.017),
    ((base.tail_x(1.18), 1.18, 0.240), 0.006, 0.006),
    ((base.tail_x(1.21), 1.21, 0.222), 0.0, 0.0),
]
base.TORSO = [(c, a * 0.86, b * 0.88) for c, a, b in base.TORSO if c[1] <= 0.44] + _TAIL

# longer trunk (shoulder-hip ~0.37 of total length, skeletal reconstruction) and lower stance
# (back height ~0.28 of length, not Inostrancevia's 0.35)
DROP = 0.065      # whole body lower; feet stay on the ground
HIP_SHIFT = 0.124  # hind limbs / tail moved back


def _stretch(y):
    if y < -0.36:
        return y
    if y <= 0.44:
        return -0.36 + (y + 0.36) * 1.18
    return y + 0.944 - 0.80


base.TORSO = [((c[0], _stretch(c[1]), c[2] - DROP), a, b) for c, a, b in base.TORSO]

# skull (y, top z, upper lip z, half width): ~0.38 long (0.18 of total), lower than a
# gorgonopsian's (depth ~0.34 of length at the back, ~0.25 at the canine), widest across the
# zygomatic arches; the snout half the skull length, low, broad and round-tipped; big orbits
# (holotype US D173 dorsal/lateral, Broom 1903 plate, MB.R.995 and the skull cast)
base.SKULL_ROWS = [
    (-0.56, 0.636, 0.478, 0.078),
    (-0.60, 0.646, 0.468, 0.086),    # zygomatic arches
    (-0.65, 0.638, 0.462, 0.074),
    (-0.70, 0.624, 0.460, 0.060),    # orbits
    (-0.75, 0.608, 0.460, 0.056),
    (-0.80, 0.596, 0.462, 0.058),
    (-0.85, 0.588, 0.465, 0.057),    # canine roots
    (-0.89, 0.578, 0.468, 0.051),
    (-0.918, 0.560, 0.472, 0.041),
    (-0.934, 0.534, 0.475, 0.027),
    (-0.942, 0.504, 0.477, 0.010),
]
base.JAW_ROWS = [(y, t + 0.035, b, w) for y, t, b, w in (
    (-0.56, 0.478, 0.422, 0.072),
    (-0.64, 0.464, 0.428, 0.064),
    (-0.72, 0.457, 0.433, 0.052),
    (-0.80, 0.456, 0.434, 0.048),
    (-0.86, 0.457, 0.428, 0.046),
    (-0.905, 0.461, 0.424, 0.038),
    (-0.928, 0.465, 0.434, 0.024),
    (-0.937, 0.467, 0.452, 0.008),
)]
base.SKULL_ROWS = [(y, t - DROP, l - DROP, w) for y, t, l, w in base.SKULL_ROWS]
base.JAW_ROWS = [(y, t - DROP, b - DROP, w) for y, t, b, w in base.JAW_ROWS]
base.EYE_Y = EYE_Y = -0.715
base.SABRE_Y = SABRE_Y = -0.850
row_at, oriented, loft, densify, profile = base.row_at, base.oriented, base.loft, base.densify, base.profile


def limbs(b):
    """Semi-erect limbs: Inostrancevia's skeleton, slimmer all round (light, dog-like build)."""
    LEG_DATA = base.LEG_DATA
    kf, kh = 0.82, 0.80
    for s in (-1, 1):
        sh = Vector((s * 0.130, -0.36, 0.48 - DROP))
        el = Vector((s * 0.192, -0.30, 0.285 - 0.6 * DROP))
        wr = Vector((s * 0.186, -0.37, 0.065))
        b.add(oriented((s * 0.105, -0.36, 0.48 - DROP), (0.062, 0.11, 0.12), pitch=-20), LEG)
        b.add(nh.tube([sh, sh.lerp(el, 0.5), el], [0.080 * kf, 0.065 * kf, 0.052 * kf], sides=14), LEG)
        b.add(oriented(el, (0.050 * kf, 0.055 * kf, 0.052 * kf)), LEG)
        b.add(nh.tube([el, el.lerp(wr, 0.45), wr], [0.050 * kf, 0.045 * kf, 0.031 * kf], sides=12), LEG)
        b.add(oriented((s * 0.190, -0.33, 0.20 - 0.4 * DROP), (0.042, 0.047, 0.072), pitch=15), LEG)
        hand = Vector((s * 0.189, -0.405, 0.022))
        b.add(nh.tube([wr, hand + Vector((0, 0.01, 0.006))], [0.030, 0.028], sides=10), LEG)
        b.add(oriented(hand, (0.038, 0.048, 0.021)), LEG)
        LEG_DATA.append((s, hand, (-30, -14, 0, 14, 30), (0.038, 0.048, 0.054, 0.050, 0.038), 0.0115))
        hip = Vector((s * 0.118, 0.33 + HIP_SHIFT, 0.50 - DROP))
        kn = Vector((s * 0.160, 0.22 + HIP_SHIFT, 0.31 - 0.6 * DROP))
        an = Vector((s * 0.156, 0.36 + HIP_SHIFT, 0.090))
        b.add(oriented((s * 0.104, 0.30 + HIP_SHIFT, 0.46 - DROP), (0.072, 0.16, 0.15), pitch=30), LEG)
        b.add(nh.tube([hip, hip.lerp(kn, 0.5), kn], [0.085 * kh, 0.070 * kh, 0.052 * kh], sides=14), LEG)
        b.add(oriented(kn, (0.052 * kh, 0.055 * kh, 0.055 * kh)), LEG)
        b.add(nh.tube([kn, kn.lerp(an, 0.5), an], [0.052 * kh, 0.042 * kh, 0.030 * kh], sides=12), LEG)
        b.add(oriented((s * 0.160, 0.27 + HIP_SHIFT, 0.24 - 0.4 * DROP), (0.042, 0.064, 0.078), pitch=-35), LEG)
        foot = Vector((s * 0.158, 0.325 + HIP_SHIFT, 0.022))
        b.add(nh.tube([an, foot + Vector((0, 0.012, 0.006))], [0.025, 0.023], sides=10), LEG)
        b.add(oriented(foot, (0.037, 0.054, 0.020)), LEG)
        LEG_DATA.append((s, foot, (-28, -12, 2, 16, 32), (0.042, 0.054, 0.062, 0.056, 0.041), 0.0110))


def teeth(mb):
    """Jaws closed: five upper incisors a side overhang the chin; 2-3 small upper post-canines."""
    cone = base.cone
    for y, ln, r in ((-0.936, 0.018, 0.0050), (-0.927, 0.022, 0.0056), (-0.916, 0.024, 0.0060),
                     (-0.904, 0.024, 0.0060), (-0.891, 0.020, 0.0055)):
        _t, lip, w = row_at(base.SKULL_ROWS, y)
        for sx in (1, -1):
            root = Vector((sx * w * 0.74, y, lip + 0.010))
            mb.add(cone(root, Vector((sx * w * 0.80, y + 0.004, lip - ln)), r), base.TOOTH, smooth=False)
    for y in (-0.790, -0.770, -0.750):
        _t, lip, w = row_at(base.SKULL_ROWS, y)
        for sx in (1, -1):
            root = Vector((sx * w * 0.86, y, lip + 0.008))
            mb.add(cone(root, Vector((sx * w * 0.90, y, lip - 0.009)), 0.0040), base.TOOTH, smooth=False)


def sabres(mb):
    """The 'double canine': the long working canine and, just behind it, its replacement half grown,
    both blade-like ivory teeth hanging outside the closed jaw."""
    for sx in (1, -1):
        for y0, k in ((SABRE_Y, 1.0), (SABRE_Y + 0.024, 0.62)):
            _t, lip, w = row_at(base.SKULL_ROWS, y0)
            _jt, _jb, jw = row_at(base.JAW_ROWS, y0 - 0.02)
            x0 = max(w * 0.82, jw + 0.004)
            d = 0.088 * k
            pts = [Vector((sx * w * 0.70, y0, lip + 0.022)),
                   Vector((sx * x0, y0 + 0.002, lip - 0.006)),
                   Vector((sx * (x0 + 0.002), y0 + 0.006, lip - d * 0.40)),
                   Vector((sx * (x0 + 0.002), y0 + 0.013, lip - d * 0.72)),
                   Vector((sx * x0, y0 + 0.022, lip - d))]
            r = 0.0145 * (0.85 + 0.15 * k)
            mb.add(nh.tube(pts, [r, r * 0.95, r * 0.78, r * 0.5, 0.0], sides=10, scale_xy=(1.0, 0.5)),
                   nh.horn_gradient(pts[1], pts[-1], nh.contrast(base.SABRE_ROOT, FLANK), base.SABRE_TIP,
                                    start=0.0), smooth=True, alpha=nh.IVORY_ALPHA)


def head_details(mb, surf):
    """Large eyes set into the side of the head below the skull roof; nostrils at the snout tip."""
    top, _lip, _w = row_at(base.SKULL_ROWS, EYE_Y)
    for sx in (1, -1):
        loc, _n = surf.hit((sx * 0.6, EYE_Y, top - 0.040), (-sx, 0, 0))
        if loc is None:
            continue
        e = loc + Vector((-sx * 0.005, 0, 0))
        mb.add(nh.ellipsoid(e, (0.017, 0.022, 0.017), subdivisions=2), base.EYE)
        mb.add(nh.ellipsoid(e + Vector((sx * 0.010, -0.003, 0)), (0.005, 0.009, 0.010), subdivisions=2), base.PUPIL)
        t2, _l2, w2 = row_at(base.SKULL_ROWS, -0.930)
        mb.add(nh.ellipsoid((sx * w2 * 0.6, -0.934, t2 - 0.010), (0.006, 0.006, 0.005), subdivisions=1), base.PUPIL)


def build():
    base.LEG_DATA.clear()
    b = nh.MeshBuilder()
    b.add(loft(densify(base.TORSO, 4), sides=24, power=2.1), FLANK)
    b.add(loft(densify(profile(base.SKULL_ROWS), 3), sides=22, power=2.4), FLANK)
    b.add(oriented((0, -0.585, 0.515 - DROP), (0.085, 0.075, 0.080)), FLANK)                 # throat
    for sx in (1, -1):
        b.add(oriented((sx * 0.066, -0.60, 0.585 - DROP), (0.042, 0.060, 0.055)), FLANK)     # jaw muscles
        b.add(oriented((sx * 0.046, SABRE_Y, 0.515 - DROP), (0.020, 0.030, 0.038)), FLANK)   # canine root bulge
        b.add(oriented((sx * 0.065, -0.34, 0.50 - DROP), (0.082, 0.12, 0.13)), FLANK)        # chest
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
