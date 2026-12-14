"""
Procedural Stenodictya lobata (Late Carboniferous of Commentry, France, a palaeodictyopteran insect) for map colonies (Swarm style).

A beaked insect with four long wings held flat out (forewing 66 x 17.5 mm, the apical third
narrow, tips rounded; Kukalova 1970): a clear, faintly smoky membrane with a dense, irregular
archaic vein net and dark spots (pattern inferred); large, rounded, veined prothoracic lobes
reaching about 2/3 of the forewing width beside the head (the "lobata" of its name); a broad
body (head 7 mm broad, thorax ~15 mm, abdomen 39 mm and slightly broader than the thorax), the
abdominal segments laterally dilated with pointed posterolateral angles (a saw-edged outline
from above); a downturned sucking beak, antennae, short cerci.
Built with nh_car_palaeodicty's wings; the body, winglets and wing outline are local to this
script (pd.build itself is unchanged). Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/stenodictya_lobata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Stenodictya.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_car_palaeodicty as pd  # noqa: E402
import nh_model as nh  # noqa: E402

# scale: 1 unit = 71 mm (forewing tip to the midline)
SPEC = pd.Spec(
    name="Stenodictya",
    span=1.0, chord=0.25, hind_chord=0.27, body_len=0.86, body_r=0.06, winglet=0.17, cerci=0.26,
    body=(0.20, 0.14, 0.09), body_mark=(0.36, 0.26, 0.15),
    wing=(0.74, 0.73, 0.68), wing_root=(0.52, 0.44, 0.32), mark=(0.30, 0.22, 0.15),
    pattern="spots", bands=(0.3, 0.55, 0.8), vein=(0.20, 0.16, 0.11),
    clear=True, solid_marks=True, grid=(22, 6), max_cross=110,
    venation=dict(preset="net", n_long=8, forks=0.8, cross=0.04, open_cells=2.6, depth=1),
)


def wing_grid(root, span, chord, sweep_deg, colour, nu=16, nv=6, th=0.006, lead_curve=0.15, clear=False,
              venation=None, seed=1, vein_col=None, vein_w=None, opaque=None, max_cross=None, lobe=False):
    """Wing (or lobe) along +X with a rounded tip; the apical third narrows (Kukalova 1970)."""
    sw = math.tan(math.radians(sweep_deg))
    u0 = 0.40 if lobe else 0.74

    def base(u):
        if lobe:
            return chord
        return chord * (0.60 + 0.40 * math.sin(math.pi * min(1.0, 0.2 + u * 1.0)))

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
    y_head = -L * 0.5
    body = nh.MeshBuilder()
    # head (broad, 7 mm) with a downturned beak
    body.add(nh.ellipsoid((0, y_head, 0.0), (R * 0.95, R * 0.75, R * 0.7), 2), sp.body)
    body.add(nh.tube([(0, y_head - R * 0.6, -R * 0.2), (0, y_head - R * 1.2, -R * 0.9),
                      (0, y_head - R * 1.0, -R * 1.9)], [R * 0.25, R * 0.2, R * 0.08], sides=6), sp.body)
    # prothorax (narrower), meso- and metathorax (broad, each ~7.5 mm)
    yp = y_head + L * 0.07
    body.add(nh.ellipsoid((0, yp, 0.0), (R * 0.85, L * 0.045, R * 0.65), 2), sp.body)
    for k, yy in enumerate((y_head + L * 0.17, y_head + L * 0.30)):
        body.add(nh.uv_ellipsoid((0, yy, 0.02 * R), (R * 1.15, L * 0.075, R * 0.85), 14, 10), sp.body)
    # abdomen: 10 broad, flattened segments with laterally dilated, back-pointing angles
    n = 10
    y0, y1 = y_head + L * 0.37, y_head + L * 0.97
    seg = (y1 - y0) / (n - 1)
    for i in range(n):
        t = i / (n - 1)
        y = y0 + t * (y1 - y0)
        w = R * (1.38 - 0.75 * t ** 2.2)
        col = sp.body_mark if i % 2 else sp.body
        body.add(nh.ellipsoid((0, y, 0.0), (w * 1.02, seg * 0.62, w * 0.5), 2), col)
        if i < n - 1:
            for sx in (-1, 1):  # pointed posterolateral angle of the tergite
                body.add(nh.ellipsoid((sx * w * 1.02, y + seg * 0.25, 0.0), (w * 0.38, seg * 0.5, w * 0.2), 2), col)
    fused = body.fuse(voxel=R * 0.17, smooth=3, max_tris=3600)
    mb.add(fused)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid((sx * R * 0.78, y_head - R * 0.15, R * 0.25), (R * 0.32,) * 3, 2), sp.eye)
        mb.add(nh.tube([(sx * R * 0.35, y_head - R * 0.6, R * 0.4), (sx * R * 1.3, y_head - R * 2.4, R * 0.9),
                        (sx * R * 1.9, y_head - R * 3.6, R * 1.0)], [R * 0.09, R * 0.06, R * 0.035], sides=4), sp.body)
        y_end = y1 + seg * 0.4
        mb.add(nh.tube([(sx * R * 0.12, y_end, 0), (sx * sp.cerci * 0.15, y_end + sp.cerci * 0.5, 0.01),
                        (sx * sp.cerci * 0.32, y_end + sp.cerci, 0.02)], [R * 0.13, R * 0.08, R * 0.03], sides=5), sp.body)
        for k in range(3):
            y = y_head + L * (0.08 + 0.11 * k)
            mb.add(nh.tube([(sx * R * 0.7, y, -R * 0.5), (sx * R * 2.0, y + 0.02 * (k - 1), -R * 0.9),
                            (sx * R * 2.6, y + 0.05 * k, -R * 1.6)], [R * 0.16, R * 0.12, R * 0.06], sides=5), sp.body)
    wc = pd.wing_colour(sp)
    mark = pd.wing_mark(sp)
    x0 = R * 0.95
    kw = dict(clear=sp.clear, venation=sp.venation, vein_col=sp.vein, vein_w=sp.vein_w * sp.span,
              max_cross=sp.max_cross, opaque=lambda u, v: mark(u, v) - sp.mark_edge)
    for sx in (-1, 1):
        for k, (root_y, chord, sweep, span) in enumerate(((y_head + L * 0.12, sp.chord, -2, sp.span),
                                                          (y_head + L * 0.255, sp.hind_chord, 5, sp.span * 0.93))):
            w = wing_grid((x0, root_y, R * 0.35), span - x0, chord, sweep, wc, th=sp.span * 0.004,
                          nu=sp.grid[0], nv=sp.grid[1], seed=sp.seed + k + 2 * (sx > 0), **kw)
            mb.add(pd.mirror(w) if sx < 0 else w, smooth=False)
        # prothoracic lobe: broad, rounded, with 7 branched veins (Kukalova 1970)
        wl = wing_grid((R * 0.7, yp - sp.winglet * 0.45, R * 0.3), sp.winglet, sp.winglet * 0.62, 12,
                       lambda u, v: nh.lerp(sp.wing_root, sp.wing, 0.2 + 0.3 * u), nu=8, nv=4, th=sp.span * 0.005,
                       lead_curve=0.0, clear=False, venation=dict(preset="net", n_long=5, cross=0.07),
                       vein_col=sp.vein, vein_w=sp.vein_w * sp.span * 0.8, seed=sp.seed + 7, lobe=True)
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
