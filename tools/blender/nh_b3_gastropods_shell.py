"""
Shared helpers for the batch-3 gastropod models (tools/blender/<id>.py of the gastropods clade).

  * coil(): a Raup-style coiled shell, a tube swept along a logarithmic helix around +Z (apex up),
    with a per-vertex colour callback and an optional ornament callback (ribs, cords, keels,
    knobs, spines as radial bumps). Dextral by default (sinistral=True mirrors it).
    Returns the bmesh plus the aperture frame, so the soft body can be attached.
  * orient(): turns a coil so its aperture faces down onto the foot and the spire points
    a given way, placing the aperture centre at a given point: a snail crawling on its foot.
  * snail_body(): a sole, head, and tentacles (2 for sea snails, 4 with eye tips for land
    snails), an optional siphon, coloured with a mottled fn.
  * mottle(): a noise colour fn between two colours.

Conventions as nh_model: faces -Y, Z up, pivot on the ground (callers call nh.ground_to_zero).
"""

import math

import bmesh
from mathutils import Matrix, Vector, noise

import nh_model as nh


def coil(turns=4.0, W=2.5, T=1.0, S=0.6, sides=24, steps=36, r_end=0.3, flat=1.0,
         color=None, orn=None, aperture_col=(0.25, 0.18, 0.14), sinistral=False, apex_cap=True,
         columella=True):
    """Shell coiled around +Z, apex up.
      W: whorl expansion per turn; T: drop of the coil centre per unit radius (0 = planispiral,
      large = tall spire); S: tube radius / coil radius; flat: z-scale of the tube section.
      color(u, th, a, p) -> rgb: u 0 at the apex .. 1 at the aperture, th the coil angle (rad,
      from the apex), a the angle round the tube (0 = outward, pi/2 = up), p the point.
      orn(u, th, a) -> radial multiplier offset (0 = none).
    Returns (bm, info) with info = dict(centre, tangent, out, radius) of the aperture."""
    n = int(turns * steps)
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    rings, cols = [], []
    sx = -1.0 if sinistral else 1.0
    for i in range(n + 1):
        th = i / steps * math.tau
        k = W ** ((i - n) / steps)
        R = r_end * k
        c = Vector((sx * R * math.cos(th), R * math.sin(th), -T * R))
        rt = R * S
        out = Vector((sx * math.cos(th), math.sin(th), 0))
        up = Vector((0, 0, 1))
        u = i / n
        ring, rc = [], []
        for j in range(sides):
            a = j / sides * math.tau
            m = 1.0 + (orn(u, th, a) if orn else 0.0)
            p = c + (out * math.cos(a) + up * math.sin(a) * flat) * rt * m
            ring.append(bm.verts.new(p))
            rc.append(color(u, th, a, p) if color else (0.8, 0.7, 0.55))
        rings.append(ring)
        cols.append(rc)
    for i in range(n):
        for j in range(sides):
            jj = (j + 1) % sides
            vs = [rings[i][j], rings[i][jj], rings[i + 1][jj], rings[i + 1][j]]
            if sinistral:
                vs.reverse()
            f = bm.faces.new(vs)
            idx = [(i, j), (i, jj), (i + 1, jj), (i + 1, j)]
            if sinistral:
                idx.reverse()
            for l, (ii, kk) in zip(f.loops, idx):
                c3 = cols[ii][kk]
                l[cl] = (c3[0], c3[1], c3[2], 1.0)
    # aperture: a recessed dark cap
    ring = rings[-1]
    ctr = sum((v.co for v in ring), Vector()) / len(ring)
    th = n / steps * math.tau
    R = r_end
    dR = R * math.log(W) / math.tau
    tan = Vector((sx * (dR * math.cos(th) - R * math.sin(th)), dR * math.sin(th) + R * math.cos(th), -T * dR)).normalized()
    cv = bm.verts.new(ctr - tan * r_end * S * 0.35)
    for j in range(sides):
        jj = (j + 1) % sides
        vs = [ring[j], ring[jj], cv]
        if not sinistral:
            vs.reverse()
        try:
            f = bm.faces.new(vs)
        except ValueError:
            continue
        for l in f.loops:
            l[cl] = (*aperture_col, 1.0)
    if apex_cap:
        r0 = rings[0]
        av = bm.verts.new(sum((v.co for v in r0), Vector()) / len(r0) + Vector((0, 0, r_end * W ** (-turns) * 0.5)))
        for j in range(sides):
            jj = (j + 1) % sides
            try:
                f = bm.faces.new([r0[j], r0[jj], av])
            except ValueError:
                continue
            for l in f.loops:
                c3 = cols[0][j]
                l[cl] = (c3[0], c3[1], c3[2], 1.0)
    if columella and T > 0.2 and S < 1.0:
        # fill the hollow axis (the umbilicus) with a solid column, so the base reads closed
        nc = 12
        prev = None
        for i in range(0, n + 1, max(1, steps // 6)):
            k = W ** ((i - n) / steps)
            R = r_end * k
            rr = R * (1.0 - S) + R * 0.12
            z = -T * R - R * S * 0.6
            ring = [bm.verts.new((rr * math.cos(j / nc * math.tau), rr * math.sin(j / nc * math.tau), z))
                    for j in range(nc)]
            c3 = color(i / n, i / steps * math.tau, math.pi, ring[0].co) if color else (0.8, 0.7, 0.55)
            if prev is not None:
                for j in range(nc):
                    jj = (j + 1) % nc
                    f = bm.faces.new([prev[j], prev[jj], ring[jj], ring[j]])
                    for l in f.loops:
                        l[cl] = (c3[0], c3[1], c3[2], 1.0)
            prev = ring
        cv = bm.verts.new((0, 0, prev[0].co.z))
        for j in range(nc):
            f = bm.faces.new([prev[j], prev[(j + 1) % nc], cv])
            for l in f.loops:
                l[cl] = (c3[0], c3[1], c3[2], 1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    out = Vector((sx * math.cos(th), math.sin(th), 0))
    return bm, dict(centre=ctr, tangent=tan, out=out, radius=r_end * S)


def orient(bm, info, at=(0, 0, 0.2), down=(0.0, -0.3, -1.0), axis=(-1.0, 0.25, 0.3), scale=1.0):
    """Rotate a coil so the aperture's growth direction (the way the foot comes out) points
    along `down` and the coil axis (apex) along `axis` (made perpendicular to `down`); the
    aperture centre lands at `at`. Defaults: a globular dextral snail crawling, aperture on the
    foot, spire to the left. High-spired shells: axis=(0, 1, 0.35) (spire trailing back)."""
    t = info["tangent"].normalized()
    z = Vector((0, 0, 1))
    z = (z - t * z.dot(t)).normalized()
    src = Matrix((t, z, t.cross(z))).transposed()
    ft = Vector(down).normalized()
    fz = Vector(axis)
    fz = (fz - ft * fz.dot(ft)).normalized()
    dst = Matrix((ft, fz, ft.cross(fz))).transposed()
    r = dst @ src.inverted()
    m = Matrix.Translation(Vector(at)) @ (r.to_4x4()) @ Matrix.Scale(scale, 4) @ Matrix.Translation(-info["centre"])
    nh.transform(bm, m)
    return m


def mottle(a, b, freq=20.0, amt=0.7, seed=(0, 0, 0)):
    s = Vector(seed)

    def fn(co, _n):
        return nh.lerp(a, b, amt * max(0.0, noise.noise(Vector(co) * freq + s)))
    return fn


def snail_body(mb, length=0.9, width=0.30, y0=0.25, head_y=None, col=None, sole_h=0.05,
               tentacles=2, tent_len=0.14, eye=(0.03, 0.03, 0.03), siphon=None, siphon_col=None,
               tent_col=None, head_r=0.08):
    """Foot from y0 (back) forward; head at the front with tentacles.
    tentacles=2: sea-snail cephalic tentacles with eyes at their base; 4: land snail, long upper
    eye stalks with dark eye tips and short lower ones. siphon: (start, end) points or None."""
    col = col or (0.5, 0.45, 0.4)
    tent_col = tent_col or col
    yc = y0 - length / 2
    mb.add(nh.ellipsoid((0, yc, sole_h * 0.9), (width / 2, length / 2, sole_h), subdivisions=3), col)
    hy = head_y if head_y is not None else y0 - length + head_r * 0.6
    hz = sole_h + head_r * 0.45
    mb.add(nh.ellipsoid((0, hy, hz), (head_r, head_r * 1.2, head_r * 0.7), subdivisions=2), col)
    if tentacles == 4:
        for sx in (-1, 1):
            b = Vector((sx * head_r * 0.45, hy - head_r * 0.5, hz + head_r * 0.4))
            tip = b + Vector((sx * tent_len * 0.35, -tent_len * 0.55, tent_len * 0.75))
            mb.add(nh.tube([tuple(b), tuple((b + tip) / 2), tuple(tip)], [head_r * 0.2, head_r * 0.14, head_r * 0.11],
                           sides=6), tent_col)
            mb.add(nh.ellipsoid(tuple(tip), (head_r * 0.15,) * 3, subdivisions=1), eye)
            b2 = Vector((sx * head_r * 0.5, hy - head_r * 0.9, hz - head_r * 0.15))
            t2 = b2 + Vector((sx * 0.02, -tent_len * 0.3, -0.005))
            mb.add(nh.tube([tuple(b2), tuple(t2)], [head_r * 0.14, head_r * 0.08], sides=6), tent_col)
    else:
        for sx in (-1, 1):
            b = Vector((sx * head_r * 0.5, hy - head_r * 0.5, hz + head_r * 0.2))
            tip = b + Vector((sx * tent_len * 0.5, -tent_len * 0.8, tent_len * 0.25))
            mb.add(nh.tube([tuple(b), tuple(tip)], [head_r * 0.2, 0.0], sides=6), tent_col)
            mb.add(nh.ellipsoid(tuple(b + Vector((sx * head_r * 0.15, -head_r * 0.1, head_r * 0.12))),
                                (head_r * 0.13,) * 3, subdivisions=1), eye)
    if siphon:
        p0, p1 = Vector(siphon[0]), Vector(siphon[1])
        mid = (p0 + p1) / 2 + Vector((0, -0.02, 0.03))
        mb.add(nh.tube([tuple(p0), tuple(mid), tuple(p1)], [0.03, 0.026, 0.03], sides=10, cap_end=False),
               siphon_col or col)
