"""
Procedural Tapirus polkensis (late Miocene - early Pliocene of North America; the Gray Fossil Site,
Tennessee), a small dwarf tapir of ~125 kg, for map colonies.

Built on tapirus_indicus.py's tapir (Kit: lofted trunk, deep crested neck, deep head with the
drooping proboscis, cupped oval ears, 4/3-toed feet), scaled to 0.75 (125 kg against the Malayan
tapir's ~300 kg: (125/300)^(1/3) = 0.75 -> rump ~0.75 m, head and body ~1.5 m), with a lowland-tapir
(T. terrestris) back line: withers nearly as high as the rump, a low crest of mane along the neck.
Coat inferred from living American tapirs (no fossil evidence for colour): plain dark grey-brown,
paler grey-buff cheeks, throat and chest, white ear rims. Tooth and skull details in
tools/dossiers/animals/tapirus_polkensis.md. Faces -Y, pivot on the ground.

--rest: the lying-down pose (TapirusPolkensisRest.fbx, species.json restModel). Built entirely on
tapirus_indicus.py's Kit mechanism (ti.install() swaps in its trunk/neck_head/Layout, all REST-aware
there via PolKit's inherited Kit.trunk_rows()/neck_rows()/head_base()/REST_DROP), so this script only
needed to make its own local absolute-coordinate parts (coat() pattern, mane()) REST-aware the same
way. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/tapirus_polkensis.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/TapirusPolkensis.fbx (--rest: ...Rest.fbx)
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
import tapirus_indicus as ti  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

COAT = (0.25, 0.20, 0.165)
PALE = (0.55, 0.48, 0.40)
SCALE = 0.75


class PolKit(ti.Kit):
    # lowland-tapir back: withers 0.95 of the rump, a mane crest on the neck
    TRUNK = [
        (0.818, 0.72, 0.60, 0.04),
        (0.800, 0.80, 0.50, 0.12),
        (0.765, 0.870, 0.455, 0.190),
        (0.700, 0.935, 0.430, 0.240),
        (0.600, 0.970, 0.418, 0.268),
        (0.440, 0.980, 0.405, 0.288),
        (0.240, 0.970, 0.395, 0.298),
        (0.040, 0.950, 0.400, 0.288),
        (-0.100, 0.935, 0.415, 0.260),
        (-0.220, 0.925, 0.440, 0.225),
        (-0.320, 0.900, 0.470, 0.185),
        (-0.390, 0.850, 0.520, 0.150),
    ]
    NECK = [
        (-0.120, 0.900, 0.500, 0.175),
        (-0.250, 0.930, 0.460, 0.190),
        (-0.340, 0.920, 0.420, 0.175),
        (-0.430, 0.880, 0.390, 0.160),
        (-0.500, 0.830, 0.380, 0.140),
        (-0.560, 0.770, 0.400, 0.130),
        (-0.600, 0.710, 0.420, 0.115),
    ]


K = PolKit(SCALE)
ti.K = K
ti.EAR_BASE = COAT


def coat(co, n, c, s):
    """Plain dark grey-brown; paler cheeks, throat and chest; darker legs; the hooves kept."""
    k = K.k
    y, z_ground = co[1] / k, co[2] / k
    # the thresholds below were measured standing; evaluate against the standing-equivalent
    # height, but keep the hoof check (just below) ground-relative, as saddle() does in
    # tapirus_indicus.py
    z = z_ground + K.REST_DROP if s.rest else z_ground
    base = COAT
    if True:
        p = math.radians(K.HEAD_PITCH)
        F, U = Vector((0, -math.cos(p), -math.sin(p))), Vector((0, -math.sin(p), math.cos(p)))
        d = Vector(co) - Vector(K.head_base(s.rest)) * k
        t = d.dot(F) / (K.HEAD_LEN * k)
        u = d.dot(U) / (K.HEAD_LEN * k)
        cheek = nh.smoothstep(-0.05, -0.20, u) * nh.smoothstep(0.85, 0.6, t) * nh.smoothstep(-0.2, 0.05, t)
        base = nh.lerp(base, PALE, 0.75 * cheek)
    throat = nh.smoothstep(0.12, 0.06, abs(co[0] / k)) * nh.smoothstep(-0.36, -0.48, y) * nh.smoothstep(0.62, 0.48, z) * nh.smoothstep(0.30, 0.42, z)
    base = nh.lerp(base, PALE, 0.55 * throat)
    base = nh.lerp(base, tuple(x * 0.7 for x in COAT), nh.smoothstep(0.35, 0.15, z))
    base = nh.lerp(base, tuple(x * 0.75 for x in base), 0.35 * nh.smoothstep(0.4, 0.95, n[2]))
    base = nh.lerp(base, tuple(x * 0.85 for x in base), 0.4 * max(0.0, noise.noise(Vector(co) * (9.0 / k))))
    hoof = max(0.0, min(1.0, (nh.luminance(c) - 0.09) / (nh.luminance(ti.HOOF) - 0.09)))
    if hoof > 0 and z_ground < 0.06:
        return nh.lerp(base, ti.HOOF, hoof)
    return base


def mane(b, L):
    """A low, short-haired crest of mane along the top of the neck (as in T. terrestris)."""
    drop = K.REST_DROP if L.s.rest else 0.0
    pts = [K.v(0, -0.20, 0.915 - drop), K.v(0, -0.33, 0.925 - drop), K.v(0, -0.45, 0.88 - drop),
           K.v(0, -0.53, 0.815 - drop)]
    b.add(nh.tube([tuple(p) for p in pts], [0.015 * K.k, 0.03 * K.k, 0.03 * K.k, 0.015 * K.k], sides=10,
                  scale_xy=(0.8, 1.0)), COAT)


SPEC = q.Spec(
    name="TapirusPolkensisRest" if REST else "TapirusPolkensis",
    rest=REST,
    leg_f=0.44 * SCALE, leg_h=0.42 * SCALE, length=0.80 * SCALE, girth=(0.30 * SCALE, 0.28 * SCALE),
    leg_r=(0.11 * SCALE, 0.13 * SCALE),   # see tapirus_indicus.py: the walking leg's real thickness,
    #                                       read only by the generic REST fallback legs / rest_spec()
    stride=0.10 * SCALE,
    head_len=PolKit.HEAD_LEN * SCALE, head_r=(0.09 * SCALE, 0.11 * SCALE), snout_r=(0.03, 0.03),
    head_pitch=PolKit.HEAD_PITCH,
    eye_t=PolKit.EYE_T, eye_u=PolKit.EYE_U / (0.11 / PolKit.HEAD_LEN), eye_r=0.0095 * SCALE, ears="none",
    tail_len=0.05, tail_r=0.015,
    coat=COAT, dark=COAT, pale=PALE, hoof_col=ti.HOOF, countershade=0.0, pattern=coat,
    voxel=0.012 * SCALE, max_tris=5000,
    extra=mane, extra_details=ti.face_details,
)

if __name__ == "__main__":
    ti.install(SPEC)
    q.main(SPEC)
