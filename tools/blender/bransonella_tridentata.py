"""
Procedural Bransonella tridentata (Carboniferous bransonelliform shark) for the map (Swim style).

Bransonella is known only from small teeth (no more than about 2 mm): three cusps (hence
"tridentata") with an inverted-V ornament on their outer face. The type species was described
in 1933 from the Lower Pennsylvanian (Bashkirian) Johns Valley Shale of the Ouachita
Mountains, Oklahoma - at first mistaken for a conodont - and the genus ranges from the middle
Mississippian to the middle Permian, mostly in marine rocks. It gives its name to the
Bransonelliformes, the primitive sister group of the xenacanth sharks. The tiny teeth suggest
a small animal, probably well under a metre long.

With no body fossils, the body is a conservative reconstruction after xenacanths (Orthacanthus,
Xenacanthus, Triodus): an elongate shark with an oval (egg-section) trunk ~0.13 of the length
deep, a broad, flattish head (~0.18 L) with a near-terminal mouth and small eyes; a long, low
ribbon dorsal fin from mid-back running into the upper lobe of a two-lobed (diphycercal) tail
with a deeper lower lobe; two small anal fins; rounded, swept-back paddle pectoral and pelvic
fins (aerofoil sections); and a short slender spine behind the head (borrowed from xenacanths,
not known for Bransonella itself). Muted brown-grey above with faint darker mottling, paler
underneath.

Built with nh_car_fish (egg-section trunk via nh_foil.egg_body, aerofoil paired fins via
nh_foil.foil), reusing the ribbon-fin helper of orthacanthus_compressus.py (imported only;
the Orthacanthus model is unchanged). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/bransonella_tridentata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Bransonella.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
import orthacanthus_compressus as oc  # noqa: E402  (ribbon fin helper; sets cf.body = egg body)
from mathutils import Vector, noise  # noqa: E402

cf.body = nf.egg_body(egg=-0.05)

SPINE = (0.76, 0.70, 0.56)
FIN = (0.27, 0.25, 0.21)
FIN_EDGE = (0.56, 0.52, 0.44)
top, bot, ribbon, key = oc.top, oc.bot, oc.ribbon, oc.key


def fin_paint(co, n):
    k = 0.88 + 0.24 * (0.5 + 0.5 * noise.noise(co * 55.0))
    y = max(min(co.y, 0.6), -0.6)
    if abs(co.x) < 0.03:
        out = max(co.z - top(SPEC, y), bot(SPEC, y) - co.z, 0.0)
        t = nh.smoothstep(0.012, 0.05, out)
    else:
        t = 0.55 * nh.smoothstep(0.08, 0.16, abs(co.x))
    c = nh.lerp(FIN, FIN_EDGE, t)
    return tuple(min(1.0, v * k) for v in c)


def fins(sp, tree):
    out = []
    # long low ribbon dorsal from mid-back into the upper tail lobe
    out.append(ribbon(sp, -0.06, 0.60, key([(-0.06, 0.0), (0.0, 0.026), (0.12, 0.040), (0.30, 0.058),
                                           (0.44, 0.066), (0.54, 0.048), (0.60, 0.0)]), 1, th=0.012))
    # deeper lower tail lobe
    out.append(ribbon(sp, 0.37, 0.60, key([(0.37, 0.0), (0.42, 0.040), (0.49, 0.058), (0.56, 0.036),
                                          (0.60, 0.0)]), -1, th=0.011))
    # two small anal fins, rounded leaves
    for y0, y1, hh in ((0.19, 0.26, 0.030), (0.28, 0.34, 0.026)):
        out.append(ribbon(sp, y0, y1, key([(y0, 0.0), (y0 + 0.02, hh * 0.9), ((y0 + y1) / 2 + 0.01, hh),
                                           (y1, 0.0)]), -1, th=0.009, n=16))
    for sx in (-1, 1):
        # pectoral: rounded paddle low behind the gills, swept back, out and down
        root = Vector((sx * 0.055, -0.36, -0.045))
        out.append(nf.foil(root, (0, 1, 0.15), (sx * 0.60, 0.45, -0.62),
                           [(0.0, -0.02, 0.055), (0.035, -0.026, 0.066), (0.08, -0.018, 0.064),
                            (0.12, -0.002, 0.048), (0.145, 0.012, 0.030), (0.155, 0.022, 0.026)],
                           0.018, rows=14, th_min=0.005))
        # pelvic paddle at ~0.55 L
        proot = Vector((sx * 0.036, 0.05, -0.048))
        out.append(nf.foil(proot, (0, 1, 0.1), (sx * 0.55, 0.35, -0.75),
                           [(0.0, -0.016, 0.042), (0.025, -0.018, 0.050), (0.06, -0.008, 0.042),
                            (0.085, 0.010, 0.026), (0.093, 0.018, 0.022)],
                           0.014, rows=12, th_min=0.004))
    return [(bm, fin_paint) for bm in out]


def head_spine(sp, tree):
    """A short, slender occipital spine sloping back over the shoulders (xenacanth-like, inferred)."""
    a = Vector((0, -0.40, top(sp, -0.40) - 0.01))
    b = Vector((0, -0.35, a.z + 0.026))
    c = Vector((0, -0.29, a.z + 0.042))
    return [(nh.tube([a, b, c], [0.0075, 0.005, 0.0], sides=8), SPINE)]


def mouth(sp, tree):
    """Dark lip groove along the near-terminal gape and seven fine gill slits."""
    out = []
    for sx in (-1, 1):
        pts = []
        for k in range(10):
            y = -0.596 + k * 0.0075
            z = cf.zmid(sp, y) + sp.mouth_z + 0.004 + 0.005 * (k / 9) ** 1.5
            loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, y, z)), Vector((-sx, 0, 0)))
            if loc is not None:
                pts.append(loc + nrm * 0.0005)
        if len(pts) > 2:
            out.append((nh.tube(pts, [0.0024] * (len(pts) - 1) + [0.001], sides=5), (0.12, 0.09, 0.07)))
        for g in range(7):
            y0 = -0.48 + g * 0.015
            pts = []
            for k in range(6):
                t = k / 5
                y = y0 + 0.007 * math.sin(t * math.pi)
                z = cf.zmid(sp, y) + cf.interp(sp.height, y) * (0.35 - 0.75 * t)
                loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, y, z)), Vector((-sx, 0, 0)))
                if loc is not None:
                    pts.append(loc + nrm * 0.0004)
            if len(pts) > 2:
                out.append((nh.tube(pts, [0.0007] + [0.0014] * (len(pts) - 2) + [0.0007], sides=4),
                            (0.16, 0.13, 0.11)))
    return out


SPEC = cf.Spec(
    name="Bransonella",
    mid=[(-0.6, -0.010), (-0.45, 0.0), (0.3, 0.0), (0.6, 0.006)],
    height=[(-0.6, 0.0), (-0.595, 0.020), (-0.57, 0.034), (-0.50, 0.048), (-0.40, 0.064), (-0.25, 0.078),
            (-0.08, 0.080), (0.10, 0.068), (0.28, 0.048), (0.42, 0.028), (0.53, 0.013), (0.6, 0.0)],
    width=[(-0.6, 0.0), (-0.595, 0.030), (-0.57, 0.054), (-0.50, 0.074), (-0.40, 0.080), (-0.25, 0.074),
           (-0.08, 0.064), (0.10, 0.050), (0.28, 0.032), (0.42, 0.019), (0.53, 0.009), (0.6, 0.0)],
    fins=[],
    back=(0.30, 0.27, 0.23), flank=(0.46, 0.42, 0.36), belly=(0.82, 0.78, 0.69),
    fin_col=(0.27, 0.25, 0.21), pattern="mottle", pattern_col=(0.20, 0.18, 0.15), pattern_scale=0.5,
    eye=(-0.53, 0.024, 0.0115), iris=(0.62, 0.56, 0.36), gills=0,
    teeth=9, tooth_len=0.007, mouth_y=(-0.596, -0.535), mouth_z=-0.020,
    voxel=0.005, max_tris=5000,
    extra=[fins, head_spine, mouth],
)

if __name__ == "__main__":
    cf.run(SPEC)
