"""
Procedural Archaeolemur majori (monkey lemur) (Madagascar, Holocene (subfossil)) for map colonies. Built with nh_primate.py (nh_pal_quad).

The 'monkey lemur': a baboon-like ground-living lemur of ~18-26 kg with a short robust face,
large flat incisors instead of a tooth comb, strong jaws for hard food, and sturdy limbs
for walking on the ground as well as in trees.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archaeolemur_majori.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchaeolemurMajori.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (ArchaeolemurMajoriRest.fbx), opt-in: default behaviour unchanged

SPEC = P.make(
    "Monkey", "ArchaeolemurMajoriRest" if REST else "ArchaeolemurMajori", 1.25,
    rest=REST,
    # rebuilt 2026-12-28 (model-iterate): a short-limbed, stocky, baboon-like ground lemur:
    # trunk low (relatively short limbs), short broad muzzle with a lemur rhinarium, big forward
    # orbits, robust jaw, long bushy tail carried up in an arch, grey coat with a paler belly
    # (after the Wikimedia Archaeolemur edwardsi restoration; coat inferred)
    length=0.5, shoulder=0.52, hip=0.52, width=0.15, depth=0.165, belly=1.05,
    fore_r=0.05, hind_r=0.058, shin=0.72, foot_r=0.04, stride=0.06,
    neck_len=0.09, neck_angle=24,
    head_len=0.2, head_w=0.54, head_h=0.5,
    snout=0.5, snout_r=(0.28, 0.15), snout_flat=1.1, snout_tilt=14, jaw=0.95, jaw_r=0.25,
    nose_col=(0.08, 0.06, 0.06), nose_pad=0.75, nostrils=0.2, nostril_style='side', nostril_z=0.1,
    eye=0.1, eye_pos=(0.18, -0.5, 0.12), eye_fwd=0.8, iris=(0.55, 0.32, 0.08),
    brow=0.7, cheek=0.12,
    ear=0.21, ear_shape="round", ear_pos=(0.42, 0.06, 0.3), ear_cup=0.5, ear_turn=30,
    tail_len=0.9, tail_r=0.06, tail_bush=0.9, tail_angle=70, tail_curl=-70,
    coat=(0.52, 0.50, 0.47), back=(0.44, 0.42, 0.40), pale=(0.74, 0.72, 0.68), pale_amt=0.7,
    face_col=(0.36, 0.34, 0.33), muzzle_col=(0.14, 0.12, 0.11),
)


BUFF = (0.66, 0.57, 0.46)
_Base = P.q.Painter


class Painter(_Base):
    """The restoration's warm buff rump and bushy tail on a grey body."""

    def __call__(self, co, n):
        c = _Base.__call__(self, co, n)
        L = self.L
        return P.nh.lerp(c, BUFF, 0.85 * P.nh.smoothstep(L.hp.y - 0.05, L.hp.y + 0.12, co.y))


P.q.Painter = Painter


if __name__ == "__main__":
    P.run(SPEC)
