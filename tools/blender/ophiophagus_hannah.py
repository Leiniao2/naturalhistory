"""
Procedural king cobra (Ophiophagus hannah, Pleistocene to today; forests of
India and Southeast Asia) for map colonies.

The longest venomous snake, commonly 3-4 m and up to 5.8 m: a slender, smooth
elapid (body 8-14 cm across, about 1/40 of its length; tail about 1/5) that eats
mainly other snakes. When threatened it spreads a long, narrow hood (about twice the
head's width, with nearly parallel sides) and rears a third of its body. Adults are
olive to dark brown with narrow pale cross-bands that form forward-pointing chevrons,
faint on the forebody and bolder and darker toward the tail; the throat and hood
underside are cream-yellow with a dark bar at the back of the hood; a small, rounded
head barely wider than the neck, with large shields and golden eyes.
Shown with the hood spread (the game bends the body into the slither wave; at rest it
coils and rears its front third straight up out of the coil, species.json mapRear).
Built with nh_pal_snake.py, repainted and shaped here. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ophiophagus_hannah.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OphiophagusHannah.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_snake as sn  # noqa: E402
from mathutils import noise  # noqa: E402

BASE = (0.27, 0.25, 0.14)         # olive-brown forebody
DARK = (0.10, 0.09, 0.065)        # blackish-brown hind body and tail
BAND = (0.74, 0.66, 0.40)         # pale yellowish chevron bands
THROAT = (0.82, 0.72, 0.44)       # cream-yellow throat and hood underside
BELLY = (0.62, 0.56, 0.36)
HEAD = (0.30, 0.27, 0.15)
BAR = (0.08, 0.07, 0.05)          # dark bar behind the hood underside

SPEC = sn.Spec(
    name="OphiophagusHannah",
    length=2.4, girth=0.030, head_len=0.080, head_w=0.040, neck=0.80, tail=0.20,
    base=BASE, saddle=BASE, belly=BELLY, saddles=1, saddle_w=0.0, side_spots=0.0,
    head_col=None, voxel=0.0100, max_tris=12000,
)

HOOD_LEN = 0.34                   # hood length behind the head (about 4 head lengths)
N_BANDS = 38                      # cross-bands from neck to tail tip
SKIP = (sn.EYE, sn.PUPIL, sn.TONGUE)


def paint(co, n, ymin, ymax, h0, h1):
    L = ymax - ymin
    t = (co.y - ymin) / L                       # 0 snout .. 1 tail tip
    if co.y < h0:                               # head: olive above, pale lips and chin
        c = nh.lerp(HEAD, THROAT, nh.smoothstep(-0.05, -0.5, n.z))
        return nh.lerp(c, (0.18, 0.16, 0.09), 0.3 * nh.smoothstep(0.3, 0.7, noise.noise(co * 90)))
    c = nh.lerp(BASE, DARK, nh.smoothstep(0.35, 0.85, t))
    # chevrons: the band sits further back on the flanks than on the spine (points forward)
    lat = 1.0 - max(-1.0, min(1.0, n.z))
    u = (co.y - h0 - 0.012 * lat * 3.0) / ((ymax - h0) / N_BANDS)
    ph = (u + 0.06 * noise.noise(co * 8)) % 1.0
    band = nh.smoothstep(0.0, 0.05, ph) * (1.0 - nh.smoothstep(0.17, 0.23, ph))
    strength = 0.25 + 0.75 * nh.smoothstep(0.15, 0.55, t)   # faint on the forebody
    c = nh.lerp(c, nh.lerp(BAND, (0.62, 0.55, 0.32), nh.smoothstep(0.5, 1.0, t)), band * strength)
    # underside: cream throat under the hood, yellowish belly darkening toward the tail
    under = nh.smoothstep(-0.15, -0.55, n.z)
    hv = (co.y - h0) / (h1 - h0)
    bel = nh.lerp(THROAT, BELLY, nh.smoothstep(0.6, 1.4, hv))
    bel = nh.lerp(bel, (0.28, 0.26, 0.20), nh.smoothstep(0.4, 0.9, t))
    c = nh.lerp(c, bel, under)
    bar = nh.smoothstep(0.72, 0.78, hv) * (1.0 - nh.smoothstep(0.92, 0.98, hv))
    c = nh.lerp(c, BAR, 0.85 * bar * nh.smoothstep(-0.0, -0.4, n.z))
    return nh.lerp(c, (c[0] * 0.8, c[1] * 0.8, c[2] * 0.8), 0.4 * nh.smoothstep(0.35, 0.7, noise.noise(co * 60)))


def build():
    obj = sn.build(SPEC)
    me = obj.data
    vs = me.vertices
    ymin = min(v.co.y for v in vs)
    ymax = max(v.co.y for v in vs)
    h0 = ymin + SPEC.head_len * 1.2              # back of the head
    h1 = h0 + HOOD_LEN                           # end of the hood
    col = me.color_attributes["Col"]
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = vs[me.loops[li].vertex_index]
            c = tuple(col.data[li].color_srgb[:3])
            if any(sum(abs(c[i] - k[i]) for i in range(3)) < 0.03 for k in SKIP):
                continue
            c = paint(v.co, v.normal, ymin, ymax, h0, h1)
            col.data[li].color_srgb = (c[0], c[1], c[2], 1.0)
    # sink the eyes into the head (the builder's eye balls stand proud like beads)
    eye_v = set()
    for poly in me.polygons:
        for li in poly.loop_indices:
            c = tuple(col.data[li].color_srgb[:3])
            if any(sum(abs(c[i] - k[i]) for i in range(3)) < 0.03 for k in (sn.EYE, sn.PUPIL)):
                eye_v.add(me.loops[li].vertex_index)
    for i in eye_v:
        v = vs[i]
        v.co.x -= math.copysign(SPEC.head_w * 0.17, v.co.x)
    # long, narrow hood: widens quickly behind the head, near-parallel sides, tapers back
    zc = SPEC.girth * 0.88
    for v in vs:
        if h0 - 0.01 < v.co.y < h1:
            t = (v.co.y - h0) / (h1 - h0)
            k = nh.smoothstep(0.0, 0.22, t) * (1.0 - nh.smoothstep(0.6, 1.0, t))
            v.co.x *= 1.0 + 2.1 * k
            v.co.z = zc + (v.co.z - zc) * (1.0 - 0.40 * k)
    # taper the tail tip to a point (the voxel remesh leaves a blunt stub)
    for v in vs:
        t = nh.smoothstep(ymax - 0.10, ymax, v.co.y)
        if t > 0.0:
            zt = SPEC.girth * 0.2
            f = 1.0 - 0.8 * t
            v.co.x *= f
            v.co.z = zt + (v.co.z - zt) * f
    me.update()
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=(0.30, 0.38, 0.24), views=((35, 30), (-90, 8), (0, 75)))
