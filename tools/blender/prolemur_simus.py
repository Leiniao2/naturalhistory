"""
Procedural Prolemur simus (greater bamboo lemur) (eastern Madagascar, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

The greater bamboo lemur: ~2.7 kg, grey-brown with white ear tufts and cheeks, a short broad
muzzle and strong teeth to split giant bamboo, a specialist that eats the shoots and pith
of toxic bamboo.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/prolemur_simus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProlemurSimus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402
import nh_model as nh  # noqa: E402

CROWN = (0.50, 0.33, 0.20)   # rufous-brown crown and nape
TUFT = (0.90, 0.88, 0.84)    # the white ear tufts
FACE = (0.17, 0.15, 0.14)    # bare dark grey face and blunt muzzle

REST = "--rest" in sys.argv   # lying-down pose (ProlemurSimusRest.fbx), opt-in: default behaviour unchanged

SPEC = P.make(
    "Strep", "ProlemurSimusRest" if REST else "ProlemurSimus", 0.85,
    rest=REST,
    # rebuilt 2026-12-28 (model-iterate): head-body ~40 cm, tail ~45 cm, ~2.4 kg; a stocky,
    # thick-furred grey-brown lemur with a rufous crown, conspicuous white ear tufts, a short
    # blunt dark-grey muzzle, small brown-orange eyes and a long, thick, evenly furred tail
    # (iNat photos, Max Omick et al.)
    width=0.11, depth=0.125, belly=1.08,
    head_len=0.18, head_w=0.56, head_h=0.5,
    snout=0.34, snout_r=(0.27, 0.16), snout_flat=1.2, snout_tilt=16, jaw=0.9, jaw_r=0.22,
    eye=0.105, eye_pos=(0.2, -0.5, 0.1), eye_fwd=0.75, iris=(0.55, 0.30, 0.10), lid=0.2, brow=0.3,
    ear=0.27, ear_shape="round", ear_angle=55, ear_cup=0.0,
    nose_pad=0.8, nostrils=0.2, nostril_style="side",
    tail_len=0.95, tail_r=0.045, tail_bush=0.65, tail_angle=-2, tail_curl=-35,
    coat=(0.42, 0.37, 0.31),
    back=(0.36, 0.31, 0.26),
    pale=(0.62, 0.58, 0.50),
    pale_amt=0.5,
    face_col=(0.26, 0.22, 0.19),
    muzzle_col=FACE,
    nose_col=(0.08, 0.07, 0.07),
)

_Base = P.q.Painter


class Painter(_Base):
    """Rufous crown and nape, white ear tufts (the fused round ears)."""

    def __call__(self, co, n):
        c = _Base.__call__(self, co, n)
        L, s = self.L, self.s
        if (co - L.head_c).length > s.head_len * 1.3:
            return c
        ql = L.local(co)
        if ql.y > -0.3 and ql.z > 0.05:
            c = nh.lerp(c, CROWN, 0.85 * nh.smoothstep(0.05, 0.25, ql.z))
        for sx in (-1, 1):
            base = P.Vector((sx * s.head_w * 0.6, 0.18, s.head_h * 0.75))
            if (ql - base).length < s.ear * 1.1 and ql.z > s.head_h * 0.62:
                c = TUFT
        return c


P.q.Painter = Painter


if __name__ == "__main__":
    P.run(SPEC)
