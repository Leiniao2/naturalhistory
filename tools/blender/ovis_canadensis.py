"""
Procedural Ovis canadensis (bighorn sheep; Pleistocene to today, western North
America) for map colonies.

Ram (default): head-body ~1.6-1.85 m, ~0.9-1.05 m at the shoulder, stocky and
deep-chested on fairly short, strong legs, a thick neck, a blunt, slightly
Roman-nosed head with a white muzzle and prominent eyes, small pointed ears,
and the massive horns: rising from the top of the skull, sweeping back, down
round behind and below the ear and forward beside the cheek, the tip flaring
outward (up to a full curl), heavy-ridged and yellow-brown. Grey-brown to
chocolate coat, a big white rump patch round the short dark tail, white muzzle,
white belly edge and white backs of the legs.
--female: the ewe (OvisCanadensisFemale, species.json femaleModel): smaller,
slimmer neck, short slender horns curving up and back.
See tools/dossiers/animals/ovis_canadensis.md.

Built with nh_neo_quad.py plus the bovid head kit in bos_primigenius.py
(install). Faces -Y, pivot on the ground.

--rest: the resting/chewing-cud pose (OvisCanadensisRest.fbx / OvisCanadensisFemaleRest.fbx,
species.json restModel / femaleRestModel) - nh_neo_quad.py's generic opt-in rest=True lying-down
sphinx pose (see ursus_maritimus.py for the mechanism); the bovid head/horns (bos_primigenius.py's
install(), extra=head) are placed through nh_neo_quad's own Layout.h() so they settle down with
the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/ovis_canadensis.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/OvisCanadensis.fbx (OvisCanadensisFemale.fbx with --female;
--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
import bos_primigenius as bov  # noqa: E402  (bovid head kit)

FEMALE = "--female" in sys.argv
REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = ("OvisCanadensisFemale" if FEMALE else "OvisCanadensis") + ("Rest" if REST else "")

COAT = (0.46, 0.35, 0.25)       # grey-brown
DARK = (0.30, 0.22, 0.15)
WHITE = (0.90, 0.87, 0.80)
HORN = (0.66, 0.55, 0.38)       # yellow-brown, a little darker and greyer toward the tip
HORN_TIP = (0.50, 0.42, 0.30)

# Sheep head (bighorn side and front photos): broad between the horn bases, orbits prominent at the
# sides, a fairly long, slightly convex face, blunt muzzle with a white patch; head ~0.30 m.
HEAD = [
    (-0.06, 0.12, -0.18, 0.18),
    (0.04, 0.22, -0.27, 0.25),
    (0.18, 0.25, -0.31, 0.27),
    (0.32, 0.22, -0.29, 0.255),
    (0.46, 0.185, -0.25, 0.20),
    (0.62, 0.16, -0.21, 0.165),
    (0.76, 0.15, -0.19, 0.155),
    (0.88, 0.135, -0.17, 0.155),
    (0.95, 0.115, -0.145, 0.145),
    (0.995, 0.06, -0.08, 0.10),
]

# Ram horn: from the top of the skull behind the orbits up and back, down round behind and below
# the ear, forward beside the jaw and out (a ~7/8 curl, as in mature rams in the photos); massive
# at the base (~40 cm circumference), transverse growth ridges, slightly triangular section.
RAM_HORN = dict(root=(0.20, 0.14, 0.20), r0=0.20, r1=0.075, taper=1.2, flat=0.85, sides=14,
                pts=[(0.12, -0.18, 0.26), (0.30, -0.50, 0.28), (0.44, -0.74, 0.02), (0.50, -0.66, -0.36),
                     (0.52, -0.36, -0.56), (0.56, -0.10, -0.50), (0.66, 0.06, -0.32)],
                ridges=0.075, ridge_step=0.045, color=HORN, tip_color=HORN_TIP, dark_from=0.5)
EWE_HORN = dict(root=(0.20, 0.11, 0.20), r0=0.075, r1=0.02, taper=1.0, sides=10,
                pts=[(0.03, -0.10, 0.20), (0.07, -0.26, 0.32), (0.10, -0.44, 0.34), (0.12, -0.56, 0.26)],
                ridges=0.04, ridge_step=0.04, color=(0.60, 0.52, 0.40), tip_color=(0.42, 0.36, 0.28), dark_from=0.5)


def coat_pattern(co, n, c, s):
    """White rump patch round the tail, white belly edge and backs of the legs, darker shoulders
    and fronts of the legs."""
    L = q.Layout(s)
    gy, gz = s.girth
    if co.y > L.yh - gy * 0.2 and n.y > 0.15 and co.z > s.leg_h * 0.55 and abs(co.x) < gy * 1.0:
        c = nh.lerp(c, WHITE, nh.smoothstep(0.15, 0.45, n.y) * nh.smoothstep(gy * 1.0, gy * 0.6, abs(co.x)))
    if L.ys < co.y < L.yh and n.z < -0.55 and co.z > s.leg_f * 0.8:
        c = nh.lerp(c, WHITE, 0.8 * nh.smoothstep(-0.55, -0.85, n.z))
    if co.z < s.leg_h * 0.75:
        if n.y > 0.3:
            c = nh.lerp(c, WHITE, 0.8 * nh.smoothstep(0.3, 0.7, n.y))
        elif n.y < -0.2:
            c = nh.lerp(c, DARK, 0.6 * nh.smoothstep(-0.2, -0.6, n.y))
    return c


def thick_neck(b, L):
    """The ram's thick, muscular neck and deep chest (the builder's neck is a plain tube)."""
    s = L.s
    gy, gz = s.girth
    n0, n1 = L.neck0, L.head0
    b.add(nh.ellipsoid(tuple(n0.lerp(n1, 0.35)), (s.neck_r[0] * 0.95, s.neck_len * 0.45, s.neck_r[0] * 1.05),
                       subdivisions=3), COAT)
    b.add(nh.ellipsoid((0, L.ys - gy * 0.15, s.leg_f + gz * 0.65), (gy * 0.85, gy * 0.9, gz * 0.80), subdivisions=3), COAT)
    b.add(nh.ellipsoid((0, (L.ys + L.yh) * 0.5, L.axis_z(0) - gz * 0.05), (gy * 1.08, s.length * 0.42, gz * 1.0),
                       subdivisions=3), COAT)


FACE = dict(
    HEAD=HEAD, eye_t=0.34, orbit=0.04, orbit_z=0.40, cheek=0.02, nares=0.012, flat=2.8, jaw_narrow=0.35,
    muzzle=WHITE, muzzle_from=0.80, nose_col=(0.30, 0.26, 0.24),
    ear=dict(at=(0.12, 0.2, 0.02), dir=(1.0, 0.55, 0.15), open=(0.3, -1.0, 0.3), len=0.25, wid=0.08, cup=0.035,
             inner=(0.80, 0.74, 0.66)),
    horns=[EWE_HORN if FEMALE else RAM_HORN],
    nostril=0.04, nostril_s=0.06, nostril_u=0.02, mouth_u=-0.09, mouth_step=0.035,
    pattern=coat_pattern, body_extra=thick_neck,
)

if FEMALE:
    SPEC = q.Spec(
        name=NAME,
        rest=REST,
        leg_f=0.44, leg_h=0.46, length=0.60, girth=(0.16, 0.20), belly=1.0,
        leg_r=(0.048, 0.052), leg_taper=0.50, foot="hoof", foot_r=1.0, stride=0.10,
        neck_len=0.28, neck_angle=34, neck_r=(0.10, 0.075),
        head_len=0.25, head_r=(0.02, 0.02), snout_r=(0.012, 0.012), head_pitch=42, jaw=0.0,
        eye_t=0.34, eye_u=0.12 * 0.25 / 0.02, eye_r=0.016, ears="none",
        tail_len=0.10, tail_r=0.018, tail_droop=0.75,
        coat=COAT, dark=DARK, pale=WHITE, hoof_col=(0.14, 0.12, 0.10), countershade=0.35,
        pattern=bov.face_paint, extra=bov.head, extra_details=bov.face_details,
        shag=0.004, voxel=0.011, max_tris=3200,
    )
else:
    SPEC = q.Spec(
        name=NAME,
        rest=REST,
        leg_f=0.48, leg_h=0.50, length=0.70, girth=(0.19, 0.24), belly=1.0,
        leg_r=(0.058, 0.062), leg_taper=0.50, foot="hoof", foot_r=1.0, stride=0.11,
        neck_len=0.28, neck_angle=42, neck_r=(0.15, 0.11),
        head_len=0.28, head_r=(0.02, 0.02), snout_r=(0.012, 0.012), head_pitch=40, jaw=0.0,
        eye_t=0.34, eye_u=0.12 * 0.28 / 0.02, eye_r=0.018, ears="none",
        tail_len=0.11, tail_r=0.02, tail_droop=0.75,
        coat=COAT, dark=DARK, pale=WHITE, hoof_col=(0.14, 0.12, 0.10), countershade=0.35,
        pattern=bov.face_paint, extra=bov.head, extra_details=bov.face_details,
        shag=0.004, voxel=0.012, max_tris=3600,
    )

if __name__ == "__main__":
    bov.install(FACE)
    q.main(SPEC)
