"""
Procedural Protungulatum donnae (Montana, earliest Paleocene, ~66 Ma) for map colonies.

One of the earliest undoubted placental mammals, found within a few hundred thousand years of
the asteroid impact: a generalised, rat-sized animal (25-30 cm) with low-crowned, blunt-cusped
teeth for insects, fruit and seeds, long thought to be near the ancestry of the hoofed
mammals. Known almost only from teeth and jaws; drawn after the modern Wikipedia restoration
as a small, stocky, arch-backed "condylarth": a deep body on moderately long legs with small
clawed feet, a long, tapering pointed snout, small round ears and a thick, tapering tail about as
long as the body, curving up at the tip. Coat: grey-brown with darker legs and a paler face and
throat (unknown).

Built on the lofted early-ungulate body of phenacodus_primaevus.py (nh_loft_ungulate: lofted
trunk, neck, head and legs, set eyes, cupped ears, nostrils, lip line), with its own pointed
head, round ears, clawed paws instead of hooves, and tail. Replaces the old nh_pal_quad version
(a low rat-like body and a very long thin tail).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/protungulatum_donnae.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/Protungulatum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402
from mathutils import Vector  # noqa: E402
from phenacodus_primaevus import Phenacodus  # noqa: E402

CLAW = (0.12, 0.10, 0.09)


class Protungulatum(Phenacodus):
    name = "Protungulatum"
    coat, dark, pale = (0.42, 0.37, 0.30), (0.24, 0.21, 0.17), (0.70, 0.65, 0.55)
    mane_col, legs_col, muzzle_col = (0.36, 0.31, 0.25), (0.26, 0.23, 0.19), (0.30, 0.25, 0.21)
    ear_tip_col = (0.26, 0.22, 0.18)
    countershade, grain = 0.6, 0.12
    leg_dark_z = (0.26, 0.14)
    dorsal_stripe = 0.2
    muzzle_t = (0.88, 0.99)
    # a longer, tapering, pointed snout (insectivore-like dentition in a long jaw)
    poll, pitch, head_len = (0, -0.55, 0.52), 24.0, 0.22
    head_keys = [
        (0.00, (0.000, 0.190, 0.130, 0.140, 0.35, 0.3, 2.0, 2.0)),
        (0.12, (-0.020, 0.230, 0.150, 0.180, 0.2, 0.2, 2.2, 2.6)),
        (0.30, (-0.040, 0.225, 0.145, 0.230, 0.05, 0.1, 2.3, 3.0)),
        (0.45, (-0.045, 0.180, 0.125, 0.190, 0.0, 0.2, 2.3, 3.0)),
        (0.62, (-0.050, 0.135, 0.105, 0.135, 0.1, 0.25, 2.2, 2.5)),
        (0.80, (-0.055, 0.100, 0.085, 0.095, 0.2, 0.25, 2.2, 2.3)),
        (0.93, (-0.060, 0.072, 0.065, 0.070, 0.2, 0.2, 2.2, 2.2)),
        (1.00, (-0.062, 0.050, 0.045, 0.050, 0.2, 0.2, 2.0, 2.0)),
    ]
    eye = (0.34, 0.05, 0.0095, 0.25, 0.08)
    cheek = (0.30, 0.12, -0.12, (0.04, 0.13, 0.11))
    mouth = (0.55, 1.0, -0.075)
    lips = None
    alar = (0.95, 0.04, 0.0, (0.025, 0.03, 0.028))
    nostril_r = 0.025
    nostril_at = (0.99, 0.0, (0.8, 0.2))
    # small, round ears
    ears = dict(t=0.06, s=0.13, u=0.10, length=0.14, width=0.14, depth=0.07, tip=0.0,
                up=(0.45, 0.2, 1.0), fwd=(0.4, -1, 0.1))
    hoof = (0.0, 0.0, 0.0)
    # a stockier, more strongly arched trunk than Phenacodus (restoration: the back highest at
    # mid-body, a deep, wide barrel)
    trunk_keys = [(y, (zc, w * 1.15, top + 0.04 * max(0.0, 1 - abs(y - 0.02) / 0.34), bot + 0.012, pi, bp, n))
                  for y, (zc, w, top, bot, pi, bp, n) in Phenacodus.trunk_keys]
    # a thick, tapering tail about as long as the body, carried low: it sags in a relaxed arc toward
    # the ground, the tip trailing just clear of it and swung a little to one side
    tail_pts = [(0, 0.27, 0.465), (0.015, 0.44, 0.41), (0.04, 0.59, 0.32), (0.075, 0.70, 0.215), (0.11, 0.80, 0.14),
                (0.155, 0.95, 0.115)]
    tail_rad = [0.062, 0.050, 0.038, 0.029, 0.020, 0.008]
    # shorter legs than Phenacodus: a low, stocky body (belly ~0.35 of the height)
    lower = (0.11, 0.32)

    def extra_soft(self, b):
        """Small paws in place of the hooves."""
        for kind, side, pts, rad in self.legs():
            f = Vector(pts[-1])
            b.add(nh.ellipsoid((f.x, f.y - 0.012, 0.013), (0.026, 0.040, 0.014)), self.legs_col)

    def extra_crisp(self, mb, surf):
        """Five short claws on each paw."""
        for kind, side, pts, rad in self.legs():
            f = Vector(pts[-1])
            for k in (-2, -1, 0, 1, 2):
                a = Vector((f.x + k * 0.011, f.y - 0.044 + abs(k) * 0.005, 0.009))
                d = Vector((k * 0.15, -1, -0.45)).normalized()
                mb.add(nh.tube([tuple(a), tuple(a + d * 0.018)], [0.0045, 0.0005], sides=6), CLAW)

    def pattern(self, p, n, c):
        # paler cheeks and throat (restoration)
        H = self.head()
        t, s_, u = self.head_coords(p)
        if -0.1 < t < 1.05 and u < -0.02:
            c = nh.lerp(c, self.pale, 0.55 * nh.smoothstep(-0.02, -0.12, u))
        return c


def build():
    return Protungulatum().build()


if __name__ == "__main__":
    Protungulatum().run()
