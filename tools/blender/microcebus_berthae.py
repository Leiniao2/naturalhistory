"""
Procedural Microcebus berthae (Madame Berthe's mouse lemur) (western Madagascar, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

The smallest living primate, ~9 cm long and ~30 g, a nocturnal reddish-brown mouse lemur with
huge dark eyes, big thin ears and a long tail, living in the dry forest of Kirindy.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/microcebus_berthae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MicrocebusBerthae.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402
import nh_model as nh  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (MicrocebusBerthaeRest.fbx), opt-in: default behaviour unchanged

SPEC = P.make(
    "Strep", "MicrocebusBerthaeRest" if REST else "MicrocebusBerthae", 0.2,
    rest=REST,
    # rebuilt 2026-12-28 (model-iterate): the smallest primate (~30 g, head-body 9-9.5 cm, tail
    # ~13.5 cm): a compact, round-backed body on short crouched limbs, a big round head with a
    # very short snout and pink nose, huge forward eyes set in the face (dark-ringed), large thin
    # rounded ears, a long thin tail; rufous-tawny above with a darker mid-back, cream-grey belly,
    # a pale stripe between the eyes down the nose (Microcebus photos, iNat; Rasoloarison et al. 2000)
    length=0.32, shoulder=0.32, hip=0.37, width=0.1, depth=0.115, belly=1.08, arch=0.02,
    fore_r=0.032, hind_r=0.05, shin=0.62, foot_r=0.032, stride=0.05,
    neck_len=0.06, neck_angle=25, neck_r=0.07,
    head_len=0.2, head_w=0.58, head_h=0.52,
    snout=0.3, snout_r=(0.2, 0.1), snout_tilt=16,
    eye=0.19, eye_pos=(0.22, -0.46, 0.1), eye_fwd=0.75, eye_sink=0.35, lid=0.0,
    iris=(0.55, 0.30, 0.08), orbit_rim=0.12, brow=0.0,
    ear=0.42, ear_shape="round", ear_w=0.5, ear_cup=0.45, ear_turn=35, ear_angle=30,
    ear_pos=(0.38, 0.12, 0.32), ear_inner=(0.78, 0.6, 0.5),
    nose_pad=0.6, nostrils=0.2, nostril_style="side", nose_col=(0.75, 0.52, 0.5),
    tail_len=1.05, tail_r=0.032, tail_bush=0.25, tail_angle=-8, tail_curl=-20,
    coat=(0.70, 0.44, 0.22), back=(0.52, 0.30, 0.14), pale=(0.88, 0.83, 0.72), pale_amt=0.85,
    muzzle_col=None,
)

_Base = P.q.Painter


class Painter(_Base):
    """Pale stripe between the eyes down the nose bridge; dark rings round the eyes."""

    def __call__(self, co, n):
        c = _Base.__call__(self, co, n)
        L, s = self.L, self.s
        if (co - L.head_c).length > s.head_len * 1.2:
            return c
        ql = L.local(co)
        ex, ey, ez = s.eye_pos
        for sx in (-1, 1):
            d = P.Vector((ql.x - sx * ex, (ql.y - ey) * 0.7, ql.z - ez))
            c = nh.lerp(c, (0.30, 0.17, 0.09), 0.7 * (1 - nh.smoothstep(s.eye * 1.15, s.eye * 1.5, d.length)))
        if abs(ql.x) < 0.05 and ql.y < -0.3 and ql.z > -0.1:
            c = nh.lerp(c, (0.92, 0.88, 0.80), 0.8 * (1 - nh.smoothstep(0.015, 0.045, abs(ql.x))))
        return c


P.q.Painter = Painter


if __name__ == "__main__":
    P.run(SPEC)
