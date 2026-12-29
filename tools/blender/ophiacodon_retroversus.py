"""
Procedural Ophiacodon retroversus (latest Carboniferous - Early Permian ophiacodontid synapsid,
~2 m) for map colonies.

A large, long-headed basal synapsid without a sail: the longest skull of any early synapsid
(~0.21 of the total length), tall and narrow, its top rising in a smooth convex curve from a deep,
blunt, rounded snout to the high skull roof over the orbits, which sit far back; the jaws lined
with many small, sharp, nearly uniform teeth. A short neck, a long, deep trunk on sturdy
sprawling legs (hind legs longer than the fore legs, broad clawed feet) and a long tapering tail
(~0.44 of the length). Olive-brown above with darker bands, a yellowish belly (inferred).

Built on dimetrodon_grandis.py (its loft, sculpt, toe, claw and paint helpers are reused; its
tables are replaced only inside this process, so the Dimetrodon / Sphenacodon models don't
change) with no sail. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ophiacodon_retroversus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Ophiacodon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import dimetrodon_grandis as base  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

base.NAME = NAME = "Ophiacodon"
base.BACK = (0.26, 0.25, 0.15)       # olive-brown
base.FLANK = (0.40, 0.37, 0.22)
base.BELLY = (0.76, 0.66, 0.40)      # yellowish
base.BAND = (0.15, 0.14, 0.09)
base.LEG = (0.34, 0.31, 0.19)
FLANK, LEG = base.FLANK, base.LEG
oriented, loft, densify, profile, row_at = base.oriented, base.loft, base.densify, base.profile, base.row_at

# ---------------------------------------------------------------- anatomy

# longer trunk than Dimetrodon (shoulder-hip ~0.29 of total length: FMNH O. mirus and AMNH
# O. retroversus mounts), a little deeper; same long tail
HIP_SHIFT = 0.12


def _stretch(y):
    if y < -0.40:
        return y
    if y <= 0.34:
        return -0.40 + (y + 0.40) * (1.0 + HIP_SHIFT / 0.74)
    return y + HIP_SHIFT


base.TORSO = [((c[0], _stretch(c[1]), c[2]), a * 0.96, b * (1.06 if c[1] < 0.34 else 1.0))
              for c, a, b in base.TORSO]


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


# relaxed tail: falls off the hips, the distal half trailing along the ground, swung aside
base.TORSO = _relax_tail(base.TORSO, 0.34 + HIP_SHIFT, 0.0, 0.6, 0.10)

# skull (y, top z, tooth-margin z, half width): ~0.50 long; upper skull ~0.4 of its length deep at
# the orbits, the top a smooth convex curve down to a deep, blunt, rounded snout; narrow (width
# ~0.3 of length); orbits far back (~0.7 of skull length from the tip)
# (AMNH O. retroversus skull mount, Ophiacodon_retroversus.png / (head).png, FMNH O. mirus mount)
base.SKULL_ROWS = [
    (-0.52, 0.540, 0.330, 0.074),
    (-0.58, 0.570, 0.312, 0.079),
    (-0.64, 0.574, 0.302, 0.073),
    (-0.70, 0.566, 0.298, 0.064),
    (-0.77, 0.550, 0.296, 0.057),
    (-0.84, 0.530, 0.295, 0.052),
    (-0.90, 0.510, 0.296, 0.049),
    (-0.95, 0.490, 0.298, 0.046),
    (-0.99, 0.466, 0.302, 0.041),
    (-1.012, 0.438, 0.306, 0.033),
    (-1.026, 0.400, 0.310, 0.020),
    (-1.032, 0.360, 0.312, 0.006),
]
base.JAW_ROWS = [  # long, slim lower jaw, deeper at the back (y, top z, bottom z, half width)
    (-0.52, 0.335, 0.235, 0.070),
    (-0.60, 0.310, 0.240, 0.066),
    (-0.70, 0.298, 0.248, 0.057),
    (-0.80, 0.294, 0.254, 0.048),
    (-0.90, 0.294, 0.258, 0.040),
    (-0.97, 0.297, 0.256, 0.036),
    (-1.008, 0.301, 0.258, 0.028),
    (-1.024, 0.303, 0.272, 0.010),
]
base.HINGE = Vector((0.0, -0.57, 0.315))
base.JAW_ROT = (Matrix.Translation(base.HINGE) @ Matrix.Rotation(math.radians(3), 4, "X")
                @ Matrix.Translation(-base.HINGE))
base.EYE_Y = EYE_Y = -0.665


def limbs(b):
    """Dimetrodon's sprawling 'high walk' limbs; hind legs set back with the longer trunk and a
    little longer than the fore legs; broad clawed feet."""
    LEG_DATA = base.LEG_DATA
    h = HIP_SHIFT
    for s in (-1, 1):
        sh = Vector((s * 0.12, -0.40, 0.29))
        el = Vector((s * 0.26, -0.42, 0.215))
        wr = Vector((s * 0.275, -0.47, 0.035))
        b.add(nh.tube([sh, el], [0.068, 0.050], sides=14), LEG)
        b.add(oriented((s * 0.20, -0.41, 0.26), (0.072, 0.054, 0.054)), LEG)
        b.add(oriented(el, (0.048, 0.048, 0.050)), LEG)
        b.add(nh.tube([el, el.lerp(wr, 0.5) + Vector((s * 0.008, 0, 0)), wr], [0.048, 0.040, 0.031], sides=12), LEG)
        hand = Vector((s * 0.285, -0.50, 0.022))
        b.add(oriented(hand, (0.050, 0.060, 0.024)), LEG)
        LEG_DATA.append((s, hand, (-40, -18, 4, 26, 50), (0.050, 0.064, 0.070, 0.064, 0.046), 0.013))
        hip = Vector((s * 0.11, 0.18 + h, 0.30))
        kn = Vector((s * 0.30, 0.12 + h, 0.225))
        an = Vector((s * 0.32, 0.20 + h, 0.038))
        b.add(nh.tube([hip, kn], [0.090, 0.058], sides=14), LEG)
        b.add(oriented((s * 0.19, 0.17 + h, 0.275), (0.095, 0.075, 0.072), yaw=-s * 8), LEG)
        b.add(oriented(kn, (0.055, 0.055, 0.058)), LEG)
        b.add(nh.tube([kn, kn.lerp(an, 0.5), an], [0.055, 0.046, 0.034], sides=12), LEG)
        foot = Vector((s * 0.33, 0.17 + h, 0.022))
        b.add(oriented(foot, (0.057, 0.074, 0.024), yaw=-s * 20), LEG)
        LEG_DATA.append((s, foot, (-28, -8, 12, 32, 58), (0.062, 0.082, 0.095, 0.086, 0.058), 0.0145))


def teeth(mb, surf, jaw_surf):
    """Many small, sharp, nearly uniform teeth; a slightly larger 'canine' pair in the maxilla."""
    cone = base.cone
    up = []
    y = -1.020
    while y < -0.62:
        k = 1.0 - nh.smoothstep(-0.95, -0.62, y) * 0.5
        ln = 0.016 * k + (0.012 if abs(y + 0.925) < 0.012 else 0.0)
        up.append((y, ln, 0.0042 * k + (0.0018 if abs(y + 0.925) < 0.012 else 0.0)))
        y += 0.0145
    for y, ln, r in up:
        _top, bot, w = row_at(base.SKULL_ROWS, y)
        for sx in (1, -1):
            loc, _n = surf.hit((sx * w * 0.80, y, bot - 0.1), (0, 0, 1))
            if loc is None or loc.z > bot + 0.06:
                continue
            mb.add(cone(loc + Vector((0, 0, 0.006)), Vector((loc.x + sx * 0.002, y + 0.1 * ln, loc.z - ln)), r),
                   base.TOOTH, smooth=False)
    up_dir = base.JAW_ROT.to_3x3() @ Vector((0, 0, 1))
    y = -1.0
    while y < -0.66:
        top, _bot, w = row_at(base.JAW_ROWS, y)
        for sx in (1, -1):
            o = base.JAW_ROT @ Vector((sx * w * 0.86 * 0.6, y, top + 0.1))
            loc, _n = jaw_surf.hit(o, -up_dir)
            if loc is None:
                continue
            mb.add(cone(loc - up_dir * 0.006, loc + up_dir * 0.011 + Vector((-sx * 0.002, -0.003, 0)), 0.0038),
                   base.TOOTH, smooth=False)
        y += 0.017


def head_details(mb):
    top, _bot, w = row_at(base.SKULL_ROWS, EYE_Y)
    for sx in (1, -1):
        e = Vector((sx * w * 0.80, EYE_Y, top - 0.042))
        mb.add(nh.ellipsoid(e, (0.017, 0.021, 0.017), subdivisions=2), base.EYE)
        mb.add(nh.ellipsoid(e + Vector((sx * 0.011, -0.002, 0)), (0.006, 0.010, 0.011), subdivisions=1), base.PUPIL)
        t2, _b2, w2 = row_at(base.SKULL_ROWS, -1.016)
        mb.add(nh.ellipsoid((sx * w2 * 0.66, -1.020, t2 - 0.020), (0.005, 0.008, 0.007), subdivisions=1), base.PUPIL)
    mb.add(oriented((0, -0.80, 0.300), (0.036, 0.20, 0.009), pitch=-2, segments=14, rings=6), base.MOUTH)


def build():
    base.LEG_DATA.clear()
    b = nh.MeshBuilder()
    b.add(loft(densify(base.TORSO, 4), sides=24, power=2.1), FLANK)
    b.add(loft(densify(profile(base.SKULL_ROWS), 3), sides=22, power=2.4), FLANK)
    b.add(oriented((0, -0.57, 0.36), (0.072, 0.08, 0.075)), FLANK)                    # throat
    for sx in (1, -1):
        b.add(oriented((sx * 0.055, EYE_Y, row_at(base.SKULL_ROWS, EYE_Y)[0] - 0.034), (0.026, 0.040, 0.026)), FLANK)
        b.add(oriented((sx * 0.056, -0.56, 0.43), (0.040, 0.06, 0.06)), FLANK)        # temporal muscle
        b.add(oriented((sx * 0.08, -0.40, 0.30), (0.08, 0.10, 0.10)), FLANK)          # chest
        b.add(oriented((sx * 0.07, 0.26 + HIP_SHIFT, 0.30), (0.06, 0.16, 0.08)), FLANK)  # tail-base muscle
    limbs(b)
    claw_tips = base.toes(b)
    fused = b.fuse(voxel=0.0072, smooth=5, smooth_factor=0.5)
    base.sculpt(fused)
    fused = base.decimate(fused, 15000)

    jb = nh.MeshBuilder()
    jb.add(loft(densify(profile(base.JAW_ROWS, 0.88), 3), sides=16, power=2.3), FLANK)
    jfused = nh.transform(base.decimate(jb.fuse(voxel=0.0055, smooth=4, smooth_factor=0.5), 1800), base.JAW_ROT)

    surf, jaw_surf = base.Surface(fused), base.Surface(jfused)
    mb = nh.MeshBuilder()
    teeth(mb, surf, jaw_surf)
    mb.add(fused, base.body_paint)
    mb.add(jfused, lambda co, n: nh.lerp(base.body_paint(co, n), base.BELLY, 0.35 * nh.smoothstep(0.0, -0.8, n.z)))
    head_details(mb)
    base.claws(mb, claw_tips)
    obj = mb.to_object(NAME, roughness=0.65)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.46, 0.38, 0.26), views=((35, 22), (-90, 6), (25, 65)))
