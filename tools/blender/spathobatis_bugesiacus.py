"""
Procedural Spathobatis bugesiacus (Late Jurassic guitarfish, France and Germany) for map colonies.

One of the earliest rays, about 1-1.5 m long, built like a living guitarfish: a flattened,
spade-shaped front made of the pointed snout and broad pectoral fins fused to the head,
eyes and spiracles on top, mouth and gill slits underneath, then a thick, shark-like rear
body with two dorsal fins and a small tail fin. It lay half-buried on sandy lagoon floors
and crushed shellfish and crustaceans. Painted sandy grey-brown with fine pale speckles
above and a white belly. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/spathobatis_bugesiacus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Spathobatis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

TOP = (0.50, 0.42, 0.32)
DARK = (0.34, 0.28, 0.20)
BELLY = (0.94, 0.92, 0.88)
SPECK = (0.80, 0.74, 0.60)


def skin(co, n):
    c = nh.lerp(BELLY, TOP, nh.smoothstep(-0.35, 0.1, n.z))
    if n.z > 0:
        c = nh.lerp(c, DARK, 0.4 * nh.smoothstep(0.1, 0.5, noise.noise(co * 6)))
        c = nh.lerp(c, SPECK, 0.8 * nh.smoothstep(0.45, 0.6, noise.noise(co * 60)))
    return c


DISC_Y0, DISC_Y1, DISC_W = -1.0, -0.15, 0.31


def disc_halfwidth(t):
    """Plan view of the snout + pectoral disc, t 0 (snout tip) .. 1 (rear of the pectorals):
    a rounded spade like a living guitarfish (Rhinobatos): a pointed but round-tipped wedge
    snout, widest ~65 % back, the rear margin a rounded curve (no corners)."""
    if t < 0.65:
        w = DISC_W * math.sin(math.pi * 0.5 * t / 0.65) ** 1.1
        # round the very tip of the snout
        return max(w, DISC_W * 0.13 * math.sqrt(min(1.0, t / 0.05))) if t > 0 else 0.0
    return DISC_W * math.sqrt(max(0.0, 1.0 - ((t - 0.65) / 0.35) ** 2))


def bez(p0, c, p1, n=14):
    p0, c, p1 = Vector(p0), Vector(c), Vector(p1)
    return [p0 * (1 - t) ** 2 + c * (2 * t * (1 - t)) + p1 * t * t for t in [k / (n - 1) for k in range(n)]]


def foil(mb, lead, trail, col, th, hint):
    """Swept aerofoil fin (thick rounded leading edge, thin trailing edge) as in hybodus_hauffianus."""
    mb.add(cc.membrane(lead, trail, nv=7, thickness=th, normal_hint=Vector(hint)), col)


def build():
    fused = []
    # disc: elliptic-lens cross-sections (thickest along the midline, thinning to a fine margin),
    # so it reads rounded from the front and above instead of a slab
    secs = []
    n = 36
    for i in range(n + 1):
        t = i / n
        y = DISC_Y0 + (DISC_Y1 - DISC_Y0) * t
        w = disc_halfwidth(t)
        h = 0.006 + 0.034 * nh.smoothstep(0.0, 0.45, t)
        secs.append(((0.0, y, 0.0), max(0.002, w), h))
    secs[0] = ((0.0, DISC_Y0, 0.0), 0.0, 0.0)
    secs[-1] = ((0.0, DISC_Y1, 0.0), 0.0, 0.0)
    fused.append(kit.loft(secs, sides=28, power=1.8))
    # domed head/trunk along the midline, then the thick, shark-like tail
    rows = [(0, -0.82, 0.005, 0.03, 0.02), (0, -0.62, 0.012, 0.07, 0.045), (0, -0.4, 0.018, 0.1, 0.058), (0, -0.15, 0.02, 0.1, 0.06),
            (0, 0.15, 0.02, 0.075, 0.052), (0, 0.45, 0.022, 0.045, 0.038), (0, 0.7, 0.025, 0.025, 0.024), (0, 0.88, 0.03, 0.0, 0.0)]
    sp = kit.Spine(rows)
    fused.append(sp.mesh(sides=20))
    body = kit.fuse_parts(fused, 0.008, 10000)
    mb = nh.MeshBuilder()
    mb.add(body, skin)
    # two dorsal fins far back on the tail and a small caudal fin without a lower lobe
    foil(mb, bez((0, 0.27, 0.055), (0, 0.31, 0.12), (0, 0.37, 0.16)),
         bez((0, 0.42, 0.05), (0, 0.40, 0.09), (0, 0.386, 0.152)), TOP, 0.016, (1, 0, 0))
    foil(mb, bez((0, 0.52, 0.045), (0, 0.55, 0.10), (0, 0.595, 0.13)),
         bez((0, 0.64, 0.04), (0, 0.62, 0.08), (0, 0.607, 0.124)), TOP, 0.014, (1, 0, 0))
    foil(mb, bez((0, 0.68, 0.042), (0, 0.80, 0.075), (0, 0.94, 0.062)),
         bez((0, 0.72, 0.008), (0, 0.84, -0.035), (0, 0.945, 0.052)), TOP, 0.012, (1, 0, 0))
    for sx in (1, -1):
        # pelvic fins: flat rounded lobes behind the disc
        foil(mb, bez((sx * 0.06, -0.05, -0.008), (sx * 0.15, -0.02, -0.012), (sx * 0.165, 0.1, -0.014)),
             bez((sx * 0.05, 0.19, -0.004), (sx * 0.12, 0.18, -0.012), (sx * 0.16, 0.115, -0.014)), TOP, 0.012, (0, 0, 1))
        e = Vector((sx * 0.05, -0.55, 0.058))
        mb.add(nh.ellipsoid(e, (0.014, 0.018, 0.012), subdivisions=2), (0.80, 0.70, 0.40))
        mb.add(nh.ellipsoid(e + Vector((sx * 0.003, -0.003, 0.009)), (0.007, 0.008, 0.005), subdivisions=1), (0.02, 0.02, 0.02))
        mb.add(nh.ellipsoid((sx * 0.055, -0.5, 0.058), (0.01, 0.008, 0.004), subdivisions=1), DARK)
        # gill slits underneath
        for k in range(5):
            mb.add(nh.ellipsoid((sx * (0.07 + k * 0.006), -0.42 + k * 0.03, -0.034), (0.016, 0.003, 0.002), subdivisions=1), (0.6, 0.55, 0.5))
    return kit.finish(mb, "Spathobatis", pivot="center", roughness=0.55)


if __name__ == "__main__":
    nh.run(build, "Spathobatis", background=(0.04, 0.10, 0.13), views=((35, 35), (-90, 5), (0, 80)))
