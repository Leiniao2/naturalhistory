"""
Procedural Saccorhytus coronarius (Cambrian meiobenthic ecdysozoan, ~1 mm).

A tiny, spiny, bag-shaped animal that lived wedged between sand grains: an ellipsoidal
body covered in short conical spines, dominated by one huge mouth opening at the front
fringed by a ring of slightly larger cones. No other true openings (the "pore" rows once
read as gill slits are now thought to be decay cracks, so none are modelled). Pale sandy
grey-tan. Faces -Y, pivot at the body centre (Float).

Output: Assets/Resources/Models/Species/SaccorhytusCoronarius.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BODY = (0.80, 0.72, 0.56)
BODY_DARK = (0.56, 0.48, 0.36)
MOUTH = (0.30, 0.22, 0.16)
SPINE = (0.68, 0.58, 0.44)

RADII = Vector((0.30, 0.42, 0.26))


def build():
    mb = nh.MeshBuilder()

    def deform(n):
        return 1.0 + 0.05 * noise.noise(n * 6.0)

    body = nh.ellipsoid((0, 0, 0), tuple(RADII), subdivisions=3, deform=deform)
    mb.add(body, lambda co, n: nh.lerp(BODY, BODY_DARK, 0.4 * nh.smoothstep(-0.2, 0.6, -n.y)))
    # short conical spines scattered over the body
    rng_pts = []
    for i in range(80):
        a = (i * 2.399963)  # golden-angle scatter
        z = 1.0 - 2.0 * (i + 0.5) / 80
        r = math.sqrt(max(0.0, 1 - z * z))
        d = Vector((r * math.cos(a), r * math.sin(a), z))
        if d.y > -0.55:  # leave the front (mouth) clear
            rng_pts.append(d)
    for d in rng_pts:
        p = Vector((d.x * RADII.x, d.y * RADII.y, d.z * RADII.z))
        tip = p + d * 0.045
        mb.add(nh.tube([p, p.lerp(tip, 0.6), tip], [0.012, 0.007, 0.0], sides=5), SPINE, smooth=False)
    # the single large mouth opening at the front, ringed by cones
    mc = Vector((0, -RADII.y * 0.92, 0))
    mb.add(nh.uv_ellipsoid(tuple(mc), (0.085, 0.03, 0.085), segments=16, rings=6), MOUTH)
    for k in range(10):
        a = k / 10 * math.tau
        rim = mc + Vector((math.cos(a) * 0.09, 0.01, math.sin(a) * 0.09))
        tip = rim + Vector((math.cos(a) * 0.03, -0.03, math.sin(a) * 0.03))
        mb.add(nh.tube([rim, tip], [0.012, 0.0], sides=5), SPINE, smooth=False)
    return ec.centre(mb.to_object("SaccorhytusCoronarius", roughness=0.55))


if __name__ == "__main__":
    ec.export(build, "SaccorhytusCoronarius")
