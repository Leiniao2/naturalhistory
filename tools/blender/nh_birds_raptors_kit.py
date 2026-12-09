"""
Shared helpers for the "raptors" set of the birds batch (secretarybird, peregrine falcon, harpy
eagle, shoebill, common raven, toco toucan, common swift).

flier(): a bird in flight for the map's soarers (mapStyle "Soar") and the flight models of the
walkers (species.json "flightModel"): a fused body / neck / head / tail built by the species
(body(b) adds coloured shells to a MeshBuilder), spread wings lofted with nh_flight.make_wing
(planform keyframes and a colour fn per species), optional splayed primaries ("fingers") at the
wing tips, and crisp details (bill, eyes, feet) added by the species afterwards (details(mb)).
Wings lie along X so the game's wing-beat shader flaps everything beyond wingRoot.
Faces -Y, pivot at the body centre.

Also: join() objects, repaint() an object's vertex colours, bills (hooked raptor bill, long
straight bill), a feathered tail panel and tucked feet.
"""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

import nh_flight
import nh_model as nh

BLACK = (0.03, 0.03, 0.035)
WHITE = (0.94, 0.93, 0.90)


def join(objs):
    """Joins the objects into the first one and returns it."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return objs[0]


def repaint(obj, fn):
    """fn(co, normal, rgb) -> new rgb or None (keep), for every face corner of the object.
    The alpha (jaw / horn marks) is kept."""
    me = obj.data
    attr = me.color_attributes.get("Col")
    for li, loop in enumerate(me.loops):
        v = me.vertices[loop.vertex_index]
        c = attr.data[li].color
        nc = fn(v.co, v.normal, (c[0], c[1], c[2]))
        if nc is not None:
            attr.data[li].color = (nc[0], nc[1], nc[2], c[3])
    return obj


def mottle(col, co, amount=0.15, freq=20.0):
    """col a little lighter/darker in a noise pattern (feather texture)."""
    k = amount * noise.noise(Vector(co) * freq)
    return tuple(max(0.0, min(1.0, c * (1 + k))) for c in col)


# ---------------------------------------------------------------- bills

def hooked_bill(base, length, depth, width, hook=1.0, droop=0.0, n=8):
    """A raptor bill from `base` (its root at the face) forward along -Y: deep at the base, the
    upper mandible curving down into a hook over the tip. Returns (bmesh, points)."""
    base = Vector(base)
    pts, rr = [], []
    for i in range(n + 1):
        t = i / n
        z = -droop * length * t - hook * depth * 0.9 * nh.smoothstep(0.55, 1.0, t) ** 1.3
        pts.append(tuple(base + Vector((0, -length * t * (1 - 0.15 * hook * nh.smoothstep(0.7, 1.0, t)), z))))
        rr.append(max(depth * 0.5 * (1 - 0.75 * t ** 1.4), 0.002))
    rr[-1] = 0.0
    return nh.tube(pts, rr, sides=10, scale_xy=(width / depth, 1.0)), pts


def straight_bill(base, length, r0, r1, curve=0.0, scale_xy=(1.0, 1.0), n=8, direction=(0, -1, 0)):
    """A long bill from base along `direction`, tapering r0 -> r1, bending down by curve*length."""
    base, d = Vector(base), Vector(direction).normalized()
    pts, rr = [], []
    for i in range(n + 1):
        t = i / n
        pts.append(tuple(base + d * length * t + Vector((0, 0, -curve * length * t * t))))
        rr.append(r0 + (r1 - r0) * t)
    return nh.tube(pts, rr, sides=12, scale_xy=scale_xy), pts


# ---------------------------------------------------------------- tail, feet, primaries

def tail_panel(root_y, length, w_root, w_tip, z=0.0, fork=0.0, wedge=0.0, thickness=0.02, n=8):
    """A spread tail behind the body (+Y): w_root half-width at the root, w_tip at the end;
    fork > 0 cuts a forked notch (swift), wedge > 0 makes the middle longer (raven)."""
    end = []
    for i in range(n + 1):
        u = i / n * 2 - 1      # -1..1 across the tip
        y = root_y + length * (1 + wedge * (1 - abs(u)) - fork * (1 - abs(u)) ** 1.5)
        end.append((u * w_tip, y, z))
    # root left -> root right -> tip right ... tip left
    outline = [(-w_root, root_y, z), (w_root, root_y, z)] + list(reversed(end))
    return nh.flat_panel(outline, thickness=thickness)


def feet(mb, at, col, claw=(0.08, 0.07, 0.06), r=0.012, length=0.06, spread=0.03, back=True):
    """Feet tucked back under the tail in flight: a short shank and three toes with claws."""
    for sx in (-1, 1):
        a = Vector(at) + Vector((sx * spread, 0, 0))
        b = a + Vector((0, length, -0.01))
        mb.add(nh.tube([tuple(a), tuple(b)], [r, r * 0.8], sides=8), col)
        for k in (-1, 0, 1):
            p = b + Vector((sx * 0.008 * k, 0.0, 0))
            q = p + Vector((sx * 0.012 * k, length * 0.35, -0.012))
            mb.add(nh.tube([tuple(p), tuple(q)], [r * 0.6, r * 0.4], sides=6), col)
            mb.add(nh.tube([tuple(q), tuple(q + Vector((0, length * 0.12, -0.015)))], [r * 0.4, 0.0], sides=5), claw)


def fingers(mb, side, tip_x, le_y, te_y, z, count, length, color, width=0.035, spread=40.0, droop=0.02):
    """Splayed primaries at a broad wing's tip: `count` slender feathers fanned from the hand
    between le_y and te_y, the front ones longest. color(s) -> rgb, s = 0..1 along the feather."""
    for k in range(count):
        f = k / max(1, count - 1)
        y0 = le_y + (te_y - le_y) * (0.1 + 0.8 * f)
        base = Vector((side * (tip_x - 0.04), y0, z))
        ang = math.radians(-8 + spread * f)
        d = Vector((side * math.cos(ang), math.sin(ang), 0))
        L = length * (1.0 - 0.45 * f)
        pts, rr = [], []
        for i in range(5):
            s = i / 4
            pts.append(tuple(base + d * L * s + Vector((0, 0, -droop * s * s))))
            rr.append(width * (0.9 + 0.2 * math.sin(math.pi * s)) * (1 - 0.8 * s ** 2) + 0.002)
        rr[-1] = 0.0
        bm = nh.tube(pts, rr, sides=6, scale_xy=(1.0, 0.22))
        mb.add(bm, lambda co, n, b=base, LL=L: color(min(1.0, (Vector(co) - b).length / LL)), smooth=False)


# ---------------------------------------------------------------- the flier

def flier(name, body, wing_color, half_span, wing_kw=None, details=None, voxel=0.012, max_tris=7000,
          root_x=0.05, smooth=4):
    """body(b): adds the shells of body, neck, head, tail (coloured) to MeshBuilder b; they are
    fused. Wings from nh_flight.make_wing(side, half_span, wing_color, root_x=root_x, **wing_kw).
    details(mb): adds crisp parts (bill, eyes, feet, fingers) to the final builder."""
    b = nh.MeshBuilder()
    body(b)
    fused = b.fuse(voxel=voxel, smooth=smooth, smooth_factor=0.5, max_tris=max_tris)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for side in (-1, 1):
        bm, fn = nh_flight.make_wing(side, half_span, wing_color, root_x=root_x, **(wing_kw or {}))
        mb.add(bm, fn, smooth=False)
    if details:
        details(mb)
    obj = mb.to_object(name)
    xs = [abs(v.co.x) for v in obj.data.vertices]
    print(f"{name}: half span {max(xs):.3f}, wingRoot ~ {root_x / max(xs):.2f}")
    return obj


def bird_eye(mb, at, out, r, skin, iris=(0.30, 0.19, 0.09), ring=None, ring_r=1.6):
    """nh.eye with an optional coloured ring of bare skin around it (toucan, falcon cere)."""
    if ring is not None:
        o = Vector(out).normalized()
        mb.add(nh.ellipsoid(tuple(Vector(at) - o * r * 0.55), (r * ring_r, r * ring_r, r * ring_r * 0.9),
                            subdivisions=2), ring)
        skin = ring
    nh.eye(mb, at, out, r, skin, iris=iris)


def tail_tube(root_y, length, w_root, w_tip, z=0.0, thickness=0.02, n=12, droop=0.0):
    """A spread tail as a flattened tube (dense rings, so colour bands across it survive fuse()):
    from root_y back along +Y, half-width w_root -> w_tip, square-ended."""
    pts, rr = [], []
    for i in range(n + 1):
        t = i / n
        pts.append((0.0, root_y + length * t, z - droop * t * t))
        rr.append(w_root + (w_tip - w_root) * t)
    return nh.tube(pts, rr, sides=16, scale_xy=(1.0, thickness / max(w_root, w_tip)))


# ---------------------------------------------------------------- walkers (nh_neo_bigbird)

def walker_frame(obj, s):
    """Where nh_neo_bigbird.build put the body centre C and the head centre hc for spec s, on the
    finished (grounded) object: found from the expected head top, so extras can be added there."""
    tilt = math.radians(s.body_tilt)
    bw, bl, bh = s.body
    C = Vector((0, 0.05, s.hip + bh * 0.35))
    hc = C + Vector(s.neck[-1]) + Vector((0, -s.head_r * 0.4, s.head_r * 0.3))
    near = [v.co.z for v in obj.data.vertices
            if abs(v.co.x) < s.head_r * 0.5 and abs(v.co.y - hc.y) < s.head_r * 0.5]
    dz = (max(near) - (hc.z + s.head_r)) if near else 0.0
    return C + Vector((0, 0, dz)), hc + Vector((0, 0, dz)), Vector((0, -math.cos(tilt), math.sin(tilt)))


def add_parts(obj, parts):
    """parts(mb) adds crisp pieces; they are joined onto obj. Returns obj."""
    mb = nh.MeshBuilder()
    parts(mb)
    return join([obj, mb.to_object("parts")])
