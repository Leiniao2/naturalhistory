"""
Procedural blood fluke (Schistosoma mansoni) for map colonies (Drift style): a mated pair.

Schistosomes are the only flukes with separate sexes. The male, about 1 cm long, is a stout,
whitish worm whose body behind the ventral sucker is rolled lengthwise into a gutter, the
gynecophoral canal, and its back is studded with little tubercles. In the canal it holds, for
life, the longer and much slimmer female, dark grey-black from the digested blood in her gut, her
two ends sticking out of the gutter. Oral and ventral suckers close together at the male's narrow
front. Built with nh_b3_flatworms_flat.py; the female is a tube laid in the canal.

Usage:
  blender --background --python tools/blender/schistosoma_mansoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BloodFluke.fbx
Pivot at the body centre, faces -Y.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b3_flatworms_flat as fw  # noqa: E402

MALE = (0.86, 0.82, 0.74)
TUBERCLE = (0.97, 0.95, 0.90)
INSIDE = (0.70, 0.62, 0.55)
FEMALE = (0.16, 0.14, 0.14)
FEMALE_HEAD = (0.55, 0.45, 0.40)
CURL_FROM = 0.20
CURL = 2.5        # radians each side of the midline at full curl
HW = 0.16

PROFILE = [(0.0, 0.22), (0.05, 0.40), (0.12, 0.55), (0.18, 0.70), (0.25, 1.0), (0.85, 1.0), (1.0, 0.45)]


def bend(t):
    return 0.10 * math.sin(t * math.pi * 1.3 - 0.4)


def paint(t, xr, top):
    # behind the ventral sucker the sheet is rolled up: its upper face lines the canal and
    # the lower face becomes the tuberculate outside
    if top and t > CURL_FROM:
        return INSIDE
    c = MALE
    if t > 0.22:
        tub = noise.noise(Vector((t * 70, xr * 14, 2.0)))
        c = nh.lerp(c, TUBERCLE, nh.smoothstep(0.25, 0.45, tub))
    return c


def deform(t, xr, top, p):
    k = nh.smoothstep(CURL_FROM - 0.06, CURL_FROM + 0.06, t) * (1 - 0.25 * nh.smoothstep(0.9, 1.0, t))
    if k <= 0:
        return p
    w = fw.interp(PROFILE, t) * HW
    cx = bend(t)
    s = p.x - cx                      # arc length from the midline
    ang = CURL * k
    R = w / ang
    phi = s / R
    dz = p.z                          # thickness offset, along the local normal (-down)
    x = cx + (R - dz) * math.sin(phi)
    z = R - (R - dz) * math.cos(phi)
    return Vector((x, p.y, z))


SPEC = fw.Spec(
    half_width=HW,
    profile=PROFILE,
    top=0.20, belly=0.12, dome=2.0, rings=110,
    thick_profile=[(0.0, 2.0), (0.17, 2.0), (0.24, 1.0)], sides_top=32, sides_belly=10, mottle=0.05,
    bend=bend, paint=paint, deform=deform,
)


def build():
    s = SPEC
    f = fw.Flat(s)
    mb = nh.MeshBuilder()
    mb.add(f.body(), None)
    # suckers on the flat front part (underside)
    fw.add_all(mb, f.sucker(0.02, 0.028, top=False, col=MALE))
    fw.add_all(mb, f.sucker(0.15, 0.045, top=False, col=MALE))
    # the female lying in the canal, both ends sticking out
    pts, rad = [], []
    n = 40
    for i in range(n + 1):
        u = i / n
        t = 0.06 + u * 1.07          # from inside the canal at the front out past the tail
        tt = min(max(t, 0.0), 1.0)
        y = f.y0 + t * s.length
        z = 0.02 + 0.06 * max(0.0, t - 1.0) * 6
        x = bend(tt) + (0.05 * math.sin((t - 1.0) * 8) if t > 1.0 else 0.0)
        if t < CURL_FROM + 0.05:      # her front end loops up out of the front of the canal
            e = (CURL_FROM + 0.05 - t) / (CURL_FROM - 0.01)
            z += e * e * 0.22
            x += e * e * 0.16
        pts.append(Vector((x, y, z)))
        rad.append(0.040 * (0.45 + 0.55 * math.sin(math.pi * min(1.0, u * 1.05)) ** 0.4))
    rad[0] = rad[-1] = 0.0
    mb.add(nh.tube(pts, rad, sides=10), lambda co, n_: FEMALE_HEAD if co.y < f.y0 + 0.30 * s.length else FEMALE)
    return mb.to_object("BloodFluke", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "BloodFluke", background=(0.30, 0.08, 0.08),
           views=((35, 35), (0, 90), (180, 30)))
