"""
Procedural Phenacodus primaevus (a condylarth, North America, late Paleocene to early
Eocene, ~57-50 Ma) for map colonies.

Phenacodus is one of the best-known early hoofed mammals and stands near the ancestry of
the later ungulates: sheep-sized, about 1.5 m long, with a long low body, a long heavy
tail, fairly short legs ending in five toes tipped with small hooves (the middle one the
biggest), a short neck and a smallish head with a short face. Coat: olive brown with a
darker back and a pale belly (the real colour is unknown).
Built on nh_loft_ungulate.py (trunk, neck, head and legs lofted through measured cross-sections,
eyes set in sockets, cupped ears, nostrils, lip line) after the AMNH mount, Cope's skeleton
and the Knight / N. Tamura restorations: an arched back highest over the loins, hips above the
withers, a deep chest, short stout legs with five small-hoofed toes (the middle three bearing),
a short thick neck, a long low head with a blunt muzzle, and a long heavy tail. Replaces the old
nh_pal_quad version (short sausage legs, a sagging body and a wedge tail).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/phenacodus_primaevus.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/PhenacodusPrimaevus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

COAT = (0.44, 0.36, 0.25)


class Phenacodus(lu.Ungulate):
    name = "PhenacodusPrimaevus"
    # olive-brown, darker back, pale belly, faint darker bars on the upper flanks (Knight's and
    # Harder's restorations; colour unknown)
    coat, dark, pale = COAT, (0.25, 0.20, 0.13), (0.74, 0.67, 0.52)
    mane_col, legs_col, muzzle_col = (0.36, 0.29, 0.20), (0.30, 0.24, 0.17), (0.26, 0.21, 0.16)
    hoof_col = (0.16, 0.13, 0.10)
    ear_tip_col = (0.26, 0.20, 0.14)
    countershade, grain = 0.65, 0.12
    leg_dark_z = (0.16, 0.06)
    dorsal_stripe = 0.35
    muzzle_t = (0.82, 0.97)

    # metres: head-body ~1.05 m + tail ~0.55 m (Wikipedia ~1.5 m, 56 kg); withers ~0.51 m, the
    # back rising to the loins (~0.57 m) over hind legs longer than the fore legs; belly ~0.27 m
    # (y, (zc, w, top, bot, pinch, bpinch, n))
    trunk_keys = [
        (-0.40, (0.430, 0.021, 0.020, 0.020, 0.100, 0.100, 2.000)),
        (-0.35, (0.425, 0.080, 0.080, 0.095, 0.100, 0.100, 2.000)),
        (-0.30, (0.420, 0.111, 0.100, 0.128, 0.120, 0.150, 2.000)),
        (-0.20, (0.405, 0.133, 0.112, 0.159, 0.120, 0.120, 2.100)),
        (-0.06, (0.410, 0.140, 0.125, 0.181, 0.100, 0.100, 2.100)),
        (0.08, (0.428, 0.138, 0.135, 0.168, 0.100, 0.080, 2.100)),
        (0.20, (0.445, 0.129, 0.122, 0.134, 0.080, 0.050, 2.100)),
        (0.29, (0.450, 0.108, 0.102, 0.110, 0.120, 0.050, 2.000)),
        (0.35, (0.445, 0.058, 0.058, 0.072, 0.150, 0.100, 2.000)),
    ]
    muscles = [((0.07, -0.245, 0.40), (0.04, 0.075, 0.09)),     # shoulder
               ((0.085, 0.21, 0.42), (0.05, 0.11, 0.12))]     # haunch: the strong hindquarters
    neck_ctrl = [(0, -0.22, 0.40), (0, -0.38, 0.46), (0, -0.49, 0.49), (0, -0.575, 0.49)]   # short thick neck
    neck_keys = [
        (0.0, (0.105, 0.110, 0.135, 0.20, 0.2, 2.0)),
        (0.45, (0.080, 0.085, 0.095, 0.35, 0.35, 2.0)),
        (1.0, (0.045, 0.045, 0.050, 0.4, 0.45, 2.0)),
    ]
    # head ~0.24 m, carried low and forward
    poll, pitch, head_len = (0, -0.55, 0.52), 28.0, 0.195
    head_keys = [
        (0.00, (0.000, 0.190, 0.130, 0.140, 0.35, 0.3, 2.0, 2.0)),
        (0.12, (-0.020, 0.245, 0.153, 0.185, 0.2, 0.2, 2.2, 2.6)),
        (0.30, (-0.040, 0.255, 0.160, 0.320, 0.05, 0.1, 2.3, 3.0)),   # wide cheeks, deep jaw
        (0.45, (-0.040, 0.215, 0.146, 0.300, 0.0, 0.2, 2.3, 3.0)),
        (0.62, (-0.045, 0.184, 0.133, 0.190, 0.1, 0.25, 2.2, 2.5)),
        (0.80, (-0.050, 0.171, 0.146, 0.180, 0.2, 0.25, 2.2, 2.3)),
        (0.93, (-0.055, 0.175, 0.148, 0.198, 0.2, 0.2, 2.3, 2.3)),   # blunt muzzle
        (1.00, (-0.060, 0.155, 0.114, 0.163, 0.2, 0.2, 2.0, 2.0)),
    ]
    eye = (0.37, 0.045, 0.0085, 0.25, 0.05)
    cheek = (0.28, 0.14, -0.17, (0.05, 0.17, 0.15))
    brow = (0.02, 0.13, (0.025, 0.045, 0.015))
    mouth = (0.66, 1.0, -0.10)
    lips = (0.92, -0.11, (0.06, 0.08, 0.045))
    alar = (0.92, 0.075, 0.025, (0.035, 0.05, 0.04))
    nostril_r = 0.035
    nostril_at = (0.95, 0.01, (0.6, 0.3))
    # small, upright, pointed ears
    ears = dict(t=0.05, s=0.13, u=0.11, length=0.24, width=0.16, depth=0.08, tip=0.2,
                up=(0.35, 0.15, 1.0), fwd=(0.35, -1, 0.1))
    front_x, hind_x = 0.078, 0.085
    front_pts = [(0.85, -0.245, 0.46), (1, -0.295, 0.37), (1, -0.255, 0.27), (1, -0.260, 0.14), (1, -0.262, 0.12),
                 (1, -0.267, 0.050), (1, -0.275, 0.030), (1, -0.285, 0.016)]
    front_rad = [(0.047, 0.072), (0.052, 0.066), (0.043, 0.054), (0.029, 0.034), (0.027, 0.032), (0.025, 0.028),
                 (0.027, 0.030), (0.027, 0.029)]
    hind_pts = [(0.85, 0.205, 0.48), (1, 0.145, 0.36), (1, 0.120, 0.28), (1, 0.235, 0.135), (1, 0.240, 0.115),
                (1, 0.230, 0.050), (1, 0.223, 0.030), (1, 0.213, 0.016)]
    hind_rad = [(0.078, 0.108), (0.072, 0.094), (0.058, 0.072), (0.029, 0.038), (0.026, 0.034), (0.025, 0.028),
                (0.027, 0.030), (0.027, 0.029)]
    hock_knob = (0.02, 0.01, (0.014, 0.016, 0.022))
    shoulder_y, hip_y, pivot_z = -0.245, 0.205, (0.45, 0.48)
    swings = (8.0, -6.0, -6.0, 7.0)
    hoof = (0.016, 0.019, 0.022)       # the middle (third) toe's hoof
    # the long heavy tail hangs in a relaxed arc (steeper toward the tip) and swings a little aside
    tail_pts = [(0, 0.27, 0.465), (0.01, 0.43, 0.44), (0.03, 0.56, 0.355), (0.055, 0.645, 0.245), (0.085, 0.70, 0.135),
                (0.125, 0.785, 0.06)]
    tail_rad = [0.065, 0.048, 0.032, 0.022, 0.014, 0.006]
    tail_flat = 0.95
    mane = None
    voxel, smooth, max_tris = 0.006, 8, 10000

    def extra_crisp(self, mb, surf):
        """Digits II and IV: small hooves either side of the middle one (I and V are short and
        set higher, hidden at map size)."""
        for kind, side, pts, rad in self.legs():
            foot = Vector(pts[-1])
            for k in (-1, 1):
                lu.hoof(mb, (foot.x + k * 0.018, foot.y + 0.008, 0.0), (k * 0.35, -1, 0), 0.011, 0.013, 0.016,
                        self.hoof_col)

    def pattern(self, p, n, c):
        # faint darker bars over the back and upper flanks (restorations; inferred)
        if -0.35 < p.y < 0.42 and p.z > 0.40 and n.z > -0.2:
            bar = 0.5 + 0.5 * noise.noise(Vector((p.y * 14.0, 0.3, p.z * 3.0)))
            c = nh.lerp(c, self.dark, 0.22 * nh.smoothstep(0.55, 0.75, bar) * nh.smoothstep(0.40, 0.50, p.z))
        return c


def build():
    return Phenacodus().build()


if __name__ == "__main__":
    Phenacodus().run()
