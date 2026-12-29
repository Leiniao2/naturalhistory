"""
Procedural Maiacetus inuus (Middle Eocene, ~47.5 Ma, Habib Rahi Fm., Pakistan)
for map colonies: an amphibious protocetid whale that still gave birth on land.

Built in metres to the dossier (tools/dossiers/animals/maiacetus_inuus.md):
2.6 m long, 280-390 kg. A distinct, long-snouted head (~0.5 m) with conical
front teeth and triangular cheek teeth along the lips, eyes set high on the
sides, nostrils a little back on the snout; a short thick neck; a long,
deep-chested, otter-like body; a long, thick, round tail with no fluke; short
forelimbs with webbed five-fingered hands ending in small hooves, held back
along the chest while swimming; big hind limbs with long webbed feet, trailing
in the power stroke (Maiacetus was a foot-powered swimmer). Smooth,
countershaded skin (inferred).

This file also holds the shared protocetid builder (build_archaeocete) used by
protocetus_atavus.py, georgiacetus_vogtlensis.py and remingtonocetus_harudiensis.py
(each passes its own measured stations and limbs). Faces -Y, pivot at the body
centre (Swim).

Usage:
  blender --background --python tools/blender/maiacetus_inuus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MaiacetusInuus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402  (set_eye, Surface only)

TOOTH = (0.92, 0.89, 0.80)
HOOF = (0.22, 0.19, 0.16)


def loft(rows, sides=28):
    """rows: (y, z top, z bottom, half width), y from the snout tip (0) backward."""
    bm = bmesh.new()
    rings = []
    for y, zt, zb, hw in rows:
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - 0.10 * max(0.0, sa) ** 2 + 0.03 * max(0.0, -sa))
            ring.append(bm.verts.new((ca * w, y, zc + sa * hh)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def section(rows, y):
    """Interpolated (z top, z bottom, half width) of the body at y."""
    for a, b in zip(rows, rows[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
    r = rows[0] if y < rows[0][0] else rows[-1]
    return r[1], r[2], r[3]


def paddle(b, root, tip, width, th, col, fingers=5, hooves=None, spread=1.0):
    """A webbed hand or foot: a flat, leaf-shaped web from root to tip with finger ridges;
    small hooves on the finger tips (hooves: list collecting (pos, dir, size))."""
    root, tip = Vector(root), Vector(tip)
    d = (tip - root)
    ln = d.length
    d.normalize()
    side = Vector((1, 0, 0)) - d * d.x
    side.normalize()
    pts = [root + d * (ln * k / 4) for k in range(5)]
    b.add(nh.tube([tuple(p) for p in pts], [width * 0.35, width * 0.45, width * 0.55, width * 0.5, width * 0.25],
                  sides=14, scale_xy=(1.0, th / width * 2.2)), col)
    for i in range(fingers):
        f = (i / (fingers - 1) - 0.5) * 2 if fingers > 1 else 0.0
        a = root + d * ln * 0.35 + side * f * width * 0.25
        e = tip + side * f * width * 0.48 * spread - d * ln * 0.05 * abs(f)
        b.add(nh.tube([tuple(a), tuple(e)], [th * 0.75, th * 0.55], sides=8), col)
        if hooves is not None:
            hooves.append((e, (e - a).normalized(), th * 0.9))


def build_archaeocete(name, P):
    rows = P["rows"]
    back, belly = P["back"], P["belly"]
    b = nh.MeshBuilder()
    b.add(loft(rows, 30), back)
    # jaw: the mandible's lower edge and the masseter bulge behind the eye
    jy0, jy1 = P["jaw"]
    for sx in (-1, 1):
        zt, zb, hw = section(rows, jy1 - 0.02)
        b.add(nh.ellipsoid((sx * hw * 0.65, jy1 - 0.03, zb * 0.35), (hw * 0.4, (jy1 - jy0) * 0.22, (zt - zb) * 0.22)), back)
    hooves = []
    # forelimbs: short, folded back along the chest, webbed hands
    fy, fl, fr = P["fore"]       # shoulder y, limb length, upper-arm radius
    zt, zb, hw = section(rows, fy)
    for sx in (-1, 1):
        sh = Vector((sx * hw * 0.75, fy, zb * 0.55))
        el = sh + Vector((sx * fl * 0.16, fl * 0.38, -fl * 0.26))
        wr = el + Vector((sx * fl * 0.08, fl * 0.38, -fl * 0.02))
        b.add(nh.ellipsoid(tuple(sh.lerp(el, 0.4)), (fr * 1.2, fr * 1.5, fl * 0.26)), back)
        b.add(nh.tube([tuple(sh), tuple(el), tuple(wr)], [fr * 1.1, fr * 0.8, fr * 0.6], sides=12), back)
        paddle(b, wr, wr + Vector((sx * fl * 0.10, fl * 0.36, -fl * 0.02)), P["hand_w"], fr * 0.35, back, 5,
               hooves if P.get("hooves", True) else None)
    # hind limbs: trailing back alongside the tail base in the power stroke, long webbed feet
    hy, hl, hr, foot_l, foot_w = P["hind"]
    zt, zb, hw = section(rows, hy)
    for sx, stroke in ((-1, 1.0), (1, 0.85)):
        hip = Vector((sx * hw * 0.70, hy, zb * 0.45))
        kn = hip + Vector((sx * hl * 0.16, -hl * 0.10 * stroke + hl * 0.12, -hl * 0.42))
        an = kn + Vector((sx * hl * 0.04, hl * 0.55, -hl * 0.02 * stroke))
        b.add(nh.ellipsoid(tuple(hip.lerp(kn, 0.45)), (hr * 1.25, hr * 1.5, hl * 0.30)), back)
        b.add(nh.ellipsoid(tuple(kn.lerp(an, 0.35)), (hr * 0.85, hl * 0.25, hr * 0.85)), back)
        b.add(nh.tube([tuple(hip), tuple(kn), tuple(an)], [hr * 1.1, hr * 0.75, hr * 0.5], sides=12), back)
        paddle(b, an, an + Vector((sx * foot_l * 0.18, foot_l, -foot_l * 0.05 * stroke)), foot_w, hr * 0.3, back, 5,
               hooves if P.get("hooves", True) else None, spread=1.1)
    fused = b.fuse(voxel=P.get("voxel", 0.009), smooth=10, smooth_factor=0.55, max_tris=P.get("max_tris", 11000))
    fused.normal_update()
    surf = q.Surface(fused)

    def colour(co, n):
        c = nh.lerp(back, belly, nh.smoothstep(0.05, -0.6, n.z))
        c = nh.lerp(c, nh.lerp(back, (0.0, 0.0, 0.0), 0.35), nh.smoothstep(0.5, 0.95, n.z) * 0.6)
        m = noise.noise(co * P.get("mottle_f", 9.0))
        c = nh.lerp(c, nh.lerp(c, belly, 0.5), 0.35 * max(0.0, m) * nh.smoothstep(0.4, -0.2, n.z))
        return tuple(max(0.0, v * (1.0 + 0.05 * noise.noise(co * 60.0))) for v in c)

    mb = nh.MeshBuilder()
    mb.add(fused, colour)
    # eyes: high on the side of the skull, looking out and a little up
    ey, er = P["eye"]
    zt, zb, hw = section(rows, ey)
    for sx in (-1, 1):
        p, n = surf.hit((0, ey, zt * 0.55), (sx, 0, 0.6))
        q.set_eye(mb, p, n, er, back, (0, -1, 0), iris=(0.18, 0.12, 0.06))
        # brow rim over the eye
    # nostrils: a pair of slits on top of the snout, retracted back from the tip
    ny = P["nostril"]
    for sx in (-1, 1):
        zt, zb, hw = section(rows, ny)
        p, n = surf.hit((sx * hw * 0.3, ny, 0.0), (0, 0, 1))
        mb.add(nh.tube([tuple(p + Vector((0, -0.012, 0))), tuple(p + Vector((sx * 0.004, 0.012, 0)))], [0.004, 0.003],
                       sides=6), (0.08, 0.07, 0.06))
    # the lip line and teeth: conical incisors and canines in front, triangular premolars behind,
    # the uppers hanging over the lower jaw (the jaws closed, the teeth showing)
    my0, my1 = P["mouth"]
    nt = P["teeth"]
    gape = []
    for i in range(nt + 1):
        y = my0 + (my1 - my0) * i / nt
        zt, zb, hw = section(rows, y)
        zl = zb + (zt - zb) * P.get("lip", 0.42)
        for sx in (-1, 1):
            p, n = surf.hit((0, y, zl), (sx, 0, 0))
            gape.append((sx, i, p))
    for sx in (-1, 1):
        pts = [p for s2, _i, p in gape if s2 == sx]
        mb.add(nh.tube([tuple(p + Vector((sx * 0.001, 0, 0))) for p in pts], [0.0035] * len(pts), sides=6),
               (0.10, 0.07, 0.06))
        for i, p in enumerate(pts[:-1]):
            front = i < nt * 0.35
            sz = P["tooth"] * (1.0 if front else 0.8)
            # upper tooth hangs down over the lip, lower tooth points up (interlocking, offset half a step)
            up_d = Vector((sx * 0.25, 0, -1)).normalized()
            base = p + Vector((sx * 0.003, 0, sz * 0.25))
            mb.add(nh.tube([tuple(base), tuple(base + up_d * sz)], [sz * (0.30 if front else 0.42), 0.0], sides=6,
                           scale_xy=(1.0, 1.0 if front else 0.45)), TOOTH, alpha=nh.IVORY_ALPHA)
            if i < len(pts) - 2 and i < nt * 0.6:
                lb = p.lerp(pts[i + 1], 0.5) + Vector((sx * 0.003, 0, -sz * 0.25))
                mb.add(nh.tube([tuple(lb), tuple(lb + Vector((sx * 0.25, 0, 1)).normalized() * sz * 0.85)],
                               [sz * (0.28 if front else 0.38), 0.0], sides=6, scale_xy=(1.0, 1.0 if front else 0.45)),
                       TOOTH, alpha=nh.IVORY_ALPHA)
    for pos, d, sz in hooves:
        mb.add(nh.tube([tuple(pos - d * sz * 0.3), tuple(pos + d * sz * 0.9)], [sz * 0.75, sz * 0.25], sides=8,
                       scale_xy=(1.0, 0.6)), HOOF, alpha=nh.HORN_ALPHA)
    obj = mb.to_object(name, roughness=0.55)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


def run(name, P):
    nh.run(lambda: build_archaeocete(name, P), name, background=(0.05, 0.22, 0.32),
           views=((35, 25), (-90, 5), (0, 80)))


# Maiacetus inuus: 2.6 m (Gingerich et al. 2009 skeleton); head ~0.5 m; deep chest; long thick tail.
P = dict(
    rows=[
        (0.00, 0.012, -0.030, 0.020),
        (0.04, 0.030, -0.044, 0.032),
        (0.14, 0.046, -0.058, 0.038),
        (0.26, 0.066, -0.072, 0.052),
        (0.35, 0.092, -0.086, 0.092),
        (0.43, 0.112, -0.104, 0.142),
        (0.50, 0.118, -0.118, 0.140),
        (0.58, 0.118, -0.122, 0.104),
        (0.68, 0.150, -0.160, 0.130),
        (0.78, 0.185, -0.195, 0.168),
        (0.90, 0.205, -0.220, 0.188),
        (1.10, 0.215, -0.222, 0.195),
        (1.30, 0.205, -0.200, 0.185),
        (1.48, 0.180, -0.168, 0.160),
        (1.64, 0.140, -0.130, 0.125),
        (1.84, 0.100, -0.090, 0.088),
        (2.04, 0.072, -0.064, 0.062),
        (2.24, 0.048, -0.042, 0.042),
        (2.44, 0.026, -0.022, 0.023),
        (2.60, 0.006, -0.006, 0.006),
    ],
    jaw=(0.20, 0.52),
    fore=(0.86, 0.40, 0.045), hand_w=0.11,
    hind=(1.46, 0.46, 0.055, 0.40, 0.21),
    eye=(0.40, 0.022), nostril=0.13,
    mouth=(0.015, 0.40), teeth=9, tooth=0.017, lip=0.35,
    back=(0.29, 0.27, 0.24), belly=(0.74, 0.70, 0.62),
    voxel=0.009, max_tris=11000,
)

if __name__ == "__main__":
    run("MaiacetusInuus", P)
