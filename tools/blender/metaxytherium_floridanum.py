"""
Procedural Metaxytherium floridanum (Middle-Late Miocene, about 14-7 Ma, Florida and the
Caribbean) for map colonies: an extinct halitheriine dugongid, a sea cow about 3-3.5 m long.

Shape follows complete Florida skeletons (Florida Museum), the dugongid silhouettes of
Velez-Juarbe et al. and the living dugong (closest look-alike) photographed from every side:

- a fat spindle body, widest and deepest just behind mid-length, slightly wider than deep,
  with an elliptical cross-section (no flat flanks), tapering into a thick tail stock;
- a small head with no distinct neck and a strongly down-turned (dugong-like) muzzle that
  ends in a broad, flat, bristly oral disc facing down and forward, the paired crescent
  nostrils on top of the muzzle near its tip, a short chin below and behind the disc;
  face (2026-12 rework, dugong face photos): a deep blunt muzzle ~0.39 of body width with no
  hose-like throat gap, the horseshoe upper-lip pad as two lobes over the disc, a mouth slit,
  a tucked chin;
- small eyes high on the side of the head, sunk in a socket under a soft brow fold;
- short, tapering paddle flippers just behind the head, hanging down and back;
- a whale-like crescent fluke with pointed tips and a median notch (dugong-type tail);
- no hind limbs, no dorsal fin; tusks very small and hidden in life.

Colour inferred from the dugong: grey-brown above, paler below, a few pale scars.

The body is one sweep along a spine that bends down at the front (the muzzle), fused with
the fins into one surface. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/metaxytherium_floridanum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MetaxytheriumFloridanum.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import delphinus_delphis as dd  # noqa: E402  (shared loft helpers only: _interp, fin_slab, curve)

NAME = "MetaxytheriumFloridanum"
BACK = (0.38, 0.34, 0.30)
FLANK = (0.54, 0.50, 0.45)
BELLY = (0.72, 0.68, 0.62)
DISC = (0.30, 0.27, 0.24)
SCAR = (0.72, 0.70, 0.66)

Q0, Q_HEAD, Q1 = -1.0, -0.78, 0.72     # muzzle disc, where the muzzle bends, end of the tail stock
SNOUT_BEND = math.radians(84)          # muzzle deflection at the disc (M. floridanum: dugong-like)

# half sizes along the body (q ~ y on the straight part)
HALF_W = [(-1.0, 0.066), (-0.99, 0.088), (-0.97, 0.097), (-0.93, 0.095), (-0.88, 0.099), (-0.83, 0.110),
          (-0.77, 0.126), (-0.70, 0.142), (-0.62, 0.160), (-0.45, 0.200), (-0.20, 0.240), (0.02, 0.244), (0.22, 0.214),
          (0.40, 0.150), (0.55, 0.090), (0.66, 0.054), (0.72, 0.044)]
HALF_H_TOP = [(-1.0, 0.046), (-0.99, 0.070), (-0.97, 0.080), (-0.93, 0.085), (-0.88, 0.090), (-0.83, 0.100),
              (-0.77, 0.112), (-0.70, 0.122), (-0.62, 0.136), (-0.45, 0.165), (-0.20, 0.195), (0.02, 0.200), (0.22, 0.180),
              (0.40, 0.135), (0.55, 0.090), (0.66, 0.058), (0.72, 0.046)]
HALF_H_BOT = [(-1.0, 0.046), (-0.99, 0.072), (-0.97, 0.086), (-0.93, 0.100), (-0.88, 0.112), (-0.83, 0.124),
              (-0.77, 0.126), (-0.70, 0.134), (-0.62, 0.146), (-0.45, 0.180), (-0.20, 0.210), (0.02, 0.212), (0.22, 0.185),
              (0.40, 0.120), (0.55, 0.075), (0.66, 0.048), (0.72, 0.040)]
CENTER_Z = [(-0.71, 0.0), (-0.5, 0.0), (0.3, 0.0), (0.72, -0.03)]


def w(q): return dd._interp(HALF_W, q)
def ht(q): return dd._interp(HALF_H_TOP, q)
def hb(q): return dd._interp(HALF_H_BOT, q)


def _spine_table(n=400):
    """Spine positions (y, z) and tangent angles for q in [Q0, Q1]: straight behind Q_HEAD,
    bending smoothly down to SNOUT_BEND at the disc."""
    tab = {}
    step = (Q_HEAD - Q0) / n
    y, z = Q_HEAD, dd._interp(CENTER_Z, Q_HEAD)
    pts = [(Q_HEAD, y, z, 0.0)]
    for i in range(1, n + 1):
        q = Q_HEAD - step * i
        a = SNOUT_BEND * nh.smoothstep(Q_HEAD, Q0, q)
        y -= step * math.cos(a)
        z -= step * math.sin(a)
        pts.append((q, y, z, a))
    tab["front"] = list(reversed(pts))
    return tab


_SPINE = _spine_table()


def spine(q):
    """(centre point, tangent angle down from -Y) at q."""
    if q >= Q_HEAD:
        return Vector((0.0, q, dd._interp(CENTER_Z, q))), 0.0
    pts = _SPINE["front"]
    f = (q - Q0) / (Q_HEAD - Q0) * (len(pts) - 1)
    i = max(0, min(len(pts) - 2, int(f)))
    u = f - i
    a, b = pts[i], pts[i + 1]
    return Vector((0.0, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)), a[3] + (b[3] - a[3]) * u


def section(q, ang, n=2.1):
    """Elliptical (very slightly full) section at q, perpendicular to the bent spine."""
    c, s = math.cos(ang), math.sin(ang)
    x = w(q) * math.copysign(abs(c) ** (2.0 / n), c)
    hz = (ht(q) if s >= 0 else hb(q)) * math.copysign(abs(s) ** (2.0 / n), s)
    p, a = spine(q)
    up = Vector((0.0, -math.sin(a), math.cos(a)))   # spine tangent is (0, -cos a, -sin a)
    return p + Vector((x, 0.0, 0.0)) + up * hz


def sweep(nq, na):
    bm = bmesh.new()
    qs = [Q0 + (Q1 - Q0) * (0.5 - 0.5 * math.cos(i / (nq - 1) * math.pi)) for i in range(nq)]
    rings = []
    for i, q in enumerate(qs):
        if i in (0, nq - 1):
            p = sum((section(q, k / na * math.tau) for k in range(na)), Vector()) / na
            rings.append([bm.verts.new(p)])
        else:
            rings.append([bm.verts.new(section(q, k / na * math.tau)) for k in range(na)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(na):
                bm.faces.new([a[0], b[(k + 1) % na], b[k]])
        elif len(b) == 1:
            for k in range(na):
                bm.faces.new([a[k], a[(k + 1) % na], b[0]])
        else:
            for k in range(na):
                j = (k + 1) % na
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _disc_frame(q):
    """(centre, forward, up) of the bent muzzle at q: forward is the way the muzzle points
    (down at the disc), up is the muzzle's dorsal side (mostly -Y at the disc)."""
    c, a = spine(q)
    return c, Vector((0.0, -math.cos(a), -math.sin(a))), Vector((0.0, -math.sin(a), math.cos(a)))


def mouth_parts():
    """Dugong mouth seen on the disc: the big horseshoe upper lip (two fleshy lobes split by a
    midline groove) filling the down-facing oral disc, and a small lower lip / chin tucked
    behind it, joined back into the throat so there is no gap under the muzzle."""
    c, fwd, up = _disc_frame(-0.975)
    out = []
    for sx in (-1, 1):   # upper-lip lobes, bulging down past the disc
        at = c + fwd * 0.024 + Vector((sx * 0.040, 0.0, 0.0)) - up * 0.016
        out.append(nh.ellipsoid(tuple(at), (0.056, 0.058, 0.046), subdivisions=3))
    c2, fwd2, up2 = _disc_frame(-0.95)   # lower lip / chin tucked just behind the disc
    out.append(nh.ellipsoid(tuple(c2 + fwd2 * 0.012 - up2 * 0.064), (0.052, 0.050, 0.044), subdivisions=3))
    return out


def flipper(sign):
    """Short tapering paddle with a rounded tip, hanging down and back behind the head."""
    droop, sweep_k = math.radians(58), 0.55
    q_root = -0.60
    def frame(u, v):
        x = sign * (w(u) * 0.80 + v * math.cos(droop))
        z = -hb(u) * 0.45 - v * math.sin(droop)
        return Vector((x, u + v * sweep_k, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    a, b = (q_root - 0.055, 0.0), (q_root + 0.05, 0.0)
    tip = (q_root + 0.03, 0.27)
    pts = [a] + dd.curve(a, tip, 0.16, 10) + dd.curve(tip, b, 0.20, 10) + [b]
    th = [0.040 - 0.026 * min(1.0, v / 0.27) for _u, v in pts]
    return dd.fin_slab(pts, th, frame)


def flukes():
    """Crescent fluke: swept leading edge, pointed tips, median notch."""
    z0 = dd._interp(CENTER_Z, Q1)
    half = [(0.0, 0.64), (0.045, 0.68)] + dd.curve((0.045, 0.68), (0.31, 0.99), -0.05, 10) \
        + dd.curve((0.31, 0.99), (0.03, 0.865), 0.17, 12) + [(0.03, 0.865), (0.0, 0.845)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [0.050 - 0.036 * min(1.0, abs(x) / 0.30) for x, _y in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((u, v, z0 - 0.01 * (v - 0.66) / 0.3)), Vector((0.0, 0.0, 1.0))))


def rel_z(p):
    q = max(min(p.y, Q1), Q_HEAD)
    c, _a = spine(q)
    d = p.z - c.z
    return d / max(ht(q) if d >= 0 else hb(q), 1e-3)


def body_color(p, n):
    r = rel_z(p)
    col = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.7, -0.1, r))
    col = nh.lerp(col, BACK, nh.smoothstep(0.0, 0.7, r))
    col = nh.lerp(col, BACK, 0.25 * nh.smoothstep(0.1, 0.5, noise.noise(p * 7.0)))
    # pale scars (dugongs carry many), thin streaks along the body
    s = noise.noise(Vector((p.x * 6.0, p.y * 1.5, p.z * 6.0)) + Vector((4.0, 2.0, 7.0)))
    col = nh.lerp(col, SCAR, 0.15 * nh.smoothstep(0.47, 0.52, s) * (1.0 - nh.smoothstep(0.52, 0.62, s)))
    # bristly oral disc: darker underside of the muzzle tip
    if p.y < -0.88:
        c, a = spine(-0.985)
        fwd = Vector((0.0, -math.cos(a), -math.sin(a)))
        k = nh.smoothstep(0.4, 0.85, n.dot(fwd)) * nh.smoothstep(-0.02, 0.01, (p - c).dot(fwd))
        col = nh.lerp(col, DISC, k)
    # flippers and fluke a touch darker
    if p.y > Q1 + 0.01 or (abs(p.x) > w(max(min(p.y, Q1), Q0)) * 1.05 and p.y > -0.75):
        col = nh.lerp(col, BACK, 0.35)
    return col


def sculpt(bm):
    """Faint skin ripple and a few soft transverse creases behind the head."""
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, nrm = v.co, v.normal
        d = noise.noise(p * 26.0) * 0.0004
        if -0.78 < p.y < -0.60:
            d -= 0.0018 * (0.5 + 0.5 * math.cos((p.y + 0.78) * 2 * math.pi / 0.05)) * nh.smoothstep(-0.78, -0.72, p.y)
        offs.append((v, nrm * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def eye_spots(tree):
    """Where the small eyes sit: high on the side of the head, a little behind the muzzle bend."""
    spots = []
    for sx in (-1, 1):
        q = -0.80
        c, _a = spine(q)
        start = c + Vector((sx * 0.3, 0.0, ht(q) * 0.40))
        hit = tree.ray_cast(start, Vector((-sx, 0.0, 0.0)), 0.5)
        if hit[0] is not None:
            spots.append((hit[0].copy(), hit[1].copy()))
    return spots


def eye_sockets(bm, spots):
    """Dugong eyes sit deep in a wrinkled socket under a soft brow fold: sink the skin round
    each eye and raise a low fold above it."""
    for v in bm.verts:
        for at, nrm in spots:
            d = v.co - at
            r = d.length
            if r < 0.05:
                v.co -= nrm * 0.0055 * math.exp(-(r / 0.017) ** 2)
                above = d.z - 0.016
                v.co += nrm * 0.0035 * math.exp(-(above / 0.008) ** 2 - (d.y / 0.024) ** 2)
    bm.normal_update()


def details(mb, tree):
    # crescent nostrils on top of the muzzle near its tip
    c, a = spine(-0.93)
    up = Vector((0.0, -math.sin(a), math.cos(a)))
    for sx in (-1, 1):
        at = c + Vector((sx * 0.030, 0.0, 0.0)) + up * ht(-0.93) * 2.0
        hit = tree.ray_cast(at, -up, 0.3)
        if hit[0] is not None:
            mb.add(nh.ellipsoid(tuple(hit[0] - hit[1] * 0.002), (0.016, 0.008, 0.005), subdivisions=2),
                   (0.08, 0.07, 0.06))
    # mouth: a dark crescent slit between the upper-lip pad and the chin
    c, fwd, up = _disc_frame(-0.962)
    at = c + fwd * 0.3 - up * 0.034
    hit = tree.ray_cast(at, -fwd, 0.5)
    if hit[0] is not None:
        mb.add(nh.ellipsoid(tuple(hit[0] - hit[1] * 0.003), (0.050, 0.007, 0.005), subdivisions=2),
               (0.06, 0.05, 0.05))
    # small eyes high on the side of the head
    for at, nrm in eye_spots(tree):
        nh.eye(mb, at - nrm * 0.003, nrm, 0.010, FLANK, iris=(0.10, 0.07, 0.05), forward=(0, -1, 0))


# Tail stock (2026-12-28): dugong photos and the Velez-Juarbe silhouettes show a deep, laterally
# compressed peduncle (taller than wide, with soft dorsal and ventral keels) running into the fluke;
# the tables above give a round stalk. Applied only in this species' own build(), so the
# nh_vg_sirenian species that reuse these tables keep their shapes.
TAIL_DEPTH = [(0.30, 1.0), (0.40, 1.08), (0.55, 1.24), (0.66, 1.40), (0.72, 1.40)]


def _deepen_tail():
    global HALF_H_TOP, HALF_H_BOT
    f = lambda q: dd._interp(TAIL_DEPTH, q) if q > 0.30 else 1.0
    HALF_H_TOP = [(q, v * f(q)) for q, v in HALF_H_TOP]
    HALF_H_BOT = [(q, v * f(q)) for q, v in HALF_H_BOT]


def build():
    import nh_cre_core as cc
    _deepen_tail()
    from mathutils.bvhtree import BVHTree
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(sweep(150, 48), grey)
    for m in mouth_parts():
        parts.add(m, grey)
    parts.add(flukes(), grey)
    for sg in (-1, 1):
        parts.add(flipper(sg), grey)
    fused = parts.fuse(voxel=0.008, smooth=6, smooth_factor=0.5)
    sculpt(fused)
    fused = cc.decimate(fused, 13000)
    eye_sockets(fused, eye_spots(BVHTree.FromBMesh(fused)))
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused.copy(), body_color)
    details(mb, tree)
    fused.free()
    obj = mb.to_object(NAME, roughness=0.6)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.05, 0.22, 0.32), views=((35, 25), (-90, 5), (0, 80)))
