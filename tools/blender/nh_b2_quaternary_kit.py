"""
Small helpers shared by the batch-2 Quaternary species scripts (tag "b2_quaternary").

  * repaint(obj, fn): recolours a finished object's "Col" corner colours in place with
    fn(co, normal, rgb) -> rgb, for markings the shared body-plan builders can't paint
    (an emperor penguin's ear patches, a snowy owl's speckles, an orca's eye patch...).
  * wrap_run(build, name, **preview): like nh_model.run, for scripts that post-process
    a shared builder's object before it is exported.
  * loft(stations, ...), surface_point(bm, origin, dir): opt-in helpers for one-piece lofted
    bird heads, necks and bodies and their bills (no ball heads); see below.
"""

import math

import nh_model as nh


def repaint(obj, fn):
    me = obj.data
    attr = me.color_attributes.get("Col")
    if attr is None:
        return obj
    me.calc_loop_triangles()
    verts = me.vertices
    if attr.domain == "CORNER":
        for li, loop in enumerate(me.loops):
            v = verts[loop.vertex_index]
            c = attr.data[li].color
            nc = fn(v.co, v.normal, (c[0], c[1], c[2]))
            if nc is not None:
                attr.data[li].color = (nc[0], nc[1], nc[2], 1.0)
    else:
        for vi, v in enumerate(verts):
            c = attr.data[vi].color
            nc = fn(v.co, v.normal, (c[0], c[1], c[2]))
            if nc is not None:
                attr.data[vi].color = (nc[0], nc[1], nc[2], 1.0)
    return obj


def wrap_run(build, name, **preview):
    nh.run(build, name, **preview)


# ---------------------------------------------------------------- lofted bird bodies (opt-in)
# A bird's head is never a ball on a neck: bill base, forehead, crown, nape and back are one
# continuous surface. loft() sweeps elliptical sections along a centre line, so a whole
# head + neck + body (or a bill) is one smooth shell. Stations are interpolated with a
# Catmull-Rom spline (sub steps between stations) so the outline has no kinks.

def _cr(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def _spline(vals, sub):
    """Catmull-Rom through a list of floats or Vectors; returns len(vals-1)*sub+1 samples."""
    n = len(vals)
    out = []
    for i in range(n - 1):
        p0 = vals[max(i - 1, 0)]
        p1, p2 = vals[i], vals[i + 1]
        p3 = vals[min(i + 2, n - 1)]
        for k in range(sub):
            out.append(_cr(p0, p1, p2, p3, k / sub))
    out.append(vals[-1])
    return out


def loft(stations, sides=28, sub=3, ridge=0.0, keel=0.0, square=0.0):
    """Closed smooth shell through sections. Each station is (centre, half_width, up, down):
    centre a 3-tuple on the mid-plane (x = 0), half_width across x, up the radius toward the
    back (dorsal), down toward the belly; a station with all radii 0 is a pointed end.
    Order the stations from the front (bill tip or head) to the back (tail). The section
    plane is perpendicular to the centre line, its dorsal axis x cross tangent.
    ridge > 0 pinches the dorsal side into a keel (a bill's culmen); keel > 0 the ventral
    side (a gonys); square > 0 fills the section toward a rounded box (0 = ellipse)."""
    import bmesh
    from mathutils import Vector
    cs = _spline([Vector(s[0]) for s in stations], sub)
    hw = _spline([float(s[1]) for s in stations], sub)
    up = _spline([float(s[2]) for s in stations], sub)
    dn = _spline([float(s[3]) for s in stations], sub)
    X = Vector((1, 0, 0))
    bm = bmesh.new()
    rings = []
    for i, c in enumerate(cs):
        a = cs[max(i - 1, 0)]
        b = cs[min(i + 1, len(cs) - 1)]
        t = (b - a).normalized()
        d = X.cross(t).normalized()
        w, u, l = max(hw[i], 0.0), max(up[i], 0.0), max(dn[i], 0.0)
        if w < 1e-6 and u < 1e-6 and l < 1e-6:
            rings.append([bm.verts.new(c)])
            continue
        ring = []
        for k in range(sides):
            ang = k / sides * math.tau
            sx, sz = math.cos(ang), math.sin(ang)
            if square > 0:
                p = 2.0 + 4.0 * square
                m = (abs(sx) ** p + abs(sz) ** p) ** (-1.0 / p)
                sx, sz = sx * (1 - square) + sx * m * square, sz * (1 - square) + sz * m * square
            r = u if sz > 0 else l
            ww = w * (1 - ridge * max(0.0, sz) ** 2) * (1 - keel * max(0.0, -sz) ** 2)
            ring.append(bm.verts.new(c + X * (sx * ww) + d * (sz * r)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        if len(ra) == 1 and len(rb) == 1:
            continue
        if len(rb) == 1:
            for k in range(len(ra)):
                bm.faces.new([ra[k], ra[(k + 1) % len(ra)], rb[0]])
        elif len(ra) == 1:
            for k in range(len(rb)):
                bm.faces.new([ra[0], rb[(k + 1) % len(rb)], rb[k]])
        else:
            for k in range(len(ra)):
                j = (k + 1) % len(ra)
                bm.faces.new([ra[k], ra[j], rb[j], rb[k]])
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def surface_point(bm, origin, direction):
    """First hit of a ray from origin along direction on bm (a bmesh), as (point, normal);
    used to seat eyes on a lofted or fused head. Returns (None, None) on a miss."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromBMesh(bm)
    hit, n, _i, _d = tree.ray_cast(Vector(origin), Vector(direction).normalized())
    return hit, n


def bill(base, length, depth, width, hook=0.0, droop=0.0, n=10, sides=18, ridge=0.3, keel=0.2,
         tip=0.0015, taper=0.8):
    """A lofted bill from base (a point inside the face, at the gape-culmen middle) forward
    along -Y: depth (vertical) and width at the base, tapering (exponent taper) to a point.
    hook > 0 bends the last third down into a raptor's hook (fraction of depth it drops);
    droop curves the whole bill down by that many units at the tip (decurved bills).
    Embed the base a little inside the head so the forehead runs into the culmen."""
    from mathutils import Vector
    base = Vector(base)
    st = []
    for i in range(n + 1):
        t = i / n
        z = -droop * t * t - hook * depth * nh.smoothstep(0.55, 1.0, t) * 1.1
        y = -length * t + hook * depth * 0.25 * nh.smoothstep(0.8, 1.0, t)
        k = (1 - t) ** taper
        h = depth * 0.5 * k + tip
        w = width * 0.5 * k + tip * 0.8
        if i == n:
            h = w = 0.0
        st.append((tuple(base + Vector((0, y, z))), w, h, h))
    # lofted tip -> base so the section's dorsal axis points up (ridge = culmen, keel = gonys)
    return loft(list(reversed(st)), sides=sides, sub=2, ridge=ridge, keel=keel)


def fix_eyes(mb, shell, at, r, skin, iris, ring=None, ring_r=1.35, lid=True, look=(0.0, 0.0)):
    """Seat a pair of eyes on a shell (bmesh, not consumed): rays from beside the head at
    at = (x_out, y, z) toward the mid-plane. ring: bare-skin eye-ring colour (then a bird eye:
    a glossy eyeball sunk in the skin inside a thin ring, no goggle cup)."""
    from mathutils import Vector
    for sx in (-1, 1):
        o = Vector((sx * abs(at[0]), at[1], at[2]))
        hit, nrm = surface_point(shell, o, (-sx, look[0], look[1]))
        if hit is None:
            continue
        if ring is not None:
            bird_eye(mb, hit, nrm, r, ring, iris, ring_r=ring_r)
        else:
            nh.eye(mb, hit, nrm, r, skin, iris=iris, lid=lid)


def _oriented(center, normal, r_in, r_out):
    """Ellipsoid with radius r_out along normal and r_in across it."""
    from mathutils import Vector
    n = Vector(normal).normalized()
    bm = nh.ellipsoid((0, 0, 0), (r_in, r_in, r_out), subdivisions=2)
    rot = Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
    import bmesh
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return bm


def bird_eye(mb, at, out, r, ring, iris, ring_r=1.3, pupil=0.55):
    """A bird's eye on the skin point at with outward normal out: a thin coloured ring of skin
    (ring_r times the eye radius, barely raised), a glossy eyeball (iris colour) bulging a little
    out of it, a black pupil and a catchlight. No lid or socket cup."""
    from mathutils import Vector
    at, n = Vector(at), Vector(out).normalized()
    mb.add(_oriented(at - n * r * 0.15, n, r * ring_r, r * 0.3), ring)
    mb.add(_oriented(at + n * r * 0.02, n, r, r * 0.38), iris)
    mb.add(_oriented(at + n * r * 0.16, n, r * pupil, r * 0.25), (0.01, 0.01, 0.01))
    up = Vector((0, 0, 1))
    mb.add(nh.ellipsoid(tuple(at + n * r * 0.38 + (up * 0.4 + Vector((0, -0.3, 0))) * r * 0.45),
                        (r * 0.16,) * 3, subdivisions=1), (0.95, 0.95, 0.92))
