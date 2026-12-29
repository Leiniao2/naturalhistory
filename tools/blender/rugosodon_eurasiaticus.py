"""
Procedural Rugosodon eurasiaticus (Middle-Late Jurassic multituberculate, Liaoning, China) for map colonies.

A rat-sized early mammal about 17 cm long including the tail, from the multituberculates, the
"rodents of the Mesozoic": a short, blunt snout with chisel-like front incisors and
many-cusped grinding cheek teeth for an omnivorous diet, small round ears, whiskers, very
flexible ankles that could swivel for climbing and digging, and a long tail. Painted
grey-brown fur with a pale belly (colour unknown). Built with nh_car_tetrapod. Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/rugosodon_eurasiaticus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Rugosodon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_jurassic_small as sm  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Vector  # noqa: E402


class Spine(tp.Spine):
    """Egg-shaped, rounded trunk: fullest just ahead of the hips, narrowing to the shoulders and
    the tail root, with an arched back (no parallel-sided tube, no flat top)."""

    def rx(self, s):
        p = self.sp
        if self.s_neck <= s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            bulge = math.sin(math.pi * min(max(u * 0.85 + 0.1, 0.0), 1.0)) ** 0.8
            r = p.trunk_r * (0.62 + 0.38 * bulge)
            if u < 0.15:
                r = p.neck_r + (r - p.neck_r) * (u / 0.15) ** 0.8
            if u > 0.88:
                k = (u - 0.88) / 0.12
                r = r + (p.tail_r * 1.6 - r) * k * k * (3 - 2 * k)
            return r
        return super().rx(s)

    def rz(self, s):
        p = self.sp
        if self.s_neck <= s < self.s_trunk:
            return self.rx(s) * p.trunk_h
        return super().rz(s)


    def __init__(self, sp):
        super().__init__(sp)
        # arched back: the trunk line rises toward the loins (rat-like multituberculate restorations,
        # the curved dorsal vertebrae of the holotype), instead of a straight lizard-like spine
        for i, s in enumerate(self.s):
            if self.s_neck <= s <= self.s_trunk:
                u = (s - self.s_neck) / sp.trunk_len
                self.pts[i].z += ARCH * math.sin(math.pi * min(1.0, u * 1.08)) ** 1.2


ARCH = 0.028

tp.Spine = Spine


def legs(sp, spine):
    """Semi-erect mammal legs (Kielan-Jaworowska & Gambaryan 1994: multituberculates were semi-sprawling,
    elbows and knees only partly out): the elbow points back and out, the knee forward and out, the feet
    sit under the body edge rather than far out to the side as in a lizard. Same tuple layout as
    nh_car_tetrapod.legs."""
    out = []
    for hind in (False, True):
        s = spine.s_neck + sp.trunk_len * (0.12 if not hind else 0.9)
        root = spine.at(s).copy()
        r = spine.rx(s)
        up_len, lo_len = sp.hind if hind else sp.front
        lr = sp.leg_r * (1.15 if hind else 1.0)
        for sx in (-1, 1):
            phase = sx * (1 if hind else -1) * 0.3
            rt = root + Vector((sx * r * 0.62, 0, -spine.rz(s) * 0.3))
            bend = -0.35 if hind else 0.3          # knee forward, elbow back
            kn = rt + Vector((sx * up_len * 0.42, (bend - phase * 0.4) * up_len, -up_len * 0.78))
            ft = Vector((kn.x + sx * lo_len * 0.12, kn.y - (bend * 0.6 + phase * 0.4) * lo_len, lr * 0.5))
            fwd = Vector((sx * (0.3 if hind else 0.2), -1.0, 0)).normalized()
            out.append((rt, kn, ft, fwd, lr, hind))
    return out


tp.legs = legs

SPEC = tp.Spec(
    name="Rugosodon",
    head_len=0.17, head_w=0.072, head_h=0.06, snout=0.4,   # skull ~0.25 of the 17 cm head-body
    neck_len=0.04, neck_r=0.065,
    trunk_len=0.38, trunk_r=0.095, trunk_h=1.02, body_z=0.13,  # belly clear of the ground
    tail_len=0.5, tail_r=0.022, tail_fin=1.0, tail_curve=0.12,
    leg_r=0.022, front=(0.07, 0.085), hind=(0.08, 0.095), foot=0.04, toes=5,
    back=(0.34, 0.31, 0.27), flank=(0.48, 0.44, 0.38), belly=(0.66, 0.61, 0.54),
    pattern="none", head_col=(0.36, 0.32, 0.28), iris=(0.04, 0.03, 0.03), eye_r=0.013, eye_at=0.5, eye_up=0.5,
    teeth=0, voxel=0.006, max_tris=6000,
    extra=[sm.incisors(0.014, 0.0035, color=(0.92, 0.85, 0.70))],   # ears, eyes, nose, whiskers: FACE
)

# Face (2026-12 face rework, nh_face_post), model units after the build (snout tip y -0.506).
# Multituberculate restorations are rat-like (the brown rat is the closest look-alike): a short
# blunt muzzle with a small pinkish nose pad and side nostrils, a cleft upper lip over the
# gnawing incisors, full whisker pads with long whiskers, dark eyes set in the side under a soft
# brow, and small rounded cupped ears.
FACE = dict(
    drop=[((0.049, -0.422, 0.136), 0.022)],
    eye=dict(at=(0.05, -0.42, 0.14), out=(1, -0.25, 0.4), r=0.011, sink=0.45, lid=0.18, brow=0.3, bulge=0.2,
             iris=(0.04, 0.03, 0.03), skin=(0.36, 0.32, 0.28)),
    sculpt=[((0.0, -0.5, 0.122), (0.015, 0.012, 0.012), 0.003),
            ((0.03, -0.48, 0.112), (0.018, 0.025, 0.018), 0.004, (1, 0, 0))],   # whisker pads
    nostrils=dict(at=(0.006, -0.506, 0.124), out=(0.6, -1, 0.2), r=0.0032, depth=0.8),
    lip=dict(path=[(-0.507, 0.108), (-0.49, 0.104), (-0.46, 0.096), (-0.43, 0.09)], width=0.0025, depth=0.002,
             x_min=0.003, col=(0.20, 0.15, 0.13)),
    paint=[((0.0, -0.503, 0.122), (0.016, 0.01, 0.012), (0.45, 0.33, 0.32)),
           ((0.0, -0.47, 0.095), (0.04, 0.04, 0.012), (0.80, 0.76, 0.68), 0.8)],
    whiskers=[dict(at=(0.028, -0.48, 0.115), n=5, length=0.07, r=0.0008, col=(0.12, 0.10, 0.08), fan=0.8, droop=0.12)],
    ears=[dict(base=(0.05, -0.355, 0.16), up=(0.5, 0.4, 1), open=(1, -0.5, 0.1), length=0.04, width=0.02,
               cup=0.55, shape="round", coat=(0.40, 0.34, 0.30), inner=(0.75, 0.55, 0.50))],
)


def _shift_face(face, dy, dz):
    """The FACE coordinates above were measured on the earlier build (trunk 0.42, spine height 0.108);
    move every point by the head's shift so the face stays on the head."""
    def mv(p):
        return (p[0], p[1] + dy, p[2] + dz)
    face["drop"] = [(mv(c), r) for c, r in face["drop"]]
    face["eye"]["at"] = mv(face["eye"]["at"])
    face["sculpt"] = [(mv(e[0]),) + tuple(e[1:]) for e in face["sculpt"]]
    face["nostrils"]["at"] = mv(face["nostrils"]["at"])
    face["lip"]["path"] = [(y + dy, z + dz) for y, z in face["lip"]["path"]]
    face["paint"] = [(mv(e[0]),) + tuple(e[1:]) for e in face["paint"]]
    for w in face["whiskers"]:
        w["at"] = mv(w["at"])
    for e in face["ears"]:
        e["base"] = mv(e["base"])


# head shift from the old layout: spine y = s - 0.45 * total length, z = body_z
_shift_face(FACE, 0.45 * ((0.42 + 0.5) - (SPEC.trunk_len + SPEC.tail_len)), SPEC.body_z - 0.108)
fp.hook(FACE)

if __name__ == "__main__":
    tp.run(SPEC)
