"""
Procedural Archaeothyris florensis (Late Carboniferous of Nova Scotia, one of the earliest known
synapsids, about 50 cm long) for map colonies (Ground style).

A lizard-shaped early ophiacodontid synapsid: a moderately deep, tapering skull (~0.15 of the total
length) with the orbit a little behind mid-skull, a slightly enlarged 'canine' in the maxilla
behind a small notch, many small sharp teeth; a short neck, a slender, egg-sectioned trunk on
gracile sprawling legs with long, slender clawed toes, and a long whip-like tail (~0.48 of the
length). Grey-brown above with darker cross-bands, a pale belly (inferred, after Nobu Tamura's
restorations and living monitor lizards).

Built on the Ophiacodon model (ophiacodon_retroversus.py, itself on dimetrodon_grandis.py): their
tables are replaced only inside this process, so the Ophiacodon / Dimetrodon models don't change.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archaeothyris_florensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Archaeothyris.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import ophiacodon_retroversus as oph  # noqa: E402  (patches dimetrodon_grandis to Ophiacodon)
from mathutils import Vector, Matrix  # noqa: E402

base = oph.base
base.NAME = NAME = "Archaeothyris"
base.BACK = (0.30, 0.27, 0.21)       # grey-brown
base.FLANK = (0.47, 0.42, 0.32)
base.BELLY = (0.80, 0.74, 0.58)
base.BAND = (0.13, 0.12, 0.09)
base.LEG = (0.33, 0.30, 0.23)
FLANK, LEG = base.FLANK, base.LEG
oriented, loft, densify, profile, row_at = base.oriented, base.loft, base.densify, base.profile, base.row_at

H = oph.HIP_SHIFT            # hips at y ~0.30 + H
TAIL0, TAIL_K = 0.46, 1.22   # tail lengthened 22 % behind the hips (tail ~0.48 of total length)
SLIM_W, SLIM_H = 0.84, 0.86  # a slimmer, lizard-like trunk than Ophiacodon's
DZ = 0.07                    # body carried lower: a low sprawl, belly ~0.2 of the height off the ground


def _tail(y):
    return y if y <= TAIL0 else TAIL0 + (y - TAIL0) * TAIL_K


base.TORSO = [((c[0] * TAIL_K, _tail(c[1]), c[2] - DZ), a * SLIM_W, b * SLIM_H) for c, a, b in base.TORSO]

# skull (y, top z, tooth-margin z, half width): ~0.38 long (vs Ophiacodon's 0.51), lower and
# lizard-like, tapering evenly to a narrow rounded snout; a slight maxillary 'canine' bulge and
# notch; orbits ~0.37 of the skull length from its back (Reisz 1972 skull reconstruction).
base.SKULL_ROWS = [
    (-0.52, 0.490, 0.330, 0.062),
    (-0.58, 0.505, 0.316, 0.067),
    (-0.64, 0.506, 0.309, 0.061),
    (-0.70, 0.494, 0.305, 0.053),
    (-0.76, 0.476, 0.302, 0.045),
    (-0.80, 0.463, 0.299, 0.041),     # canine bulge
    (-0.83, 0.450, 0.305, 0.036),     # notch
    (-0.855, 0.434, 0.306, 0.031),
    (-0.876, 0.412, 0.309, 0.025),
    (-0.890, 0.390, 0.313, 0.016),
    (-0.896, 0.360, 0.315, 0.005),
]
base.JAW_ROWS = [
    (-0.52, 0.335, 0.245, 0.062),
    (-0.60, 0.310, 0.248, 0.060),
    (-0.70, 0.300, 0.255, 0.050),
    (-0.78, 0.296, 0.262, 0.040),
    (-0.84, 0.298, 0.266, 0.031),
    (-0.875, 0.302, 0.272, 0.022),
    (-0.888, 0.304, 0.284, 0.008),
]
base.SKULL_ROWS = [(y, t - DZ, m - DZ, w) for y, t, m, w in base.SKULL_ROWS]
base.JAW_ROWS = [(y, t - DZ, m - DZ, w) for y, t, m, w in base.JAW_ROWS]
base.HINGE = Vector((0.0, -0.56, 0.315 - DZ))
base.JAW_ROT = (Matrix.Translation(base.HINGE) @ Matrix.Rotation(math.radians(1.5), 4, "X")
                @ Matrix.Translation(-base.HINGE))
EYE_Y = -0.66


def limbs(b):
    """Gracile sprawling legs (thinner than Ophiacodon's), long slender lizard-like toes."""
    LEG_DATA = base.LEG_DATA
    for s in (-1, 1):
        sh = Vector((s * 0.10, -0.40, 0.29 - DZ))
        el = Vector((s * 0.25, -0.42, 0.175))
        wr = Vector((s * 0.27, -0.47, 0.035))
        b.add(nh.tube([sh, el], [0.048, 0.036], sides=14), LEG)
        b.add(oriented((s * 0.17, -0.41, 0.265 - DZ), (0.050, 0.040, 0.040)), LEG)
        b.add(oriented(el, (0.034, 0.034, 0.036)), LEG)
        b.add(nh.tube([el, el.lerp(wr, 0.5) + Vector((s * 0.008, 0, 0)), wr], [0.034, 0.028, 0.022], sides=12), LEG)
        hand = Vector((s * 0.28, -0.50, 0.018))
        b.add(oriented(hand, (0.036, 0.046, 0.018)), LEG)
        LEG_DATA.append((s, hand, (-44, -20, 2, 24, 50), (0.054, 0.072, 0.084, 0.076, 0.050), 0.0095))
        hip = Vector((s * 0.09, 0.18 + H, 0.30 - DZ))
        kn = Vector((s * 0.29, 0.11 + H, 0.18))
        an = Vector((s * 0.31, 0.21 + H, 0.036))
        b.add(nh.tube([hip, kn], [0.064, 0.042], sides=14), LEG)
        b.add(oriented((s * 0.17, 0.165 + H, 0.275 - DZ), (0.068, 0.056, 0.054), yaw=-s * 8), LEG)
        b.add(oriented(kn, (0.040, 0.040, 0.042)), LEG)
        b.add(nh.tube([kn, kn.lerp(an, 0.5), an], [0.040, 0.033, 0.024], sides=12), LEG)
        foot = Vector((s * 0.32, 0.18 + H, 0.018))
        b.add(oriented(foot, (0.040, 0.058, 0.018), yaw=-s * 20), LEG)
        # lizard foot: 4th toe longest
        LEG_DATA.append((s, foot, (-30, -10, 10, 30, 60), (0.060, 0.084, 0.104, 0.118, 0.066), 0.0100))


def teeth(mb, surf, jaw_surf):
    """Many small sharp teeth; a slightly larger 'canine' in the maxilla behind the notch."""
    cone = base.cone
    up = []
    y = -0.884
    while y < -0.60:
        k = 1.0 - nh.smoothstep(-0.84, -0.60, y) * 0.5
        big = abs(y + 0.805) < 0.010
        up.append((y, 0.009 * k + (0.008 if big else 0.0), 0.0034 * k + (0.0016 if big else 0.0)))
        y += 0.0125
    for y, ln, r in up:
        _top, bot, w = row_at(base.SKULL_ROWS, y)
        for sx in (1, -1):
            loc, _n = surf.hit((sx * w * 0.80, y, bot - 0.1), (0, 0, 1))
            if loc is None or loc.z > bot + 0.06:
                continue
            mb.add(cone(loc + Vector((0, 0, 0.005)), Vector((loc.x + sx * 0.002, y + 0.1 * ln, loc.z - ln)), r),
                   base.TOOTH, smooth=False)
    up_dir = base.JAW_ROT.to_3x3() @ Vector((0, 0, 1))
    y = -0.87
    while y < -0.63:
        top, _bot, w = row_at(base.JAW_ROWS, y)
        for sx in (1, -1):
            o = base.JAW_ROT @ Vector((sx * w * 0.86 * 0.6, y, top + 0.1))
            loc, _n = jaw_surf.hit(o, -up_dir)
            if loc is None:
                continue
            mb.add(cone(loc - up_dir * 0.005, loc + up_dir * 0.006 + Vector((-sx * 0.002, -0.003, 0)), 0.0032),
                   base.TOOTH, smooth=False)
        y += 0.015


def head_details(mb):
    """Large eyes (a small animal) set high on the side under a brow; nostrils at the snout tip."""
    top, _bot, w = row_at(base.SKULL_ROWS, EYE_Y)
    for sx in (1, -1):
        e = Vector((sx * w * 0.84, EYE_Y, top - 0.038))
        mb.add(nh.ellipsoid(e, (0.017, 0.022, 0.018), subdivisions=2), base.EYE)
        mb.add(nh.ellipsoid(e + Vector((sx * 0.012, -0.002, 0)), (0.006, 0.008, 0.012), subdivisions=1), base.PUPIL)
        t2, _b2, w2 = row_at(base.SKULL_ROWS, -0.880)
        mb.add(nh.ellipsoid((sx * w2 * 0.62, -0.882, t2 - 0.016), (0.004, 0.007, 0.006), subdivisions=1), base.PUPIL)
    mb.add(oriented((0, -0.73, 0.301 - DZ), (0.030, 0.15, 0.008), pitch=-2, segments=14, rings=6), base.MOUTH)


def build():
    base.LEG_DATA.clear()
    b = nh.MeshBuilder()
    b.add(loft(densify(base.TORSO, 4), sides=24, power=2.0), FLANK)
    b.add(loft(densify(profile(base.SKULL_ROWS), 3), sides=22, power=2.3), FLANK)
    b.add(oriented((0, -0.56, 0.36 - DZ), (0.060, 0.08, 0.068)), FLANK)                    # throat
    for sx in (1, -1):
        b.add(oriented((sx * 0.044, EYE_Y, row_at(base.SKULL_ROWS, EYE_Y)[0] - 0.030), (0.018, 0.032, 0.016)), FLANK)
        b.add(oriented((sx * 0.046, -0.555, 0.40 - DZ), (0.030, 0.055, 0.045)), FLANK)      # temporal muscle
        b.add(oriented((sx * 0.065, -0.40, 0.30 - DZ), (0.06, 0.09, 0.08)), FLANK)         # chest
        b.add(oriented((sx * 0.055, 0.26 + H, 0.30 - DZ), (0.045, 0.15, 0.065)), FLANK)    # tail-base muscle
    limbs(b)
    claw_tips = base.toes(b)
    fused = b.fuse(voxel=0.0068, smooth=5, smooth_factor=0.5)
    base.sculpt(fused)
    fused = base.decimate(fused, 7200)

    jb = nh.MeshBuilder()
    jb.add(loft(densify(profile(base.JAW_ROWS, 0.88), 3), sides=16, power=2.3), FLANK)
    jfused = nh.transform(base.decimate(jb.fuse(voxel=0.0055, smooth=4, smooth_factor=0.5), 1000), base.JAW_ROT)

    surf, jaw_surf = base.Surface(fused), base.Surface(jfused)
    mb = nh.MeshBuilder()
    teeth(mb, surf, jaw_surf)
    mb.add(fused, base.body_paint)
    mb.add(jfused, lambda co, n: nh.lerp(base.body_paint(co, n), base.BELLY, 0.35 * nh.smoothstep(0.0, -0.8, n.z)))
    head_details(mb)
    base.claws(mb, claw_tips)
    obj = mb.to_object(NAME, roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.46, 0.38, 0.26), views=((35, 22), (-90, 6), (25, 65)))
