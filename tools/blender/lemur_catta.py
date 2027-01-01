"""
Procedural Lemur catta (ring-tailed lemur) (southern Madagascar, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

The ring-tailed lemur: ~2.2 kg, grey above and white below with a white face, black eye patches and
a long tail of 13 black-and-white rings carried upright like a flag.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/lemur_catta.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LemurCatta.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402
import nh_model as nh  # noqa: E402

WHITE = (0.90, 0.89, 0.86)
BLACK = (0.06, 0.06, 0.06)
CROWN = (0.24, 0.23, 0.23)

REST = "--rest" in sys.argv   # lying-down pose (LemurCattaRest.fbx), opt-in: default behaviour unchanged

SPEC = P.make(
    "Strep", "LemurCattaRest" if REST else "LemurCatta", 0.85,
    rest=REST,
    # rebuilt 2026-12-28 (model-iterate): head-body 42 cm, tail 60 cm held up in an S; fox-like
    # face: white face and ear backs, black triangular eye patches, black pointed muzzle, grey
    # crown, amber-yellow eyes (not goggles); tall pointed ears; grey back, brownish rump, white
    # belly; 13 white + 14 black tail rings with a black tip
    length=0.42, shoulder=0.43, hip=0.48,
    head_len=0.17, head_w=0.48, head_h=0.44,
    eye=0.12, eye_pos=(0.2, -0.5, 0.1), eye_fwd=0.7, iris=(0.85, 0.55, 0.1), lid=0.2, brow=0.25,
    ear=0.4, ear_shape="round", ear_w=0.45, ear_cup=0.5, ear_turn=35, ear_angle=30,
    ear_pos=(0.36, 0.12, 0.3), ear_inner=(0.85, 0.83, 0.80),
    snout=0.62, snout_r=(0.22, 0.1), snout_flat=0.95, snout_tilt=12,
    nose_pad=0.8, nostrils=0.2, nostril_style="side",
    tail_len=1.0,
    tail_r=0.045,
    tail_bush=0.5,
    tail_angle=55,
    tail_curl=-60,
    coat=(0.52, 0.50, 0.49),
    back=(0.50, 0.43, 0.38),
    pale=WHITE,
    pale_amt=0.95,
    face_col=None,
    nose_col=BLACK,
)

_BASE_CALL = P.q.Painter.__call__   # the plain coat painter (before the ring patch)


def face_paint(self, co, n):
    """The ring-tail face: white face, grey crown and nape, black eye triangles and muzzle."""
    c = _BASE_CALL(self, co, n)
    L, s = self.L, self.s
    if (co - L.head_c).length > s.head_len * (1.0 + s.snout):
        return c
    ql = L.local(co)
    if ql.y > 0.35:          # behind the head: grey nape
        return c
    c = WHITE
    if ql.z > 0.14 and ql.y > -0.45:      # grey crown between the ears
        c = nh.lerp(WHITE, CROWN, nh.smoothstep(0.14, 0.3, ql.z))
    ex, ey, ez = s.eye_pos
    for sx in (-1, 1):       # eye triangles: round the eye, drawn down toward the muzzle side
        d = P.Vector((ql.x - sx * ex, (ql.y - ey) * 0.8, (ql.z - ez + 0.04) * 1.15))
        r = s.eye * 1.6 + max(0.0, -(ql.z - ez)) * 0.25
        if d.length < r:
            c = nh.lerp(c, BLACK, 1 - nh.smoothstep(r * 0.75, r, d.length))
    tip = P.Vector(L.snout_pt(1.0))
    f = (ql.y - tip.y) / max(1e-4, (-0.25 - tip.y))       # 0 at the tip, 1 at the cranium front
    if f < 0.55:
        c = nh.lerp(c, BLACK, 1 - nh.smoothstep(0.35, 0.55, f))
    return c


P._ORIG = face_paint   # nh_primate.run's tail-ring painter calls this, then paints the rings

if __name__ == "__main__":
    P.run(SPEC, rings=((0.92,0.9,0.86),(0.07,0.07,0.07),13), tip=(0.07,0.07,0.07))
