"""
Procedural Archaeoindris fontoynontii (giant sloth lemur) (central Madagascar, Holocene (subfossil)) for map colonies. Built with nh_primate.py (nh_pal_quad).

The largest known lemur, gorilla-sized at ~160 kg: a massive, long-limbed leaf-eater with a
heavy skull, a short muzzle and no tail, that climbed trees to feed but also came down to
walk on the ground.
Faces -Y, pivot on the ground.

Rebuilt 2026-12-28 (model-iterate): a strepsirrhine (sifaka-type) face instead of the monkey
base: the long, deep indriid muzzle with a bare black rhinarium (skull, Ampasambazimba casts),
forward orbits under a heavy brow, small round ears half in the fur; forelimbs longer than the
hind limbs (intermembral index ~92), so the back slopes down to the rump; heavy hands and feet;
grey-brown coat with a pale chest, throat and forearms and a dark rump and thighs, after the
Wikimedia life restoration and its living relatives (Propithecus, Indri).

Usage:
  blender --background --python tools/blender/archaeoindris_fontoynontii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchaeoindrisFontoynontii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402
import nh_pal_quad as q  # noqa: E402
import nh_model as nh  # noqa: E402

DARK = (0.17, 0.15, 0.14)
WHITE = (0.80, 0.78, 0.74)

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = P.make(
    "Strep", "ArchaeoindrisFontoynontiiRest" if REST else "ArchaeoindrisFontoynontii", 2.2,
    rest=REST,
    length=0.46, shoulder=0.64, hip=0.55, width=0.135, depth=0.17, belly=1.0,
    fore_r=0.05, hind_r=0.058, shin=0.78, foot="hand", foot_r=0.046, toes=5, hock=0.1, stride=0.07,
    neck_len=0.13, neck_angle=12, neck_r=0.08,
    head_len=0.21, head_w=0.44, head_h=0.42, snout=0.66, snout_r=(0.22, 0.11), snout_flat=0.9,
    snout_tilt=16, jaw=0.85, jaw_r=0.22,
    ear=0.13, ear_shape="round", ear_angle=40, ear_cup=0.5, ear_turn=30,
    eye=0.075, eye_pos=(0.19, -0.48, 0.12), eye_fwd=0.75, eye_sink=0.55, lid=0.2,
    iris=(0.55, 0.30, 0.08), orbit_rim=0.25, brow=0.6, brow_bar=True,
    nose_pad=0.85, nostrils=0.22, nostril_style="side",
    tail_len=0.0,
    coat=(0.47, 0.44, 0.40), back=(0.40, 0.37, 0.34), pale=WHITE, pale_amt=0.8,
    face_col=(0.24, 0.22, 0.20), muzzle_col=(0.08, 0.07, 0.07), nose_col=(0.06, 0.05, 0.05),
    voxel=0.0095, max_tris=12000,
)

_Base = q.Painter


class Painter(_Base):
    """Pale chest, throat and forearms; dark rump, thighs and lower hind legs (the restoration's
    sifaka-like saddle)."""

    def __call__(self, co, n):
        c = _Base.__call__(self, co, n)
        L, s = self.L, self.s
        p = co
        if (p - L.head_c).length < s.head_len * 0.8:
            return c
        u = (p.y - L.sh.y) / (L.hp.y - L.sh.y)          # 0 at the shoulder, 1 at the hip
        rear = nh.smoothstep(0.35, 0.8, u)
        c = nh.lerp(c, DARK, 0.85 * rear)
        chest = (1 - nh.smoothstep(0.0, 0.35, u)) * nh.smoothstep(0.2, -0.5, n.z * 0.5 + n.y * -0.8)
        arm = (1 - nh.smoothstep(-0.05, 0.15, u)) * nh.smoothstep(s.shoulder * 0.75, s.shoulder * 0.45, p.z)
        c = nh.lerp(c, WHITE, max(chest, arm) * 0.85)
        return c


q.Painter = Painter


def muzzle(b, L):
    """The indriid muzzle: a tapering tube from the flat face plate to the rhinarium (the primate
    face's short-muzzle ellipsoids leave a waist on a muzzle this long), and a deep lower jaw."""
    s, h, k = L.s, L.h, L.s.head_len
    sr0, sr1 = s.snout_r
    pts = [h(*L.snout_pt(f)) for f in (-0.1, 0.35, 0.75, 1.0)]
    rr = [sr0 * k, (sr0 * 0.6 + sr1 * 0.4) * k, (sr0 * 0.25 + sr1 * 0.75) * k, sr1 * k]
    b.add(q.nh.tube(pts, rr, sides=14, scale_xy=(s.snout_flat, 1.0)), s.coat)
    j0 = q.Vector(L.snout_pt(0.05)) + q.Vector((0, 0.05, -sr0 * 0.7))
    j1 = q.Vector(L.snout_pt(0.85)) + q.Vector((0, 0, -sr1 * 0.7))
    b.add(q.nh.tube([h(*j0), h(*j1)], [s.jaw_r * 0.85 * k, sr1 * 0.7 * k], sides=12), s.coat)


if __name__ == "__main__":
    P.run(SPEC, extra=muzzle)
