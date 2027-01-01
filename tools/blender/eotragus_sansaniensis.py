"""
Procedural Eotragus sansaniensis (Early-Middle Miocene, ~20-12 Ma, Europe and
Asia), one of the oldest bovids with true permanent horn cores, for map
colonies. A small, slender woodland browser on the plan of its living
relatives in the Boselaphini, the four-horned antelope (Tetracerus) and the
duikers' build: rump a little higher than the shoulders, slim legs, a short
neck, a narrow, tapering head with big eyes and large leaf ears, and short,
almost straight, slightly back-curved (scimitar) horns rising above the eyes
and sloping back in the plane of the face. Coat inferred from Tetracerus:
yellow-brown above, white belly and inner legs, dark fronts to the lower legs,
a darker face blaze.
See tools/dossiers/animals/eotragus_sansaniensis.md.

Built with nh_neo_quad.py plus the bovid head kit in bos_primigenius.py
(install). Faces -Y, pivot on the ground.

--rest: the lying-down pose (EotragusSansaniensisRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
the bovid head kit (bov.head, also used and already rest-proven by bos_primigenius.py) is placed
through nh_neo_quad's own Layout, so it settles down with the rest of the body with no separate
change.

Usage:
  blender --background --python tools/blender/eotragus_sansaniensis.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/EotragusSansaniensis.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
import bos_primigenius as bov  # noqa: E402  (bovid head kit)

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

COAT = (0.58, 0.42, 0.25)
DARK = (0.30, 0.20, 0.12)
WHITE = (0.88, 0.85, 0.78)

# Small-antelope head (four-horned antelope / duiker photos): cranium rounded, orbits large and
# high, face tapering to a narrow muzzle, bare black rhinarium; head ~0.20 of trunk+neck.
HEAD = [
    (-0.06, 0.12, -0.17, 0.16),
    (0.04, 0.19, -0.25, 0.215),
    (0.18, 0.21, -0.29, 0.235),
    (0.32, 0.19, -0.27, 0.225),
    (0.46, 0.15, -0.22, 0.17),
    (0.62, 0.12, -0.18, 0.13),
    (0.78, 0.10, -0.155, 0.11),
    (0.90, 0.09, -0.13, 0.105),
    (0.97, 0.07, -0.10, 0.095),
    (1.01, 0.03, -0.05, 0.065),
]

HORN = dict(root=(0.24, 0.10, 0.17), r0=0.065, r1=0.012, taper=0.8, sides=10,
            pts=[(0.02, -0.06, 0.18), (0.035, -0.14, 0.34), (0.045, -0.24, 0.46), (0.05, -0.34, 0.53)],
            ridges=0.06, ridge_step=0.05,
            color=(0.24, 0.20, 0.16), tip_color=(0.08, 0.07, 0.06), dark_from=0.4)


def coat_pattern(co, n, c, s):
    """White belly and inner thighs, dark fronts of the lower legs, a dark blaze down the face."""
    L = q.Layout(s)
    if L.ys - 0.05 < co.y < L.yh + 0.05 and n.z < -0.35 and co.z > s.leg_f * 0.85:
        c = nh.lerp(c, WHITE, nh.smoothstep(-0.35, -0.7, n.z))
    if co.z < s.leg_f * 0.6 and n.y < -0.2:
        c = nh.lerp(c, DARK, 0.75 * nh.smoothstep(-0.2, -0.6, n.y))
    t, u, x, r = bov.head_tu(co, s)
    if 0.3 < t < 0.95 and r < 0.4 and x < 0.06 and u > 0.05:
        c = nh.lerp(c, DARK, 0.6 * nh.smoothstep(0.06, 0.02, x))
    if 0.0 < t < 1.1 and r < 0.4 and u < -0.12:   # pale chin and throat
        c = nh.lerp(c, WHITE, 0.7 * nh.smoothstep(-0.12, -0.18, u))
    return c


def body_shape(b, L):
    """A deep chest and a round, high rump, so the flank between them tucks up (the builder's trunk
    alone is an even sausage)."""
    s = L.s
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, L.ys - gy * 0.05, L.zf - gz * 0.12), (gy * 0.98, gy * 1.15, gz * 1.05), subdivisions=3), COAT)
    b.add(nh.ellipsoid((0, L.yh + gy * 0.05, L.zh + gz * 0.06), (gy * 0.97, gy * 1.10, gz * 1.0), subdivisions=3), COAT)


FACE = dict(
    HEAD=HEAD, eye_t=0.36, orbit=0.035, orbit_z=0.45, cheek=0.015, nares=0.010, flat=2.6, jaw_narrow=0.4,
    muzzle=None, nose_col=(0.06, 0.05, 0.05),
    ear=dict(at=(0.08, 0.18, 0.12), dir=(0.80, 0.35, 0.55), open=(0.25, -1.0, 0.2), len=0.50, wid=0.15, cup=0.06,
             inner=(0.86, 0.80, 0.70)),
    horns=[HORN],
    nostril=0.040, nostril_s=0.05, nostril_u=0.01, mouth_u=-0.08, mouth_step=0.035,
    pattern=coat_pattern, body_extra=body_shape,
)

SPEC = q.Spec(
    name="EotragusSansaniensisRest" if REST else "EotragusSansaniensis",
    rest=REST,
    leg_f=0.37, leg_h=0.42, length=0.50, girth=(0.112, 0.128), belly=1.0,
    leg_r=(0.030, 0.034), leg_taper=0.50, foot="hoof", foot_r=0.95, stride=0.10,
    neck_len=0.20, neck_angle=36, neck_r=(0.070, 0.050),
    head_len=0.20, head_r=(0.018, 0.018), snout_r=(0.012, 0.012), head_pitch=36, jaw=0.0,
    eye_t=0.36, eye_u=0.13 * 0.20 / 0.018, eye_r=0.0125, ears="none",
    tail_len=0.12, tail_r=0.012, tail_tuft=0.012, tail_droop=0.7,
    coat=COAT, dark=DARK, pale=WHITE, hoof_col=(0.12, 0.10, 0.08), countershade=0.35,
    pattern=bov.face_paint, extra=bov.head, extra_details=bov.face_details,
    voxel=0.0075, max_tris=2850,
)

if __name__ == "__main__":
    bov.install(FACE)
    q.main(SPEC)
