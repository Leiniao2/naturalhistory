"""
Fish builder for the "reef" teleost set (humphead parrotfish, puffer, moray, stonefish): the
table-driven body of nh_vg_fish.py (same spec keys; length 1 along Y, snout at y = -0.5, facing
-Y, pivot at the body centre), plus:

  lumps:    [(centre, radii, color_or_fn), ...] ellipsoids fused into the body as one seamless
            surface (a parrotfish's hump, a stonefish's warts, a puffer's inflated belly)
  voxel:    remesh size for that fusion (default 0.008), smooth: smoothing passes (default 4)
  repaint:  True = colour the fused surface with the spec's body colour (paint) again rather
            than copying the colours of the parts (crisp markings across the joins)
  bend:     fn(co) -> co, applied to the whole model at the end (a moray's S-curve)

Doesn't change nh_vg_fish; builds on its fin, eye and outline helpers.
"""

import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_fish as fish  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_vg_fish as vg  # noqa: E402


def body_color(spec, c):
    col = spec["col"]
    back, belly = col["back"], col["belly"]
    paint = spec.get("paint")

    def color(co):
        y, z = co.y, co.z
        s = y + 0.5
        zt, zb = c.top(y), c.bot(y)
        mid = (zt + zb) * 0.5
        t = (z - mid) / max(1e-4, (zt - zb) * 0.5)
        t = max(-1.0, min(1.0, t))
        k = nh.smoothstep(spec.get("grad0", -0.2), spec.get("grad1", 0.6), t)
        base = nh.lerp(belly, back, k)
        if paint:
            return paint(s, t, base, co)
        return base
    return color


def build(spec, objname):
    c = vg.Ctx(spec)
    col = spec["col"]
    color = body_color(spec, c)
    y0 = -0.5 + spec.get("snout_s", 0.0)
    y1 = spec["tail_s"] - 0.5

    mb = nh.MeshBuilder()
    fish.body(mb, c.top, c.bot, c.width, y0, y1, color, stations=spec.get("stations", 48), ring=spec.get("ring", 24),
              ex=c.ex, close_end=False)
    lumps = spec.get("lumps")
    if lumps:
        for centre, radii, lc in lumps:
            mb.add(nh.ellipsoid(centre, radii, subdivisions=3), lc)
        fused = mb.fuse(voxel=spec.get("voxel", 0.008), smooth=spec.get("smooth", 4), max_tris=spec.get("max_tris"))
        mb = nh.MeshBuilder()
        if spec.get("repaint"):
            mb.add(fused, lambda co, n: color(co))
        else:
            mb.add(fused)
    for d in spec.get("dorsals", []):
        vg.median_fin(mb, c, d["a"], d["b"], 1, d["h"], d.get("color", (col["fin"], col["fin"])), d.get("peak", 0.4),
                      d.get("sweep", 0.5), d.get("prof", "tri"), th=d.get("th", 0.010))
    for d in spec.get("anals", []):
        vg.median_fin(mb, c, d["a"], d["b"], -1, d["h"], d.get("color", (col["fin"], col["fin"])), d.get("peak", 0.4),
                      d.get("sweep", 0.5), d.get("prof", "tri"), th=d.get("th", 0.010))
    if spec.get("caudal"):
        vg.caudal(mb, c, spec)
    vg.paired(mb, c, spec, "pect")
    vg.paired(mb, c, spec, "pelv")
    if "eye" in spec:
        e = spec["eye"]
        ey = e[0] - 0.5
        fish.eyes(mb, ey, e[1], c.sx(ey, e[1]) * (e[3] if len(e) > 3 else 1.0), e[2],
                  col.get("iris", (0.70, 0.55, 0.20)))
    if spec.get("mouth"):
        pts = [(s - 0.5, z) for s, z in spec["mouth"]]
        fish.stripe(mb, c.top, c.bot, c.width, pts, spec.get("mouth_w", 0.003), lambda a, b: (0.06, 0.04, 0.04),
                    offset=0.002, ex=c.ex, inset=0.995)
    if spec.get("extras"):
        spec["extras"](mb, c)
    bend = spec.get("bend")
    if bend:
        for v in mb.bm.verts:
            v.co = Vector(bend(v.co))
    return mb.to_object(objname, roughness=spec.get("roughness", 0.6))


def run(spec, name, **preview):
    nh.run(lambda: build(spec, name), name, **{**fish.PREVIEW, **preview})
