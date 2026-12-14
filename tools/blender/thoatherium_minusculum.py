"""
Procedural Thoatherium minusculum (Early-Middle Miocene of Patagonia) for map
colonies: a small proterotheriid litoptern, a South American hoofed mammal that
evolved a single-toed, horse-like foot even more reduced than a modern horse's.

Proportions from Scott's 1910 skeleton plate (Princeton Patagonia reports), the
Thoatherium silhouette in the Barinasuchus scale chart and Knight's 1905
restoration (dossier tools/dossiers/animals/thoatherium_minusculum.md): a small,
gazelle-like runner about 70 cm long and ~0.5 m tall at the head, height ~0.68
of length; a compact, deep, slightly arched barrel (chest depth ~0.41 of withers
height) with the croup a little higher than the withers; a short neck carried
at ~35 degrees with the head about level with the withers; a short, pointed
skull (~0.30 of shoulder-hip distance) with a big eye set high and far back;
long, very slender legs (cannons ~half the leg) on single small hooves; a short,
slightly raised tail. Colour inferred from small antelopes: warm fawn-brown,
darker saddle, pale belly, throat and inner legs.
Built with nh_neo_quad.py (extra parts in this script). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/thoatherium_minusculum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ThoatheriumMinusculum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

DARK = (0.30, 0.21, 0.13)


def extra(b, L):
    s = L.s
    gy, gz = s.girth
    c = s.coat
    # arched loins rising to a rounded croup a little above the withers (skeleton: sacrum ~6% higher)
    b.add(nh.ellipsoid((0, L.yh * 0.35, L.axis_z(L.yh * 0.35) + gz * 0.42), (gy * 0.78, s.length * 0.36, gz * 0.55),
                       subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.yh - 0.02, L.zh + gz * 0.45), (gy * 0.95, 0.16, gz * 0.70), subdivisions=3), c)
    # haunches: the big thigh and buttock muscles of a runner, rounding off the rump behind the hip
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * gy * 0.55, L.yh + 0.02, L.zh - gz * 0.35), (gy * 0.55, 0.11, gz * 1.15),
                           subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.yh + gy * 0.55, L.zh + gz * 0.05), (gy * 0.85, 0.07, gz * 0.9), subdivisions=3), c)
    # withers: a low ridge over the shoulder blades
    b.add(nh.ellipsoid((0, L.ys + 0.06, L.zf + gz * 0.62), (gy * 0.55, 0.14, gz * 0.45), subdivisions=3), c)
    # deep ribcage behind the elbows (keel of the chest), so the belly line rises to a tucked-up flank
    b.add(nh.ellipsoid((0, L.ys + 0.09, L.zf - gz * 0.55), (gy * 0.95, 0.19, gz * 1.05), subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.ys + 0.20, L.zf - gz * 0.25), (gy * 1.0, 0.16, gz * 0.95), subdivisions=3), c)
    # neck base: a wedge blending into the chest, not a pipe
    b.add(nh.ellipsoid(tuple(L.neck0 + L.neck_dir * 0.05 + Vector((0, 0.01, -0.03))), (gy * 0.72, 0.10, gz * 0.70),
                       subdivisions=3), c)
    # round jowl of the deep lower jaw (skull plate: mandible deep below the orbit)
    HL = s.head_len
    b.add(nh.ellipsoid(L.h(0.30, 0, -s.head_r[1] / HL * 0.55), (s.head_r[0] * 0.85, HL * 0.16, s.head_r[1] * 0.7),
                       subdivisions=3), c)


def coat(co, n, c, s):
    L = q.Layout(s)
    # darker saddle along the back, fading down the flanks
    if L.ys - 0.05 < co.y < L.yh + s.girth[0] and n.z > 0.35:
        c = nh.lerp(c, DARK, 0.35 * nh.smoothstep(0.35, 0.85, n.z))
    # pale throat under the head and neck
    if co.y < L.ys and n.z < -0.2 and co.z > s.leg_f * 0.9:
        c = nh.lerp(c, s.pale, 0.7 * nh.smoothstep(-0.2, -0.6, n.z))
    return c


PATTERN = q.combine(coat, q.lower_legs((0.36, 0.26, 0.17), z1=0.40, amount=0.6),
                    q.face((0.40, 0.30, 0.20), t0=0.86, amount=0.6))


SPEC = q.Spec(
    name="ThoatheriumMinusculum",
    leg_f=0.50, leg_h=0.53, length=0.60, girth=(0.110, 0.120), belly=1.0,
    leg_r=(0.031, 0.031), leg_taper=0.45, foot="hoof", foot_r=1.05, stride=0.13,
    neck_len=0.21, neck_angle=40, neck_r=(0.095, 0.062),
    head_len=0.21, head_r=(0.058, 0.064), snout_r=(0.026, 0.034), head_pitch=48, cranium=1.0, jaw=1.0,
    eye_t=0.30, eye_u=0.40, eye_r=0.016,
    ears="point", ear_size=0.075,
    tail_len=0.17, tail_r=0.022, tail_droop=0.45,
    coat=(0.60, 0.43, 0.26), dark=(0.36, 0.25, 0.15), pale=(0.90, 0.84, 0.72),
    shag=0.0, countershade=0.65, pattern=PATTERN,
    voxel=0.010, max_tris=3800, extra=extra,
)

if __name__ == "__main__":
    q.main(SPEC)
