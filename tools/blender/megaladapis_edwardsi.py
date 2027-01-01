"""
Procedural Megaladapis edwardsi (koala lemur) (Madagascar, Holocene (subfossil)) for map colonies. Built with nh_primate.py (nh_pal_quad).

The koala lemur: a ~1.4 m, 50-85 kg leaf-eater that clung to tree trunks like a koala, with
long grasping arms and legs, a huge elongated skull with a broad rhino-like muzzle, small
side-facing eyes and powerful jaws for cropping tough leaves.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/megaladapis_edwardsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegaladapisEdwardsi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402
import nh_model as nh  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (MegaladapisEdwardsiRest.fbx), opt-in: default behaviour unchanged

SPEC = P.make(
    "Strep", "MegaladapisEdwardsiRest" if REST else "MegaladapisEdwardsi", 1.9,
    rest=REST,
    # rebuilt 2026-12-28 (model-iterate): the koala lemur after its skeleton (Jungers, Godfrey):
    # forelimbs much longer than hind limbs (intermembral index ~115-120), so the shoulders stand
    # well above the hips; huge grasping hands and feet; a short trunk; a long, low, heavy skull
    # (~30 cm) with a long broad muzzle and a broad fleshy upper lip (no upper incisors), small
    # eyes set high and to the side under a straight brow, small round ears; tail very short.
    # Coat inferred (brown-grey, like the living sportive lemurs Lepilemur, its nearest kin).
    face="default", eye_style="set",
    length=0.42, shoulder=0.62, hip=0.5, width=0.13, depth=0.155, belly=1.05,
    fore_r=0.05, hind_r=0.056, shin=0.72, foot="hand", foot_r=0.052, toes=5, hock=0.1, stride=0.07,
    neck_len=0.11, neck_angle=14, neck_r=0.075,
    head_len=0.22, head_w=0.4, head_h=0.38,
    snout=0.85, snout_r=(0.25, 0.14), snout_flat=1.1, snout_tilt=10, jaw=0.95, jaw_r=0.22,
    eye=0.075, eye_pos=(0.28, -0.32, 0.18), eye_fwd=0.45, eye_sink=0.5, lid=0.2, iris=(0.45, 0.28, 0.08),
    brow=0.45, brow_bar=False, orbit_rim=0.0,
    nose_pad=0.8, nostrils=0.2, nostril_style="side",
    lip=0.012, lip_r=0.05, lip_corner=0.15,
    ear=0.26, ear_shape="round", ear_w=0.5, ear_cup=0.45, ear_turn=30, ear_pos=(0.34, 0.2, 0.28),
    tail_len=0.06, tail_r=0.03, tail_bush=0.3, tail_angle=-60,
    coat=(0.47, 0.41, 0.35), back=(0.36, 0.30, 0.25), pale=(0.70, 0.65, 0.58), pale_amt=0.55,
    muzzle_col=(0.15, 0.13, 0.12), nose_col=(0.08, 0.07, 0.06),
    voxel=0.01, max_tris=12000,
)


_Base = P.q.Painter


class Painter(_Base):
    """Face after the M. grandidieri reconstruction (Wikimedia): the muzzle and the band through the
    eyes dark, the cheeks, ear region and crown pale grey-buff."""

    def __call__(self, co, n):
        c = _Base.__call__(self, co, n)
        L, s = self.L, self.s
        if (co - L.head_c).length > s.head_len * (1.1 + s.snout):
            return c
        ql = L.local(co)
        if ql.y > 0.5:
            return c
        ey = s.eye_pos[1]
        dark = 1 - nh.smoothstep(ey + 0.02, ey + 0.16, ql.y)
        pale = (0.70, 0.65, 0.57)
        c = nh.lerp(c, pale, 0.8 * (1 - dark) * nh.smoothstep(-0.35, 0.0, ql.z))
        return nh.lerp(c, (0.17, 0.15, 0.14), 0.85 * dark)


P.q.Painter = Painter


if __name__ == "__main__":
    P.run(SPEC)
