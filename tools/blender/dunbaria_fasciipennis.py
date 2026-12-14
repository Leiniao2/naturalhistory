"""
Procedural Dunbaria fasciipennis (Early Permian palaeodictyopteran, ~2 cm) for map colonies
(Swarm style).

A small, beaked palaeodictyopteran from Elmo, Kansas, famous for its boldly banded wings:
four rounded wings held straight out (they could not be folded back), dark brown and
crossed by pale bands of spots, with a dense, irregular vein net, tiny prothoracic winglets, a slender body with a
piercing-sucking beak for drinking plant sap and two short cerci.
Proportions from Carpenter's measurements (forewing ~17 x 5.5 mm, hind wing ~17.5 x 7 mm;
wingspan ~3.7 cm) and the Commons reconstruction: narrow-based wings broadest in the outer
half with rounded tips, a slender body about as long as a forewing, long annulated cerci.
Wing pattern after the reconstruction: dark membrane crossed by pale bands broken into
spots. Built from nh_car_palaeodicty pieces with a local build() and wing outline (the
builder is unchanged). Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/dunbaria_fasciipennis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dunbaria.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_car_palaeodicty as pd  # noqa: E402
import nh_model as nh  # noqa: E402

# scale: 1 unit = 18.5 mm (forewing tip to the midline; forewing 16.3-18.1 x 5.2-5.8 mm,
# hind wing 17-17.9 x 6.6-7.6 mm: Carpenter, Psyche 78)
SPEC = pd.Spec(
    name="Dunbaria",
    span=1.0, chord=0.31, hind_chord=0.40, body_len=1.0, body_r=0.05, winglet=0.09, cerci=0.75,
    body=(0.16, 0.10, 0.06), body_mark=(0.42, 0.30, 0.16),
    wing=(0.20, 0.13, 0.08), wing_root=(0.16, 0.10, 0.06), mark=(0.90, 0.85, 0.72),
    pattern="spots", bands=(0.17, 0.40, 0.62, 0.84), vein=(0.10, 0.07, 0.04),
    clear=False, solid_marks=True, grid=(24, 7), max_cross=90, seed=3,
    venation=dict(preset="net", n_long=7, forks=0.8, cross=0.045, open_cells=2.6, depth=1),
)


def wing_grid(root, span, chord, sweep_deg, colour, nu=16, nv=6, th=0.006, lead_curve=0.12, clear=False,
              venation=None, seed=1, vein_col=None, vein_w=None, opaque=None, max_cross=None, lobe=False):
    """Wing (or lobe) along +X: narrow base, broadest in the outer half, a rounded tip."""
    sw = math.tan(math.radians(sweep_deg))
    u0 = 0.40 if lobe else 0.70

    def base(u):
        if lobe:
            return chord
        return chord * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.15 + u * 0.95)))

    def pos(u, v):
        if u <= u0:
            xu, e = u, 1.0
        else:
            a = (u - u0) / (1 - u0) * math.pi / 2
            xu, e = u0 + (1 - u0) * math.sin(a), max(0.04, math.cos(a))
        c0 = base(min(xu, u0 + 0.06))
        lead = root[1] + sw * span * xu - lead_curve * chord * xu * xu + c0 * (1 - e) * 0.45
        return Vector((root[0] + span * xu, lead + c0 * e * v, root[2] + 0.02 * span * xu * xu))

    fk = pd.fk
    bm = fk.membrane(pos, nu, nv, colour, th, clear=clear, opaque=opaque)
    if venation is not None:
        vc = vein_col or fk._vein_default(colour)
        bm = fk.add_veins(bm, pos, venation, seed, vc, vein_w or 0.0024 * span, th, max_cross=max_cross,
                          pale=None if clear else fk._darkish(vc))
    return bm


def build(sp):
    mb = nh.MeshBuilder()
    L = sp.body_len
    R = sp.body_r
    y_head = -L * 0.42
    body = nh.MeshBuilder()
    # small head, prominent eyes, downturned sucking beak
    body.add(nh.ellipsoid((0, y_head, 0.0), (R * 0.95, R * 0.8, R * 0.8), 2), sp.body)
    body.add(nh.tube([(0, y_head - R * 0.6, -R * 0.2), (0, y_head - R * 1.2, -R * 1.0),
                      (0, y_head - R * 1.0, -R * 2.2)], [R * 0.28, R * 0.2, R * 0.08], sides=6), sp.body)
    # thorax: prothorax a little narrower, metathorax broadest
    yp = y_head + L * 0.07
    body.add(nh.ellipsoid((0, yp, 0.0), (R * 0.9, L * 0.04, R * 0.75), 2), sp.body)
    for yy, w in ((y_head + L * 0.15, 1.05), (y_head + L * 0.26, 1.15)):
        body.add(nh.uv_ellipsoid((0, yy, 0.02 * R), (R * w, L * 0.065, R * 0.9), 14, 10), sp.body)
    # slender abdomen of 10 segments, banded, tapering a little
    n = 10
    y0, y1 = y_head + L * 0.34, y_head + L * 0.97
    seg = (y1 - y0) / (n - 1)
    for i in range(n):
        t = i / (n - 1)
        w = R * (0.9 - 0.35 * t ** 1.5)
        body.add(nh.ellipsoid((0, y0 + t * (y1 - y0), 0.0), (w, seg * 0.85, w * 0.85), 2),
                 sp.body_mark if i % 2 else sp.body)
    mb.add(body.fuse(voxel=R * 0.17, smooth=3, max_tris=3600))
    for sx in (-1, 1):
        mb.add(nh.ellipsoid((sx * R * 0.8, y_head - R * 0.15, R * 0.3), (R * 0.38,) * 3, 2), sp.eye)
        mb.add(nh.tube([(sx * R * 0.35, y_head - R * 0.6, R * 0.4), (sx * R * 1.3, y_head - R * 2.6, R * 1.0),
                        (sx * R * 2.0, y_head - R * 4.2, R * 1.1)], [R * 0.09, R * 0.06, R * 0.035], sides=4), sp.body)
        # long, robust, annulated cerci
        y_end = y1 + seg * 0.4
        pts = [(sx * R * 0.12, y_end, 0), (sx * sp.cerci * 0.05, y_end + sp.cerci * 0.5, 0.01),
               (sx * sp.cerci * 0.1, y_end + sp.cerci, 0.02)]
        mb.add(nh.tube(pts, [R * 0.16, R * 0.11, R * 0.05], sides=5),
               lambda co, n, y_end=y_end: sp.body_mark if ((co.y - y_end) / 0.04) % 1.0 < 0.3 else sp.body)
        for k in range(3):
            y = y_head + L * (0.08 + 0.09 * k)
            mb.add(nh.tube([(sx * R * 0.7, y, -R * 0.5), (sx * R * 2.0, y + 0.02 * (k - 1), -R * 0.9),
                            (sx * R * 2.6, y + 0.05 * k, -R * 1.6)], [R * 0.16, R * 0.12, R * 0.06], sides=5), sp.body)
    wc = pd.wing_colour(sp)
    x0 = R * 0.95
    kw = dict(clear=sp.clear, venation=sp.venation, vein_col=sp.vein, vein_w=sp.vein_w * sp.span,
              max_cross=sp.max_cross)
    for sx in (-1, 1):
        for k, (root_y, chord, sweep, span) in enumerate(((y_head + L * 0.13, sp.chord, -3, sp.span),
                                                          (y_head + L * 0.27, sp.hind_chord, 6, sp.span * 0.97))):
            w = wing_grid((x0, root_y, R * 0.35), span - x0, chord, sweep, wc, th=sp.span * 0.004,
                          nu=sp.grid[0], nv=sp.grid[1], seed=sp.seed + k + 2 * (sx > 0), **kw)
            mb.add(pd.mirror(w) if sx < 0 else w, smooth=False)
        # small, cordate, hairy prothoracic winglets
        wl = wing_grid((R * 0.7, yp - sp.winglet * 0.4, R * 0.3), sp.winglet, sp.winglet * 0.7, 14,
                       lambda u, v: nh.lerp(sp.body, sp.body_mark, 0.4 * u), nu=6, nv=3, th=sp.span * 0.005,
                       lead_curve=0.0, clear=False, seed=sp.seed + 7, lobe=True)
        mb.add(pd.mirror(wl) if sx < 0 else wl, smooth=False)
    obj = mb.to_object(sp.name, roughness=0.5)
    vs = obj.data.vertices
    mn = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    mx = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (mn + mx) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(lambda: build(SPEC), SPEC.name, background=(0.20, 0.28, 0.18), views=((35, 30), (0, 80), (-90, 8)))
