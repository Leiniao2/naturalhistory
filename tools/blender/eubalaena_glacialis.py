"""
Procedural North Atlantic right whale (Eubalaena glacialis, living, western North Atlantic) for
map colonies. A 13-16 m, very rotund, black baleen whale with no dorsal fin. The head is about a
quarter of the body: a narrow, strongly arched rostrum, and huge lower lips whose upper edge sweeps
up the side of the head in a high arc (they hide baleen up to ~2.7 m long), the small eye sitting
low and far back just above the mouth corner. Rough pale callosities (keratinised skin covered by
whale lice) on the rostrum tip ("bonnet"), along the top of the rostrum, above the eyes, on the
lower-lip margins and the chin. Broad, blunt, near-square paddle flippers; very wide flukes
(~0.4 of the body) with pointed tips, a smooth concave trailing edge and a deep notch; a V-shaped
pair of blowholes. Often an irregular white belly patch.

Built with the mysticete loft in aetiocetus_weltoni.py (MystiSpec / build), with right-whale
callosities sculpted and painted here. Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/eubalaena_glacialis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EubalaenaGlacialis.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import aetiocetus_weltoni as aw  # noqa: E402

CALLUS = (0.84, 0.80, 0.70)
LICE = (0.80, 0.64, 0.46)
BLACK = (0.065, 0.07, 0.08)


def _patches(s, B, p):
    """0..1 how much point p lies in a callosity patch (rostrum bonnet and top row, eyebrows, lip margins, chin)."""
    y, r = p.y, B.rel_z(p)
    ax = abs(p.x)
    w = max(B.w(max(min(y, s.y_ped), -1.0)), 1e-3)
    k = 0.0
    if y < -0.60:
        # bonnet on the rostrum tip and a broken row along the top of the rostrum to the blowholes
        g = B.gape(min(y, s.corner_y))
        top = nh.smoothstep(g + 0.30, g + 0.45, r) * (1.0 - nh.smoothstep(0.10, 0.28, ax / w))
        bonnet = math.exp(-((y + 0.93) / 0.045) ** 2)
        row = 0.75 * nh.smoothstep(0.1, 0.4, math.sin((y + 0.93) * 70.0)) * nh.smoothstep(-0.62, -0.70, y)
        k = max(k, top * max(bonnet, row))
        # lower-lip margin row just under the gape, front part of the lips
        lipm = math.exp(-((r - (g - 0.12)) / 0.07) ** 2) * nh.smoothstep(-0.70, -0.80, y) * nh.smoothstep(-0.99, -0.95, y)
        k = max(k, lipm * 0.9 * nh.smoothstep(0.0, 0.5, math.sin((y + 0.95) * 55.0)))
        # chin
        chin = math.exp(-((y + 0.95) / 0.03) ** 2) * nh.smoothstep(-0.45, -0.75, r)
        k = max(k, chin * 0.6)
    ey, erz, er = s.eye
    # eyebrow callosity above the eye
    ez = B.zc(ey) + erz * B.hb(ey)
    de = math.hypot((y - ey) / 0.035, (p.z - (ez + 0.035)) / 0.018)
    k = max(k, (1.0 - nh.smoothstep(0.6, 1.0, de)) * nh.smoothstep(0.05, 0.1, ax))
    # roughness: broken into knobbly clusters
    n = noise.noise(p * 32.0)
    return k * nh.smoothstep(-0.45, 0.05, n)


def callus_sculpt(s, B, v, p, n, r):
    return 0.006 * _patches(s, B, p) * (0.6 + 0.4 * noise.noise(p * 140.0))


def callus_paint(s, B, p, n, c, r):
    k = _patches(s, B, p)
    if k > 0:
        cc = nh.lerp(CALLUS, LICE, 0.5 * nh.smoothstep(0.0, 0.5, noise.noise(p * 90.0 + Vector((1, 2, 3)))))
        c = nh.lerp(c, cc, nh.smoothstep(0.15, 0.5, k))
    # irregular white belly patch (common in E. glacialis)
    if -0.25 < p.y < 0.15 and r < -0.7:
        m = noise.noise(Vector((p.x * 6.0, p.y * 5.0, 0.3))) + 0.6 * (r + 0.85)
        c = nh.lerp(c, (0.86, 0.86, 0.84), nh.smoothstep(0.05, 0.2, m) * nh.smoothstep(-0.7, -0.85, r))
    return c


SPEC = aw.MystiSpec(
    name="EubalaenaGlacialis",
    # side photos/museum model and aerial photos (dossier): depth ~0.24 TL, width ~0.25 TL, head ~0.26 TL;
    # narrow arched rostrum over huge lower lips; tail stock narrow
    half_w=[(-1.0, 0.030), (-0.97, 0.070), (-0.92, 0.110), (-0.84, 0.150), (-0.74, 0.180), (-0.62, 0.200),
            (-0.50, 0.215), (-0.40, 0.232), (-0.20, 0.250), (0.0, 0.246), (0.20, 0.212), (0.35, 0.158),
            (0.50, 0.098), (0.62, 0.058), (0.72, 0.036), (0.80, 0.028)],
    half_ht=[(-1.0, 0.026), (-0.97, 0.048), (-0.92, 0.072), (-0.84, 0.102), (-0.74, 0.134), (-0.62, 0.160),
             (-0.50, 0.176), (-0.40, 0.200), (-0.20, 0.232), (0.0, 0.232), (0.20, 0.204), (0.35, 0.156),
             (0.50, 0.104), (0.62, 0.072), (0.72, 0.050), (0.80, 0.034)],
    half_hb=[(-1.0, 0.028), (-0.97, 0.084), (-0.92, 0.140), (-0.84, 0.182), (-0.74, 0.210), (-0.62, 0.226),
             (-0.50, 0.230), (-0.40, 0.236), (-0.20, 0.246), (0.0, 0.236), (0.20, 0.190), (0.35, 0.134),
             (0.50, 0.082), (0.62, 0.052), (0.72, 0.036), (0.80, 0.026)],
    center_z=[(-1.0, 0.040), (-0.84, 0.028), (-0.62, 0.010), (-0.4, 0.0), (0.8, 0.0)],
    head_y=-0.44, flat_top=0.0, flat_bot=0.3,
    # the lower lips' upper edge arches high up the side of the head, then drops to the corner under the eye
    gape=[(-1.0, -0.05), (-0.96, 0.18), (-0.88, 0.36), (-0.78, 0.42), (-0.66, 0.36), (-0.56, 0.12), (-0.505, -0.18)],
    corner_y=-0.505, groove=0.16, lip_flare=0.02, rostrum_narrow=0.48, gape_soft=0.08,
    eye=(-0.475, -0.30, 0.012),
    brow=0.006,
    blow=(-0.62, 0.022, 0.030),
    neck_dip=0.010,
    teeth=[],
    # broad, blunt, near-square paddle flippers ~0.11 TL
    flipper=dict(y0=-0.41, y1=-0.27, tip=(-0.30, 0.33), droop=30, sweep=0.45, lead=0.16, trail=0.18, thick=0.05, root=0.66),
    # flukes ~0.4 TL span, pointed tips, smooth concave trailing edge, deep notch
    fluke=dict(span=0.46, y0=0.70, tip_y=1.06, back_y=0.92, sweep=-0.03, trail=-0.22, thick=0.05),
    dorsal=None,
    back=BLACK, flank=(0.08, 0.085, 0.095), belly=(0.11, 0.115, 0.125), fin_top=BLACK, lip=(0.03, 0.03, 0.035),
    mottle=0.15, cape=0.2, belly_line=-0.5,
    voxel=0.0095, max_tris=19000, protect_head=0.2,
    extra_sculpt=callus_sculpt, extra_paint=callus_paint,
)

if __name__ == "__main__":
    aw.main(SPEC)
