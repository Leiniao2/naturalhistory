"""
Procedural Dasypus novemcinctus (nine-banded armadillo; Pleistocene-Recent, the
Americas) for map colonies.

Built in metres to the dossier (tools/dossiers/animals/dasypus_novemcinctus.md):
head-body ~0.45 m, tail ~0.35 m, shell top ~0.24 m. A domed carapace in three
parts - a scapular shield over the shoulders, 8-10 (here 9) overlapping
movable bands round the middle, and a pelvic shield over the hips - built as
a real shell with its lower edge hanging free over the short legs; a mosaic
of small scutes on the shields (dark seams), the bands ridged; a long,
narrow, pointed head with a scaly head shield, small eyes and tall, close-set,
leathery ears; a long tapering tail ringed with scutes; short legs, four
front toes (two long middle claws) and five hind toes. Grey-brown shell with
yellowish scute edges, pinkish-grey skin with sparse hair below.

This file also holds the shared armadillo builder (build_armadillo) used by
tolypeutes_matacus.py. Self-contained geometry (lofted shell, body, head,
tail); eyes from nh_neo_quad.set_eye. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dasypus_novemcinctus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DasypusNovemcinctus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402  (set_eye, Surface only)

CLAW = (0.25, 0.21, 0.17)


def interp(table, y):
    for a, b in zip(table, table[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, len(a)))
    r = table[0] if y < table[0][0] else table[-1]
    return tuple(r[1:])


def shell_mesh(P):
    """The carapace as a thick arched sheet: SHELL rows (y, z top, z edge, half width at the edge,
    flare), arcs from one lower edge over the top to the other; bands add a stepped overlap."""
    rows = P["shell"]
    y0, y1 = rows[0][0], rows[-1][0]
    ny, na = P.get("shell_ny", 52), P.get("shell_na", 30)
    b0, b1, nb = P["bands"]
    th = P["shell_th"]
    bm = bmesh.new()
    outer, inner = [], []
    for i in range(ny + 1):
        y = y0 + (y1 - y0) * i / ny
        zt, ze, hw, flare = interp(rows, y)
        step = 0.0
        if b0 <= y <= b1:
            f = (y - b0) / (b1 - b0) * nb
            step = (f - math.floor(f)) * P["band_step"]   # each band's rear edge stands proud of the next
        ro, ri = [], []
        for k in range(na + 1):
            a = math.pi * k / na                       # 0 = right edge, pi/2 = top, pi = left edge
            ca, sa = math.cos(a), math.sin(a)
            x = ca * hw * (1.0 + flare * (1 - sa))     # skirt flaring out near the edge
            z = ze + (zt - ze) * sa ** P.get("dome", 0.8)
            n = Vector((ca * (zt - ze), 0, sa * hw)).normalized()
            p = Vector((x, y, z)) + n * step
            ro.append(bm.verts.new(p))
            ri.append(bm.verts.new(p - n * th))
        outer.append(ro)
        inner.append(ri)
    for i in range(ny):
        for k in range(na):
            bm.faces.new([outer[i][k], outer[i][k + 1], outer[i + 1][k + 1], outer[i + 1][k]])
            bm.faces.new([inner[i][k], inner[i + 1][k], inner[i + 1][k + 1], inner[i][k + 1]])
        for k in (0, na):   # lower edges
            bm.faces.new([outer[i][k], outer[i + 1][k], inner[i + 1][k], inner[i][k]] if k == 0 else
                         [outer[i][k], inner[i][k], inner[i + 1][k], outer[i + 1][k]])
    for i in (0, ny):       # front and rear rims
        for k in range(na):
            f = [outer[i][k], inner[i][k], inner[i][k + 1], outer[i][k + 1]]
            bm.faces.new(f if i == 0 else list(reversed(f)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def loft(rows, sides, ring_fn):
    bm = bmesh.new()
    rings = [[bm.verts.new(ring_fn(r, k / sides * math.tau)) for k in range(sides)] for r in rows]
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def head_frame(P):
    p = math.radians(P["head_pitch"])
    return Vector(P["head0"]), Vector((0, -math.cos(p), -math.sin(p))), Vector((0, -math.sin(p), math.cos(p)))


def hp(P, t, w=0.0, u=0.0):
    o, F, U = head_frame(P)
    return o + F * t + Vector((w, 0, 0)) + U * u


def head_mesh(P, rows, lift=0.0, top_only=False):
    o, F, U = head_frame(P)

    def ring(row, a):
        t, ut, ub, hw = row
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        sa, ca = math.sin(a), math.cos(a)
        if top_only:
            sa = abs(sa) * 0.9 + 0.1
        return o + F * t + Vector((ca * hw * (1 + lift), 0, 0)) + U * (uc + sa * hh + lift * hh)
    return loft(rows, 20, ring)


def scutes(co, scale):
    """Scute mosaic: distance to the nearest cell border (small = seam)."""
    d, _p = noise.voronoi(Vector(co) * scale, distance_metric='DISTANCE')
    return d[1] - d[0]


def build_armadillo(name, P):
    skin, hair = P["skin"], P["hair"]
    b = nh.MeshBuilder()
    # soft body under the shell
    b.add(loft(P["body"], 22, lambda r, a: Vector((math.cos(a) * r[3], r[0],
                                                    (r[1] + r[2]) / 2 + math.sin(a) * (r[1] - r[2]) / 2))), skin)
    b.add(head_mesh(P, P["head"]), skin)
    claws = []
    for (y, x, z_top, r, front) in P["legs"]:
        for sx in (-1, 1):
            top = Vector((sx * x * 0.8, y, z_top))
            foot = Vector((sx * x, y - 0.01, 0.012))
            b.add(nh.tube([tuple(top), tuple(top.lerp(foot, 0.5) + Vector((sx * r * 0.3, 0, 0))), tuple(foot)],
                          [r * 1.3, r, r * 0.8], sides=10), skin)
            b.add(nh.ellipsoid(tuple(foot + Vector((0, -r * 0.6, -r * 0.1))), (r * 1.0, r * 1.4, r * 0.55)), skin)
            toes = P["front_toes"] if front else P["hind_toes"]
            for i, ln in enumerate(toes):
                f = (i / (len(toes) - 1) - 0.5) if len(toes) > 1 else 0.0
                base = foot + Vector((f * r * 1.6, -r * 1.5, -r * 0.1))
                d = Vector((f * 0.4, -1, -0.35 if not P.get("tiptoe") or not front else -1.2)).normalized()
                claws.append((base, d, ln, r * 0.32))
    # tail: tapering, ringed
    tp = [Vector(p) for p in P["tail"]]
    tr = P["tail_r"]
    b.add(nh.tube([tuple(p) for p in tp], [tr * (1 - 0.85 * i / (len(tp) - 1)) for i in range(len(tp))], sides=12),
          P["shell_col"])
    fused = b.fuse(voxel=P["voxel"], smooth=8, smooth_factor=0.5, max_tris=P["body_tris"])
    fused.normal_update()
    surf_body = q.Surface(fused)
    shell_col, pale, seam = P["shell_col"], P["shell_pale"], P["seam"]
    b0, b1, nb = P["bands"]
    sc = P["scute_scale"]

    o, F, U = head_frame(P)

    def body_colour(co, n):
        c = nh.lerp(skin, hair, 0.4 * max(0.0, noise.noise(co * 120.0)))
        # head shield: the top of the head plated like the shell, flush with the skin
        t = (Vector(co) - o).dot(F)
        if -0.03 < t < P["head"][-1][0] and co.y < P["shell"][0][0] + 0.01:
            k = nh.smoothstep(P.get("plate_lo", 0.1), P.get("plate_hi", 0.5), n.dot(U)) * nh.smoothstep(-0.03, 0.0, t)
            c = nh.lerp(c, nh.lerp(shell_col, seam, 0.5 * (1.0 - nh.smoothstep(0.04, 0.12, scutes(co, sc * 1.6)))), k)
        if co.y > P["tail"][0][1] - 0.01:          # tail rings
            ring = 0.5 + 0.5 * math.sin(co.y * P["tail_rings"])
            c = nh.lerp(shell_col, seam, 0.6 * nh.smoothstep(0.75, 0.95, ring))
        return c

    def shell_colour(co, n):
        c = nh.lerp(shell_col, pale, nh.smoothstep(0.6, -0.2, n.z) * 0.7)
        if b0 <= co.y <= b1:
            f = (co.y - b0) / (b1 - b0) * nb
            fr = f - math.floor(f)
            c = nh.lerp(c, pale, 0.45 * nh.smoothstep(0.55, 0.95, fr))        # pale rear edge of each band
            c = nh.lerp(c, seam, nh.smoothstep(0.9, 0.99, fr) * 0.8)           # the overlap line
            # elongated scutes along each band
            if 0.5 + 0.5 * math.sin(math.atan2(co.z - P["shell"][0][2], co.x) * P["band_scutes"]) > 0.9:
                c = nh.lerp(c, seam, 0.5)
        else:
            e = scutes(co, sc)
            c = nh.lerp(c, pale, 0.1 * nh.smoothstep(0.25, 0.6, e))
            c = nh.lerp(c, seam, P.get("scute_contrast", 0.18) * (1.0 - nh.smoothstep(0.03, 0.10, e)))
        return c

    mb = nh.MeshBuilder()
    mb.add(fused, body_colour)
    mb.add(shell_mesh(P), shell_colour, alpha=nh.HORN_ALPHA)
    o, F, U = head_frame(P)
    et, eu, er = P["eye"]
    for sx in (-1, 1):
        p, n = surf_body.hit(hp(P, et, 0, eu), (sx, 0, 0.2))
        q.set_eye(mb, p, n, er, skin, F, iris=(0.05, 0.04, 0.03))
        # ears: leathery ovals, upright, close together behind the head shield
        el, ew, et2, ex, tilt = P["ear"]
        base = hp(P, et2, sx * ex, P["head"][1][1] * 0.6)
        d = Vector((sx * tilt, 0.25, 1.0)).normalized()
        pts = [base + d * (el * k / 4) for k in range(5)]
        mb.add(nh.tube([tuple(p) for p in pts], [ew * 0.55, ew * 0.9, ew, ew * 0.8, ew * 0.25], sides=12,
                       scale_xy=(0.35, 1.0)), nh.lerp(skin, hair, 0.5))
    # nostrils at the snout tip
    tip, _ = surf_body.hit(hp(P, P["head"][-2][0], 0, 0), tuple(F))
    mb.add(nh.ellipsoid(tuple(tip), (P["head"][-2][3] * 0.6, 0.002, P["head"][-2][3] * 0.4)), (0.15, 0.10, 0.10))
    for base, d, ln, r in claws:
        mb.add(nh.tube([tuple(base - d * 0.002), tuple(base + d * ln * 0.6), tuple(base + d * ln)], [r, r * 0.8, 0.0],
                       sides=6, scale_xy=(0.7, 1.0)), CLAW, alpha=nh.HORN_ALPHA)
    obj = mb.to_object(name, roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


P = dict(
    # carapace (y, z top, z lower edge, half width at the edge, flare): scapular shield, 9 bands, pelvic shield
    shell=[(-0.235, 0.150, 0.085, 0.080, 0.05), (-0.20, 0.200, 0.075, 0.098, 0.06), (-0.14, 0.232, 0.068, 0.110, 0.06),
           (-0.06, 0.245, 0.068, 0.114, 0.05), (0.02, 0.246, 0.066, 0.114, 0.05), (0.09, 0.236, 0.062, 0.110, 0.06),
           (0.14, 0.212, 0.060, 0.100, 0.07), (0.175, 0.170, 0.062, 0.086, 0.08)],
    shell_th=0.006, bands=(-0.105, 0.035, 9), band_step=0.006, band_scutes=46, scute_scale=70.0, dome=0.7,
    # soft body under the shell (y, z top, z bottom, half width)
    body=[(-0.26, 0.135, 0.07, 0.04), (-0.21, 0.19, 0.06, 0.08), (-0.10, 0.225, 0.055, 0.10), (0.04, 0.225, 0.055, 0.10),
          (0.14, 0.195, 0.065, 0.085), (0.18, 0.15, 0.08, 0.05)],
    head0=(0, -0.235, 0.135), head_pitch=24.0,
    head=[(-0.02, 0.035, -0.04, 0.040), (0.02, 0.040, -0.040, 0.043), (0.06, 0.032, -0.032, 0.033),
          (0.10, 0.022, -0.024, 0.022), (0.14, 0.015, -0.017, 0.014), (0.165, 0.012, -0.013, 0.011),
          (0.172, 0.006, -0.006, 0.006)],
    head_shield=[(0.00, 0.040, 0.0, 0.044), (0.04, 0.038, 0.0, 0.040), (0.08, 0.028, 0.0, 0.028),
                 (0.12, 0.019, 0.0, 0.018), (0.15, 0.014, 0.0, 0.012)],
    eye=(0.05, 0.012, 0.0045),
    ear=(0.05, 0.022, 0.0, 0.017, 0.30),
    legs=[(-0.16, 0.06, 0.11, 0.018, True), (0.11, 0.065, 0.11, 0.021, False)],
    front_toes=(0.010, 0.018, 0.017, 0.008), hind_toes=(0.007, 0.011, 0.013, 0.011, 0.007),
    tail=[(0, 0.17, 0.10), (0.003, 0.27, 0.068), (0.012, 0.365, 0.036), (0.026, 0.45, 0.018), (0.036, 0.505, 0.009)], tail_r=0.026,
    tail_rings=180.0,
    skin=(0.66, 0.56, 0.50), hair=(0.55, 0.48, 0.42),
    shell_col=(0.47, 0.43, 0.38), shell_pale=(0.70, 0.62, 0.50), seam=(0.24, 0.21, 0.18),
    voxel=0.0045, body_tris=5000,
)

if __name__ == "__main__":
    nh.run(lambda: build_armadillo("DasypusNovemcinctus", P), "DasypusNovemcinctus", ground=(0.50, 0.44, 0.32))
