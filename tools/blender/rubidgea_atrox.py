"""
Procedural Rubidgea atrox (Late Permian rubidgeine gorgonopsian, ~3 m) for map colonies.

One of the largest African gorgonopsians and the heaviest-skulled of them all: a skull about as
long as Inostrancevia's (40-47 cm) but far more robust - very broad behind the eyes, where the
cheek (jugal/zygomatic) arches flare out (skull width ~0.8 of skull length), with rough bosses
over the eyes, on the postorbital bar and on the edge of the lower jaw, a short, tall, bulbous
snout and enormous sabre-like upper canines; only 1-2 small upper post-canines and none below.
A deep-chested body on stout, semi-erect limbs and a short tail (~0.3 of total length).
Dark rust-brown with blackish spots over the back, a sooty face and a pale buff belly.

Built on inostrancevia_alexandri.py (its loft, sculpt, toe and claw helpers are reused; its tables
are replaced only inside this process, so the Inostrancevia models don't change).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/rubidgea_atrox.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Rubidgea.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import inostrancevia_alexandri as base  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

NAME = "Rubidgea"

# ---------------------------------------------------------------- colours (set on the base module,
# whose sculpt / detail helpers read them)
base.BACK = (0.33, 0.19, 0.10)       # dark rust-brown
base.FLANK = (0.52, 0.32, 0.18)
base.BELLY = (0.80, 0.68, 0.50)      # pale buff
base.STRIPE = (0.11, 0.07, 0.05)     # blackish spots
base.LEG = (0.42, 0.26, 0.15)
base.MASK = (0.22, 0.13, 0.08)
base.EYE = (0.85, 0.62, 0.15)
BACK, FLANK, BELLY, SPOT, LEG, MASK = base.BACK, base.FLANK, base.BELLY, base.STRIPE, base.LEG, base.MASK
BOSS = (0.46, 0.33, 0.22)            # rough, paler bony bosses

# ---------------------------------------------------------------- anatomy

# body: Inostrancevia's trunk, a little broader and deeper over the chest, with a short tail
# (~0.30 of total length: Rubidgea_Scale.svg, Rubigdea_CAZ.png)
_TAIL = [
    ((base.tail_x(0.58), 0.58, 0.505), 0.082, 0.086),
    ((base.tail_x(0.70), 0.70, 0.450), 0.055, 0.058),
    ((base.tail_x(0.82), 0.82, 0.385), 0.032, 0.034),
    ((base.tail_x(0.92), 0.92, 0.330), 0.014, 0.015),
    ((base.tail_x(0.97), 0.97, 0.310), 0.0, 0.0),
]
base.TORSO = [
    (c, a * (1.0 + 0.05 * (1.0 - nh.smoothstep(0.5, 0.95, c[1]))),
     b * (1.0 + 0.06 * (1.0 - nh.smoothstep(0.5, 0.95, c[1])) + 0.08 * (1.0 - nh.smoothstep(0.05, 0.40, abs(c[1] + 0.25)))))
    for c, a, b in base.TORSO if c[1] <= 0.44
] + _TAIL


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
base.TORSO = _relax_tail(base.TORSO, 0.44, 0.03, 1.5, 0.0)

# skull (y, top z, upper lip z, half width): short (~0.20 of total length), deep, very broad over
# the flaring cheeks and the temporal region, a tall bulbous snout with a blunt front
# (holotype RC 13 dorsal/lateral, Rubidgea.JPG mounted skull, Skulls_of_gorgonopsians.jpg)
base.SKULL_ROWS = [
    (-0.56, 0.700, 0.481, 0.150),
    (-0.60, 0.714, 0.468, 0.176),    # widest: the cheek arches
    (-0.645, 0.712, 0.460, 0.166),
    (-0.69, 0.700, 0.455, 0.118),    # orbits
    (-0.735, 0.684, 0.452, 0.086),
    (-0.78, 0.672, 0.452, 0.078),
    (-0.82, 0.664, 0.454, 0.076),    # broad over the sabre roots
    (-0.86, 0.654, 0.458, 0.072),
    (-0.893, 0.636, 0.464, 0.062),
    (-0.916, 0.606, 0.470, 0.048),
    (-0.930, 0.566, 0.474, 0.030),
    (-0.936, 0.520, 0.476, 0.010),
]
# lower jaw (y, lip z, bottom z, half width): deep chin, lip lifted to meet the skull's rounded edge
# (narrower than the skull and tucked under it, slab-sided like the dentary, not a sausage)
base.JAW_ROWS = [(y, t + 0.040, b, w) for y, t, b, w in (
    (-0.56, 0.490, 0.415, 0.108),
    (-0.63, 0.472, 0.420, 0.098),
    (-0.70, 0.462, 0.425, 0.076),
    (-0.77, 0.460, 0.428, 0.058),
    (-0.83, 0.460, 0.420, 0.052),
    (-0.875, 0.463, 0.405, 0.048),
    (-0.900, 0.467, 0.404, 0.040),
    (-0.916, 0.470, 0.418, 0.028),
    (-0.924, 0.472, 0.440, 0.008),
)]
base.JAW_ROT = Matrix.Translation(base.HINGE) @ Matrix.Rotation(math.radians(2), 4, "X") @ Matrix.Translation(-base.HINGE)
base.EYE_Y = EYE_Y = -0.690
base.SABRE_Y = SABRE_Y = -0.840
row_at, oriented, loft, densify, profile = base.row_at, base.oriented, base.loft, base.densify, base.profile


def limbs(b):
    """Inostrancevia's semi-erect limbs, thicker-boned and set a little wider."""
    LEG_DATA = base.LEG_DATA
    k = 1.13
    for s in (-1, 1):
        sh = Vector((s * 0.150, -0.36, 0.48))
        el = Vector((s * 0.218, -0.30, 0.285))
        wr = Vector((s * 0.212, -0.37, 0.065))
        b.add(oriented((s * 0.125, -0.36, 0.48), (0.075, 0.11, 0.12), pitch=-20), LEG)
        b.add(nh.tube([sh, sh.lerp(el, 0.5), el], [0.078 * k, 0.064 * k, 0.051 * k], sides=14), LEG)
        b.add(oriented(el, (0.048 * k, 0.053 * k, 0.050 * k)), LEG)
        b.add(nh.tube([el, el.lerp(wr, 0.45), wr], [0.050 * k, 0.044 * k, 0.031 * k], sides=12), LEG)
        b.add(oriented((s * 0.216, -0.33, 0.20), (0.048, 0.054, 0.078), pitch=15), LEG)
        hand = Vector((s * 0.214, -0.405, 0.024))
        b.add(nh.tube([wr, hand + Vector((0, 0.01, 0.006))], [0.031 * k, 0.029 * k], sides=10), LEG)
        b.add(oriented(hand, (0.044, 0.053, 0.023)), LEG)
        LEG_DATA.append((s, hand, (-32, -15, 0, 15, 32), (0.040, 0.050, 0.056, 0.052, 0.040), 0.0135))
        hip = Vector((s * 0.138, 0.33, 0.50))
        kn = Vector((s * 0.190, 0.22, 0.30))
        an = Vector((s * 0.184, 0.38, 0.085))
        b.add(oriented((s * 0.118, 0.31, 0.47), (0.075, 0.16, 0.14), pitch=30), LEG)
        b.add(nh.tube([hip, hip.lerp(kn, 0.5), kn], [0.083 * k, 0.068 * k, 0.051 * k], sides=14), LEG)
        b.add(oriented(kn, (0.050 * k, 0.053 * k, 0.053 * k)), LEG)
        b.add(nh.tube([kn, kn.lerp(an, 0.5), an], [0.051 * k, 0.041 * k, 0.029 * k], sides=12), LEG)
        b.add(oriented((s * 0.190, 0.28, 0.24), (0.050, 0.075, 0.085), pitch=-35), LEG)
        foot = Vector((s * 0.186, 0.34, 0.024))
        b.add(nh.tube([an, foot + Vector((0, 0.012, 0.006))], [0.029 * k, 0.027 * k], sides=10), LEG)
        b.add(oriented(foot, (0.046, 0.060, 0.023)), LEG)
        LEG_DATA.append((s, foot, (-30, -13, 2, 17, 34), (0.045, 0.058, 0.066, 0.060, 0.044), 0.014))


def boss_amount(co):
    """1 on the rough bony bosses of the skull (for paint), 0 elsewhere."""
    if co.y > -0.55 or co.y < -0.95:
        return 0.0
    best = 0.0
    for c, r in BOSSES:
        d = ((abs(co.x) - c[0]) / r[0]) ** 2 + ((co.y - c[1]) / r[1]) ** 2 + ((co.z - c[2]) / r[2]) ** 2
        best = max(best, 1.0 - nh.smoothstep(0.6, 1.6, d))
    return best


_t_eye = row_at(base.SKULL_ROWS, EYE_Y)
BOSSES = [   # (x, y, z) for the +x side, radii
    ((_t_eye[2] * 0.62, EYE_Y - 0.004, _t_eye[0] - 0.018), (0.034, 0.040, 0.022)),   # supraorbital
    ((0.128, -0.640, 0.640), (0.030, 0.034, 0.030)),                                # postorbital bar
    ((0.172, -0.600, 0.530), (0.036, 0.062, 0.042)),                                # flaring jugal
    ((0.060, -0.900, 0.600), (0.020, 0.030, 0.026)),                                # bulbous snout side
]


def body_paint(co, n):
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.7, -0.15, n.z))
    c = nh.lerp(c, BACK, nh.smoothstep(0.15, 0.85, n.z))
    if co.z < 0.30:
        c = nh.lerp(LEG, c, nh.smoothstep(0.12, 0.30, co.z))
    # blackish spots over the back, flanks, haunches and tail
    if co.y > -0.52:
        sp = 1.0 - nh.smoothstep(0.18, 0.32, noise.cell(co * 11.0 + Vector((3.1, 0.0, 0.0))))
        side = nh.smoothstep(-0.35, 0.25, n.z)
        c = nh.lerp(c, SPOT, 0.70 * sp * side)
    if co.y < -0.55:
        c = nh.lerp(c, MASK, 0.6 * nh.smoothstep(0.0, 0.8, n.z))
        _t, lip, w = row_at(base.SKULL_ROWS, co.y)
        if co.z < lip - 0.004:
            c = nh.lerp(c, BELLY, 0.55 * nh.smoothstep(lip - 0.004, lip - 0.03, co.z))
        c = nh.lerp(c, base.LIP, 0.85 * (1.0 - base.lip_dist(co)))
        c = nh.lerp(c, BOSS, 0.7 * boss_amount(co))
    m = noise.noise(co * 16.0)
    k = (1.0 + 0.08 * m) * (0.95 + 0.08 * (1.0 - nh.smoothstep(0.1, 0.6, noise.cell(co * 65.0))))
    return tuple(max(0.0, x * k) for x in c)


def teeth(mb):
    """Jaws closed (mounts, restorations): the big upper incisors overhang the chin; 1-2 small
    upper post-canines behind the sabre; the lower teeth are hidden inside the mouth."""
    cone = base.cone
    for y, ln, r in ((-0.926, 0.026, 0.0072), (-0.914, 0.032, 0.0082), (-0.900, 0.034, 0.0085),
                     (-0.884, 0.028, 0.0078)):
        _t, lip, w = row_at(base.SKULL_ROWS, y)
        for sx in (1, -1):
            root = Vector((sx * w * 0.74, y, lip + 0.010))
            mb.add(cone(root, Vector((sx * w * 0.80, y + 0.004, lip - ln)), r), base.TOOTH, smooth=False)
    for y in (-0.795, -0.772):
        _t, lip, w = row_at(base.SKULL_ROWS, y)
        for sx in (1, -1):
            root = Vector((sx * w * 0.86, y, lip + 0.008))
            mb.add(cone(root, Vector((sx * w * 0.90, y, lip - 0.012)), 0.0048), base.TOOTH, smooth=False)


def sabres(mb):
    """Huge ivory sabres reaching below the chin, at the edge of the broad snout."""
    for sx in (1, -1):
        _t, lip, w = row_at(base.SKULL_ROWS, SABRE_Y)
        _jt, _jb, jw = row_at(base.JAW_ROWS, SABRE_Y - 0.02)
        x0 = max(w * 0.80, jw + 0.004)
        pts = [Vector((sx * w * 0.70, SABRE_Y, lip + 0.03)),
               Vector((sx * x0, SABRE_Y + 0.002, lip - 0.01)),
               Vector((sx * (x0 + 0.004), SABRE_Y + 0.010, lip - 0.058)),
               Vector((sx * (x0 + 0.002), SABRE_Y + 0.024, lip - 0.105)),
               Vector((sx * x0, SABRE_Y + 0.040, lip - 0.142))]
        mb.add(nh.tube(pts, [0.023, 0.022, 0.018, 0.0115, 0.0], sides=10, scale_xy=(1.0, 0.45)),
               nh.horn_gradient(pts[1], pts[-1], nh.contrast(base.SABRE_ROOT, FLANK), base.SABRE_TIP, start=0.0),
               smooth=True, alpha=nh.IVORY_ALPHA)


def head_details(mb, surf):
    """Eyes set into the side of the head under the supraorbital bosses; nostrils on the snout."""
    top, _lip, _w = row_at(base.SKULL_ROWS, EYE_Y)
    for sx in (1, -1):
        loc, _n = surf.hit((sx * 0.6, EYE_Y, top - 0.048), (-sx, 0, 0))
        if loc is None:
            continue
        e = loc + Vector((-sx * 0.006, 0, 0))
        mb.add(nh.ellipsoid(e, (0.018, 0.022, 0.017), subdivisions=2), base.EYE)
        mb.add(nh.ellipsoid(e + Vector((sx * 0.012, -0.003, 0)), (0.006, 0.010, 0.011), subdivisions=2), base.PUPIL)
        t2, _l2, w2 = row_at(base.SKULL_ROWS, -0.924)
        mb.add(nh.ellipsoid((sx * w2 * 0.6, -0.928, t2 - 0.012), (0.007, 0.007, 0.006), subdivisions=1), base.PUPIL)


def build():
    base.LEG_DATA.clear()
    b = nh.MeshBuilder()
    b.add(loft(densify(base.TORSO, 4), sides=24, power=2.1), FLANK)
    b.add(loft(densify(profile(base.SKULL_ROWS), 3), sides=22, power=2.5), FLANK)
    b.add(oriented((0, -0.58, 0.52), (0.12, 0.08, 0.09)), FLANK)                     # throat
    for sx in (1, -1):
        b.add(oriented((sx * 0.112, -0.585, 0.610), (0.066, 0.070, 0.070)), FLANK)    # bulky jaw muscles
        for c, r in BOSSES:
            b.add(oriented((sx * c[0], c[1], c[2]), r), FLANK)
        b.add(oriented((sx * 0.062, SABRE_Y, 0.52), (0.028, 0.036, 0.046)), FLANK)    # sabre root bulge
        b.add(oriented((sx * 0.075, -0.34, 0.49), (0.095, 0.13, 0.13)), FLANK)        # chest
    # closed lower jaw, fused into the head; the mouth line is a sculpted groove (base.lip_dist)
    b.add(loft(densify(profile(base.JAW_ROWS, 0.95), 3), sides=18, power=3.0), FLANK)
    for sx in (1, -1):
        b.add(oriented((sx * 0.082, -0.68, 0.440), (0.016, 0.055, 0.018)), FLANK)      # dentary boss
    limbs(b)
    claw_tips = base.toes(b)
    fused = b.fuse(voxel=0.0072, smooth=5, smooth_factor=0.5)
    base.sculpt(fused)
    fused = base.decimate(fused, 17000)

    surf = base.Surface(fused)
    mb = nh.MeshBuilder()
    teeth(mb)
    mb.add(fused, body_paint)
    sabres(mb)
    head_details(mb, surf)
    base.claws(mb, claw_tips)
    obj = mb.to_object(NAME, roughness=0.65)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.44, 0.38, 0.27), views=((35, 22), (-90, 6), (25, 65)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        base.render_head(argv[argv.index("--render") + 1])
