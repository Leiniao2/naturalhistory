"""
Procedural grey wolf (Canis lupus, Pleistocene to today across the northern
hemisphere) for map colonies.

The largest wild dog, about 1.0-1.5 m long plus the tail: long legs, a deep,
narrow chest, a long muzzle, tall pointed ears and a bushy, hanging tail.
Grizzled grey coat, darker along the back with a dark saddle, paler buff legs
and a cream throat and belly. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/canis_lupus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CanisLupus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402


def nose(mb, L, surf):
    """Black nose pad at the tip of the muzzle."""
    p, _n = surf.hit(L.h(0.8, 0, 0.02), L.F)
    mb.add(nh.ellipsoid(tuple(p), (0.022, 0.016, 0.016), subdivisions=2), (0.05, 0.04, 0.04))

def wolf_marks(saddle, cream, tan, amount=1.0):
    """Grey wolf face and coat marks: a dark grizzled saddle over the shoulders and back, cream
    cheeks, lips, throat and belly, tawny legs and muzzle bridge sides, a dark line down the
    top of the muzzle."""
    def f(co, n, c, s):
        L = q.Layout(s)
        co = Vector(co)
        # saddle: back of the body, from the withers to the hips
        if L.ys - 0.12 < co.y < L.yh + 0.08 and n.z > 0.25:
            k = nh.smoothstep(0.45, 0.85, n.z) * (0.75 + 0.25 * noise.noise(co * 18.0))
            c = nh.lerp(c, saddle, 0.6 * k * amount)
        d = co - L.hb
        t = d.dot(L.F) / s.head_len
        up = d.dot(L.U) / s.head_len
        if -0.25 < t < 1.2 and (d - L.F * d.dot(L.F)).length < s.head_r[1] * 1.9:
            if up < -0.02 or (0.05 < t < 0.55 and abs(co.x) > s.head_r[0] * 0.55 and up < 0.12):
                c = nh.lerp(c, cream, 0.85 * amount)           # cheeks, lips, chin
            elif t > 0.45 and up > 0.02 and abs(co.x) < s.snout_r[0] * 0.9:
                c = nh.lerp(c, saddle, 0.55 * amount)          # dark muzzle bridge
            elif t > 0.45:
                c = nh.lerp(c, tan, 0.6 * amount)
        # throat and chest under the neck
        dn = co - L.neck0
        if dn.dot(L.neck_dir) > -0.05 and n.z < -0.1 and co.y < L.ys + 0.05 and co.z > s.leg_f * 0.8:
            c = nh.lerp(c, cream, 0.8 * nh.smoothstep(-0.1, -0.5, n.z) * amount)
        return c
    return f


SPEC = q.Spec(
    name="CanisLupus",
    leg_f=0.52, leg_h=0.54, length=0.62, girth=(0.14, 0.20), belly=0.85,
    hump=0.12, hump_y=-0.40,
    leg_r=(0.045, 0.05), leg_taper=0.6, foot="paw", stride=0.14,
    neck_len=0.18, neck_angle=28, neck_r=(0.15, 0.16),
    head_len=0.27, head_r=(0.11, 0.10), snout_r=(0.042, 0.048), head_pitch=10, cranium=1.3, jaw=1.1, eye_t=0.40, eye_u=0.40,
    ears="point", ear_size=0.11, mane=0.07,   # thick neck ruff
    tail_len=0.42, tail_r=0.08, tail_tuft=0.085, tail_droop=0.55,   # bushy, hanging, dark tip
    coat=(0.42, 0.39, 0.33), dark=(0.22, 0.20, 0.17), pale=(0.70, 0.64, 0.54),   # linear: grizzled tawny-grey
    mane_col=(0.10, 0.09, 0.08),
    pattern=q.combine(q.lower_legs((0.55, 0.45, 0.33), z1=0.6, amount=0.7),
                      wolf_marks((0.10, 0.09, 0.08), (0.80, 0.76, 0.68), (0.50, 0.36, 0.22))),
    extra_details=nose,
    shag=0.008, voxel=0.014,
)

if __name__ == "__main__":
    q.main(SPEC)
