"""
Procedural Gigantoproductus giganteus (Early Carboniferous, Visean, of Britain and Europe,
the largest brachiopod that ever lived, up to about 30 cm wide) for the map.

A productid lamp shell in life position (convex valve down): a huge, deep, bowl-like
ventral valve, much wider than long, half-sunk in the lime mud, with a straight hinge drawn
out into wing-like ears, a few stout spines and broad radial ribs crossed by concentric
growth wrinkles; its front 'trail' rises highest, and the flat to slightly concave dorsal
valve lies inside it like a lid, gaping at the front to feed. Three shells of different
sizes, cut flat at the sea-floor level (no mud modelled), cream to buff.
Fixed style: faces -Y, pivot on the sea floor (z = 0).

Usage:
  blender --background --python tools/blender/gigantoproductus_giganteus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Gigantoproductus.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_brachiopod as br  # noqa: E402

NAME = "Gigantoproductus"
MUD = ((0.44, 0.42, 0.36), (0.60, 0.58, 0.50))     # pale lime mud
SHELL = (0.84, 0.70, 0.48)
SHELL_DARK = (0.50, 0.36, 0.22)
GAPE = (0.10, 0.08, 0.06)
LID = (0.74, 0.66, 0.50)


def _outline(t, w, l):
    """Plan outline (x, y) at angle t: rounded front (-Y), straight hinge (+Y) drawn out into
    ears; also returns the ear weight."""
    x, y = w * math.cos(t), l * math.sin(t)
    if y > 0:
        y = l * 0.62 * (1.0 - (1.0 - y / l) ** 2) ** 0.5 if y < l else l * 0.62
        e = nh.smoothstep(0.25, 0.62, y / l)
        x *= 1.0 + 0.42 * e
        y = min(y, l * 0.62)
        return x, y, e
    return x, y, 0.0


def shell(w=0.5, l=0.34, depth=0.40, sink=0.55, n=72):
    """Life position (Angiolini et al.; productids lived convex valve down): the deep, bowl-like
    ventral valve half-sunk in the mud, its front 'trail' rising highest, the flat to slightly
    concave dorsal valve lying inside it as a lid, a dark gape along the front commissure.
    Broad radial ribs run from the umbo at the hinge, crossed by concentric growth wrinkles.
    Returns (bm, paint)."""
    bm = bmesh.new()
    rim0 = depth * (1.0 - sink)          # rim height above the mud at the hinge
    lift = 0.22 * depth                  # trail rises toward the front
    th = 0.035 * w / 0.5                 # shell wall at the commissure
    umbo = Vector((0.0, l * 0.62, 0.0))

    def rimz(y):
        return rim0 + lift * nh.smoothstep(0.3, -1.0, y / l)

    def ribs(x, y):
        a = math.atan2(x, -(y - umbo.y))
        return math.cos(a * 15.0)

    ts = [math.tau * k / n for k in range(n)]
    pts = [_outline(t, w, l) for t in ts]
    rings, kinds = [], []
    # outer ventral valve, bottom (deepest, under the visceral disc toward the hinge) up to the rim
    K = 18
    a0 = -0.62                           # the wall curls in above its widest point (at the mud)
    for k in range(K + 1):
        a = math.pi / 2 + (a0 - math.pi / 2) * k / K   # pi/2 bottom .. a0 lip
        q = max(a / (math.pi / 2), 0.0)
        sc = math.cos(a) ** 0.8
        ring = []
        for (x, y, e) in pts:
            yc = l * 0.22 * q
            sce = sc if a > 0 else 1.0 - (1.0 - sc) * (1.0 - e)   # no in-curl along the straight hinge
            px, py = x * sce, yc + (y - yc) * sce
            if a > 0:
                z = -(depth * sink) * math.sin(a)
            else:
                z = rimz(y) * math.sin(-a) / math.sin(-a0)
            r = 1.0 + 0.04 * ribs(px, py) * (1.0 - q)
            ring.append(Vector((px * r, py + (py - umbo.y) * 0.0, z)))
        rings.append(ring)
        kinds.append("out")
    # lip (thick commissure), then the dorsal-valve lid sloping in and slightly concave
    lsc = math.cos(a0) ** 0.8
    rings.append([Vector((x * (1.0 - (1.04 - lsc * 1.0) * (1.0 - e)) * 0.96, y * (1.0 - (1.04 - lsc) * (1.0 - e)) * 0.96, rimz(y) + th * 0.3)) for (x, y, e) in pts]); kinds.append("lip")
    L = 9
    for k in range(1, L + 1):
        sc = lsc * 0.92 * (1.0 - k / L)
        ring = []
        for (x, y, e) in pts:
            px, py = x * sc, y * sc + l * 0.12 * (1.0 - sc)
            dip = 0.10 * depth * (1.0 - sc * sc)
            z = rimz(py) - th * 0.8 - dip
            z += 0.006 * ribs(px, py) * sc
            ring.append(Vector((px, py, z)))
        rings.append(ring)
        kinds.append("lid")
    vrings = [[bm.verts.new(p) for p in r] for r in rings]
    bot = bm.verts.new((0, l * 0.22, -depth * sink))
    top = bm.verts.new(rings[-1][0].copy())
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new([bot, vrings[0][j], vrings[0][k]])
    for a, b in zip(vrings, vrings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    for k in range(n):
        j = (k + 1) % n
        if vrings[-1][k] is not vrings[-1][j]:
            try:
                bm.faces.new([vrings[-1][k], vrings[-1][j], top])
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def paint(co, nrm):
        rib = 0.5 + 0.5 * ribs(co.x, co.y)
        rr = math.hypot(co.x, co.y - umbo.y)
        growth = 0.5 + 0.5 * math.cos(rr / l * 38.0)
        c = nh.lerp(SHELL, SHELL_DARK, 0.4 * rib + 0.35 * nh.smoothstep(0.75, 1.0, growth))
        if nrm.z > 0.75 and co.z < rimz(co.y) - 0.3 * th:
            c = nh.lerp(c, LID, 0.6)
        return c
    # dark gape along the front commissure, between the trail lip and the lid
    gp = [Vector((x * lsc * 0.92, y * lsc * 0.92, rimz(y) - th * 0.15)) for (t, (x, y, e)) in zip(ts, pts)
          if math.sin(t) < -0.35]
    gape = nh.tube(gp, [th * 0.45] * len(gp), sides=6) if len(gp) > 2 else None
    return bm, paint, gape


# (x, y, yaw deg, scale)
SHELLS = ((0.0, -0.05, 0, 1.0), (-0.62, 0.45, 150, 0.7), (0.62, 0.40, -30, 0.6))


def spines(w, l):
    """A few stout hollow spines on the ears and flanks of the ventral valve (anchoring)."""
    out = []
    for sx in (-1, 1):
        for (fx, fy, dx, dy) in ((1.18, 0.55, 0.35, 0.25), (1.0, 0.25, 0.45, -0.05)):
            p0 = Vector((sx * w * fx * 0.97, l * fy, 0.04 * w))
            p1 = p0 + Vector((sx * w * dx * 0.3, l * dy * 0.3, -0.01))
            out.append(nh.tube([p0, p1], [0.012 * w / 0.5, 0.002], sides=6))
    return out


def build():
    mb = nh.MeshBuilder()
    for x, y, yaw, k in SHELLS:
        w, l = 0.5 * k, 0.34 * k
        m = (Matrix.Translation(Vector((x, y, 0.0)))
             @ Matrix.Rotation(math.radians(yaw), 4, "Z"))
        bm, paint, gape = shell(w, l, 0.40 * k)
        nh.transform(bm, m)
        if gape is not None:
            nh.transform(gape, m)
            mb.add(gape, GAPE)
        mi = m.inverted()
        for part in (bm,):
            mb.add(part, lambda co, n, p=paint, mi=mi: p(mi @ co, (mi.to_3x3() @ n).normalized()))
        for sp in spines(w, l):
            nh.transform(sp, m)
            mb.add(sp, SHELL_DARK)
    return br.finish(mb, NAME, roughness=0.65)


if __name__ == "__main__":
    nh.run(build, NAME, ground=MUD[0], background=(0.05, 0.14, 0.18), views=br.VIEWS)
