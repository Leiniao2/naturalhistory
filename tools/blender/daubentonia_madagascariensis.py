"""
Procedural Daubentonia madagascariensis (aye-aye) (eastern Madagascar, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

The aye-aye: ~2.5 kg, dark shaggy fur, huge bat-like ears, a bushy tail longer than its body,
continuously growing rodent-like incisors and a hugely elongated thin middle finger for
tapping wood and hooking grubs out of it.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/daubentonia_madagascariensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DaubentoniaMadagascariensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402
import nh_model as nh  # noqa: E402

GRIZZLE = (0.62, 0.58, 0.52)   # the white-tipped guard hairs
FACE = (0.58, 0.54, 0.47)      # pale grey-buff face and throat
EAR = (0.10, 0.08, 0.08)

REST = "--rest" in sys.argv   # lying-down pose (DaubentoniaMadagascariensisRest.fbx), opt-in: default behaviour unchanged

SPEC = P.make(
    "Strep", "DaubentoniaMadagascariensisRest" if REST else "DaubentoniaMadagascariensis", 0.85,
    rest=REST,
    # rebuilt 2026-12-28 (model-iterate): head-body 36 cm, tail 50 cm (tail 1.35x the body);
    # short deep rodent-like face, large forward orange eyes in a pale face, pink nose, huge
    # black leathery ears, coarse black-brown coat grizzled with white tips, a long shaggy tail
    length=0.4, shoulder=0.4, hip=0.44, width=0.085, depth=0.095,
    fore_r=0.03, hind_r=0.045, shin=0.62, foot_r=0.033, stride=0.05,
    neck_len=0.085, neck_angle=26, neck_r=0.055,
    head_len=0.16, head_w=0.55, head_h=0.5,
    snout=0.36, snout_r=(0.27, 0.17), snout_flat=1.0, snout_tilt=20, jaw=0.85, jaw_r=0.22,
    eye=0.14, eye_pos=(0.22, -0.5, 0.1), eye_fwd=0.75, iris=(0.72, 0.36, 0.07), lid=0.2,
    brow=0.25, orbit_rim=0.18,
    ear=0.95, ear_shape="round", ear_w=0.55, ear_cup=0.45, ear_turn=40, ear_angle=55,
    ear_pos=(0.36, 0.08, 0.3), ear_inner=(0.16, 0.12, 0.12),
    nose_pad=0.7, nostrils=0.2, nostril_style="side",
    tail_len=0.6, tail_r=0.05, tail_bush=0.85, tail_angle=-10, tail_curl=-25,
    coat=(0.20, 0.17, 0.15), back=(0.14, 0.12, 0.11), pale=FACE, pale_amt=0.35,
    face_col=FACE, muzzle_col=(0.62, 0.48, 0.44), nose_col=(0.62, 0.40, 0.40),
    voxel=0.006,
)

_Base = P.q.Painter


class Painter(_Base):
    """Grizzled coat (white guard-hair tips over black-brown, thickest on the back and flanks),
    a pale face and throat; the tail stays dark."""

    def __call__(self, co, n):
        c = _Base.__call__(self, co, n)
        L, s = self.L, self.s
        if (co - L.head_c).length < s.head_len * 0.9:
            ql = L.local(co)
            ex, ey, ez = s.eye_pos
            for sx in (-1, 1):   # dusky ring round each eye, a pale buff spot above it
                d = P.Vector((ql.x - sx * ex, (ql.y - ey) * 0.7, ql.z - ez))
                c = nh.lerp(c, (0.22, 0.19, 0.16), 0.8 * (1 - nh.smoothstep(s.eye * 1.25, s.eye * 1.6, d.length)))
                u = P.Vector((ql.x - sx * ex * 0.9, (ql.y - ey) * 0.7, ql.z - ez - s.eye * 1.9))
                c = nh.lerp(c, (0.85, 0.82, 0.74), 1 - nh.smoothstep(s.eye * 0.5, s.eye * 0.95, u.length))
            return c
        g = 0.5 + 0.5 * P.q.noise.noise(co * 160.0)
        on_body = 1.0 if co.y < L.hp.y + s.depth * 0.8 else 0.25
        c = nh.lerp(c, GRIZZLE, on_body * 0.6 * nh.smoothstep(0.3, 0.7, g) * nh.smoothstep(-0.3, 0.4, n.z))
        return c


P.q.Painter = Painter


def finger(b, L):
    """The long, thin, bony middle finger (and long fingers in general): the hand spread on the
    ground with the skeletal third finger lying a little ahead of the others."""
    s = L.s
    for sign in (-1, 1):
        x = sign * s.width * 0.8
        if s.rest:
            # REST: the forefoot folds forward with the rest of the arm (nh_pal_quad.leg_rest()'s
            # reach) instead of staying tucked under the chest at the standing stride position
            d = s.depth
            top = L.sh + P.Vector((x * 0.75, -d * 0.15, d * 0.1))
            reach = s.length * 0.22
            y0 = top.y - reach - s.foot_r * 1.2
        else:
            y0 = L.sh.y - 0.02 + (s.stride if sign > 0 else -s.stride) - s.foot_r * 1.2
        z0 = s.foot_r * 0.35
        for k, (dx, ln, r) in enumerate(((-0.35, 0.06, 0.006), (0.0, 0.085, 0.0035), (0.35, 0.065, 0.006))):
            a = (x + dx * s.foot_r * 1.6, y0, z0)
            m = (x + dx * s.foot_r * 2.4, y0 - ln * 0.6, z0 + 0.004)
            e = (x + dx * s.foot_r * 2.8, y0 - ln, 0.004)
            b.add(nh.tube([a, m, e], [r * 1.3, r, r * 0.8], sides=6), s.coat)


if __name__ == "__main__":
    P.run(SPEC, extra=finger)
