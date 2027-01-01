"""
Shared rhinoceros body for the rhino species scripts (woolly rhino, Elasmotherium, Teleoceras).

nh_neo_quad.py builds its quadrupeds from overlapping primitives (chest, hip, hump and belly
ellipsoids, tube legs, a tube snout), which on a rhino read as balls stuck together with a
tube for a head. Rhinos are instead one heavy, continuous mass, so this module lofts them:

  * body: one loft from the rump to the back of the head, its cross-section (belly line,
    back line, half-width) given at keyframes along the length and interpolated smoothly, so
    the withers hump, the dip of the back, the rump and the deep slung belly are a single
    surface. The flanks are fullest low down (a barrel), the back narrower.
  * head: a second loft along the head axis (occiput -> lip) with its own profile: the raised
    occiput, the dished forehead, the boss under the nasal horn, the deep jaw and the broad
    square (or pointed) lip; tube ears, nostrils.
  * legs: short, thick pillars with the forearm / gaskin muscles, a knobbly wrist and hock and
    a broad three-toed foot with blunt nails.
  * skin folds cut into the fused surface after the fuse (so the smoothing can't erase them):
    the deep fold behind the shoulder, the one in front of the thigh, folds round the neck and
    rings at the wrists and hocks, each an overhanging lip over a sharp groove, darkened.
  * optional coat (woolly rhino): clumped shag and a fringe of hair hanging under the belly,
    throat and on the hump.
  * eyes from nh_neo_quad.details (small, set low), horns lofted with a flattened cross-section.

Faces -Y, pivot on the ground. Units: model units (about metres / scale of the old models).
"""

import math
from dataclasses import dataclass, field, replace

import bmesh
from mathutils import Vector, noise

import nh_model as nh
import nh_neo_quad as q

NAIL = (0.20, 0.18, 0.16)


@dataclass
class Rhino:
    name: str
    # body keyframes from rump (+y) to the back of the head (-y): (y, belly z, back z, half-width)
    body: list
    low_full: float = 0.42           # where the flank is widest, from the belly (0) to the back (1)
    back_narrow: float = 0.80        # half-width at the top of the back relative to the widest
    # head: back-of-skull point, pitch (deg down), length, profile keyframes
    # (t, half-width, top above the axis, bottom below the axis) in model units
    head0: tuple = (0, -1.0, 0.75)
    head_pitch: float = 35.0
    head_len: float = 0.6
    head: list = field(default_factory=list)
    lip: str = "square"              # square (grazer) or pointed (browser)
    ears: tuple = (0.10, 0.07, 0.10)  # length, base radius, t
    ear_out: float = 0.55             # how far the ears lean out sideways
    eye_t: float = 0.50
    eye_u: float = 0.0                # eye height above the head axis (model units)
    eye_r: float = 0.016
    # legs: y of the front / hind pillar, x, radii (upper, lower, foot), heights
    leg_y: tuple = (-0.48, 0.62)
    leg_x: float = 0.22
    leg_r: tuple = (0.13, 0.085, 0.10)
    wrist_z: float = 0.18            # height of the wrist / hock relative to the elbow
    stride: float = 0.08
    # horns: dicts t, u (on the head axis frame, model units), len, base (fore-aft half-depth),
    # width (side half-width), dir (y, z), bend (y, z per length), colours
    horns: list = field(default_factory=list)
    dome: tuple = None               # Elasmotherium: (t, radius, height) forehead dome
    folds: list = field(default_factory=list)  # see cut_folds
    tail_len: float = 0.25
    # coat
    shag: float = 0.0
    fringe: float = 0.0
    hump_hair: float = 0.0
    # colours
    coat: tuple = (0.45, 0.42, 0.38)
    dark: tuple = (0.32, 0.30, 0.27)
    pale: tuple = (0.58, 0.55, 0.50)
    countershade: float = 0.45
    muzzle: tuple = None
    fold_dark: float = 0.22
    horn_col: tuple = (0.30, 0.26, 0.21)
    horn_tip: tuple = (0.12, 0.10, 0.09)
    voxel: float = 0.011
    max_tris: int = 24000
    rest: bool = False               # opt-in lying-down pose (<Model>Rest.fbx); default off keeps old output


# ---------------------------------------------------------------- interpolation

def _catmull(keys, x, idx):
    """Smooth (Catmull-Rom) interpolation of column idx of keyframes sorted by column 0."""
    if x <= keys[0][0]:
        return keys[0][idx]
    if x >= keys[-1][0]:
        return keys[-1][idx]
    for i in range(len(keys) - 1):
        if keys[i][0] <= x <= keys[i + 1][0]:
            break
    p1, p2 = keys[i], keys[i + 1]
    p0 = keys[i - 1] if i > 0 else p1
    p3 = keys[i + 2] if i + 2 < len(keys) else p2
    t = (x - p1[0]) / (p2[0] - p1[0])
    # tangents scaled to the uneven spacing
    m1 = (p2[idx] - p0[idx]) / max(p2[0] - p0[0], 1e-6) * (p2[0] - p1[0])
    m2 = (p3[idx] - p1[idx]) / max(p3[0] - p1[0], 1e-6) * (p2[0] - p1[0])
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * p1[idx] + (t3 - 2 * t2 + t) * m1 + (-2 * t3 + 3 * t2) * p2[idx] + (t3 - t2) * m2


def _section(w, zb, zt, low, narrow, a):
    """A point of a body cross-section: angle a from the side (0 = +x, pi/2 = top)."""
    zc = zb + (zt - zb) * low
    c, s = math.cos(a), math.sin(a)
    if s >= 0:   # upper part: narrowing toward the spine
        e = 2.2
        z = zc + (zt - zc) * (abs(s) ** (2 / e))
        wk = 1.0 - (1.0 - narrow) * (s ** 2)
    else:        # lower part: full, flat-bottomed barrel
        e = 2.6
        z = zc - (zc - zb) * (abs(s) ** (2 / e))
        wk = 1.0
    x = w * wk * math.copysign(abs(c) ** (2 / e), c)
    return x, z


# ------------------------------------------------------------ lying-down rest pose (generic)
# Opt-in (R.rest), same idea as nh_neo_quad.rest_spec()/leg_front_rest()/leg_hind_rest(): here the
# body keyframes (R.body's belly/back z) ARE what sets the legs() pillar's reach (legs() attaches
# each leg near the belly height at that y and runs it straight to the ground), so lowering those
# keyframes by a constant amount is the rhino equivalent of shrinking leg_f/leg_h - the torso's
# cross-section (depth, width) is untouched, only its height above the ground drops. No rhino
# species calls nh_rhino.build() directly (they all bypass it with their own sculpted-face build(),
# the same situation as diprotodon_optatum.py / nimbadon_lavarackorum.py for nh_neo_quad), so this
# is exercised by each species' own hand-ported rest branch, not by build() below for now.

def rest_spec(R):
    """A copy of R for the REST pose: the body loft AND the head anchor (head0) both lowered by
    the same constant drop, so the belly settles near the ground (the pillar legs, now very short,
    are redrawn by legs_rest()) and the neck/head - which hangs off the fixed-in-model-space
    head0, not off anything derived from the body loft - stays attached to the lowered torso
    instead of floating at its old (walking) height. The rhino equivalent of
    nh_neo_quad.rest_spec()."""
    rl = R.leg_r[1]
    min_zb = min(k[1] for k in R.body)
    drop = max(0.0, min_zb - rl * 1.3)
    body2 = [(y, zb - drop, zt - drop, w) for (y, zb, zt, w) in R.body]
    head0 = (R.head0[0], R.head0[1], R.head0[2] - drop)
    return replace(R, body=body2, head0=head0)


def legs_rest(b, R, col, foot_col):
    """The short pillar legs folded forward along the (now close) ground, sphinx-style: a shoulder
    / haunch mass buried in the lowered body, the limb reaching forward to a foot flat on the
    ground - reach as a fraction of the snout-rump length (not of the collapsed standing leg
    height), the same idea as nh_neo_quad.leg_front_rest() / leg_hind_rest()."""
    keys = sorted(R.body, key=lambda k: k[0])
    y0, y1 = keys[0][0], keys[-1][0]
    length = abs(y1 - y0)
    yf, yh = R.leg_y
    x = R.leg_x
    ru, rl, rf = R.leg_r
    for side, (y, front) in ((-1, (yf, True)), (1, (yf, True)), (-1, (yh, False)), (1, (yh, False))):
        zb = _catmull(keys, y, 1)
        zt = _catmull(keys, y, 2)
        top = Vector((side * x * 0.6, y, zb + (zt - zb) * 0.32))
        reach = length * (0.16 if front else 0.26)   # toward -y (forward, both legs tuck the same way)
        elbow = Vector((side * x * 0.95, y - reach * 0.4, ru * 1.05))
        foot = Vector((side * x, y - reach, 0.0))
        b.add(nh.ellipsoid(tuple(top), (ru * 1.2, ru * 1.7, ru * 1.9)), col)           # shoulder / haunch mass
        b.add(nh.tube([tuple(top), tuple(elbow)], [ru * 1.1, ru * 0.9], sides=12), col)  # upper limb, folded down
        b.add(nh.tube([tuple(elbow), tuple(elbow.lerp(foot, 0.5) + Vector((0, 0, rl * 0.3))), tuple(foot)],
                      [rl * 0.95, rl * 0.8, rl * 0.85], sides=12), col)                # lower limb, forward
        fc = foot + Vector((0, rf * 0.2, rf * 0.38))
        b.add(nh.ellipsoid(tuple(fc), (rf * 0.98, rf * 1.0, rf * 0.36)), foot_col)
        R._feet.append((foot, rf))


def body_loft(R, rings=70, sides=36):
    keys = sorted(R.body, key=lambda k: k[0])
    y0, y1 = keys[0][0], keys[-1][0]
    bm = bmesh.new()
    loops = []
    for i in range(rings + 1):
        y = y0 + (y1 - y0) * i / rings
        zb, zt, w = (_catmull(keys, y, k) for k in (1, 2, 3))
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            x, z = _section(w, zb, zt, R.low_full, R.back_narrow, a)
            ring.append(bm.verts.new((x, y, z)))
        loops.append(ring)
    _skin_rings(bm, loops)
    return bm


def _skin_rings(bm, loops, caps=True):
    n = len(loops[0])
    for a, c in zip(loops, loops[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], c[j], c[k]])
    if caps:
        bm.faces.new(list(reversed(loops[0])))
        bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


# ---------------------------------------------------------------- head

class Frame:
    """Head frame compatible with nh_neo_quad.Layout.h / details (duck-typed)."""

    def __init__(self, R, spec):
        self.s = spec
        p = math.radians(R.head_pitch)
        self.F = Vector((0, -math.cos(p), -math.sin(p)))
        self.U = Vector((0, -math.sin(p), math.cos(p)))
        self.hb = Vector(R.head0)
        self.R = R

    def h(self, t, sd=0.0, u=0.0):
        L = self.s.head_len
        return tuple(self.hb + self.F * (t * L) + Vector((sd * L, 0, 0)) + self.U * (u * L))

    def at(self, t, x=0.0, u=0.0):
        """Like h() but x and u in model units."""
        return self.hb + self.F * (t * self.R.head_len) + Vector((x, 0, 0)) + self.U * u


def head_loft(R, H, rings=40, sides=28):
    keys = sorted(R.head, key=lambda k: k[0])
    bm = bmesh.new()
    loops = []
    t0, t1 = keys[0][0], keys[-1][0]
    for i in range(rings + 1):
        t = t0 + (t1 - t0) * i / rings
        w, top, bot = (_catmull(keys, t, k) for k in (1, 2, 3))
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, s = math.cos(a), math.sin(a)
            e = 2.4 if s < 0 else 2.1
            # square lip: flatter sides near the front
            if R.lip == "square" and t > 0.8:
                e += (t - 0.8) * 6.0
            x = w * math.copysign(abs(c) ** (2 / e), c)
            u = (top if s >= 0 else bot) * math.copysign(abs(s) ** (2 / e), s)
            if s >= 0:   # the top of the face narrower than the cheeks
                x *= 1.0 - 0.25 * s * s
            ring.append(bm.verts.new(H.at(t, x, u)))
        loops.append(ring)
    _skin_rings(bm, loops)
    return bm


def head_parts(b, R, H, col, skin):
    b.add(head_loft(R, H), lambda co, n: _muzzle_col(R, H, co, col, skin))
    if R.dome:
        t, r, hgt = R.dome
        top = _profile(R, t)[1]
        c = H.at(t, 0, top + hgt - r * 0.8)
        b.add(nh.ellipsoid(tuple(c), (r * 0.9, r * 1.5, r * 0.8)), col)          # the dome, long along the skull
        b.add(nh.ellipsoid(tuple(c.lerp(H.at(t + 0.25, 0, top * 0.9), 0.6)), (r * 0.7, r * 1.3, r * 0.55)), col)  # blending forward
    if R.lip == "pointed":   # black rhino style hooked prehensile lip
        p = H.at(1.0, 0, _profile(R, 1.0)[1] * 0.2)
        b.add(nh.ellipsoid(tuple(p + H.F * 0.01), (0.03, 0.03, 0.035)), skin)
    # ears: funnels standing up and out at the back of the skull
    el, er, et = R.ears
    w, top, _bot = _profile(R, et)
    for sx in (-1, 1):
        base = H.at(et, sx * w * 0.55, top * 0.75)
        d = (Vector((sx * R.ear_out, 0.15, 0)) + H.U * 1.0).normalized()
        tip = base + d * el
        b.add(nh.tube([tuple(base - d * er), tuple(base + d * el * 0.45), tuple(tip)],
                      [er, er * 0.95, er * 0.25], sides=10, scale_xy=(1.0, 0.7)), col)


def _profile(R, t):
    keys = sorted(R.head, key=lambda k: k[0])
    return tuple(_catmull(keys, t, k) for k in (1, 2, 3))


def _muzzle_col(R, H, co, col, skin):
    t = (Vector(co) - H.hb).dot(H.F) / R.head_len
    return nh.lerp(col, skin, nh.smoothstep(0.78, 0.95, t))


def nostrils_and_mouth(mb, R, H, surf, col):
    """Crisp nostrils (dark slits on the sides of the muzzle tip) and the line of the mouth."""
    w, top, bot = _profile(R, 0.93)
    dark = tuple(c * 0.25 for c in col)
    for sx in (-1, 1):
        o = H.at(0.93, 0, top * 0.25)
        p, n = surf.hit(o, Vector((sx * 0.8, 0, 0)) + H.F * 0.6)
        mb.add(nh.ellipsoid(tuple(p - n * 0.006), (0.012, 0.02, 0.008),
                            rotation=None), dark)
    # mouth: a dark crease from the lip corner back toward the cheek, just under the axis
    pts = []
    for i in range(7):
        t = 0.99 - i * 0.045
        w, top, bot = _profile(R, t)
        pts.append(t)
    for sx in (-1, 1):
        prev = None
        for t in pts:
            w, top, bot = _profile(R, t)
            o = H.at(t, 0, -bot * 0.35)
            p, n = surf.hit(o, (sx, 0, 0))
            if prev is not None:
                mb.add(nh.tube([tuple(prev), tuple(p - n * 0.002)], [0.0045, 0.0045], sides=6), dark)
            prev = p - n * 0.002


# ---------------------------------------------------------------- legs

def legs(b, R, col, foot_col):
    yf, yh = R.leg_y
    x = R.leg_x
    ru, rl, rf = R.leg_r
    keys = sorted(R.body, key=lambda k: k[0])
    for side, (y, front) in ((-1, (yf, True)), (1, (yf, True)), (-1, (yh, False)), (1, (yh, False))):
        stride = R.stride * (1 if (side < 0) == front else -1)
        zb = _catmull(keys, y, 1)
        zt = _catmull(keys, y, 2)
        top = Vector((side * x * 0.6, y, zb + (zt - zb) * 0.32))   # buried in the body: no edge on the flank
        foot = Vector((side * x, y + stride, 0.0))
        if front:
            elbow = Vector((side * x * 1.02, y + ru * 0.5, zb * 0.92))
            wrist = Vector((side * x, y + stride * 0.6, zb * R.wrist_z + rf * 0.8))
            pts = [top, elbow, elbow.lerp(wrist, 0.5), wrist, foot + Vector((0, -rf * 0.15, rf * 0.55))]
            rad = [ru * 1.1, ru * 0.95, rl * 1.05, rl * 0.92, rl * 1.0]
            # forearm muscle swelling just below the elbow
            b.add(nh.ellipsoid(tuple(elbow.lerp(wrist, 0.25) + Vector((0, -rl * 0.15, 0))),
                               (rl * 1.25, rl * 1.3, (elbow - wrist).length * 0.38)), col)
        else:
            stifle = Vector((side * x * 1.03, y - ru * 0.6, zb * 1.0))
            hock = Vector((side * x, y + stride * 0.6 + rl * 0.9, zb * R.wrist_z + rf * 1.4))
            pts = [top, stifle, stifle.lerp(hock, 0.5) + Vector((0, rl * 0.3, 0)), hock,
                   foot + Vector((0, -rf * 0.15, rf * 0.55))]
            rad = [ru * 1.2, ru * 1.0, rl * 1.1, rl * 0.85, rl * 0.98]
            b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.35) + Vector((0, rl * 0.25, 0))),
                               (rl * 1.25, rl * 1.4, (stifle - hock).length * 0.42)), col)   # gaskin
            b.add(nh.ellipsoid(tuple(hock + Vector((0, rl * 0.45, 0))), (rl * 0.7, rl * 0.6, rl * 0.8)), col)  # point of hock
        b.add(nh.tube([tuple(p) for p in pts], rad, sides=14), col)
        # the foot: a broad pad, wider than the leg, flat on the ground
        fc = foot + Vector((0, -rf * 0.2, rf * 0.38))
        b.add(nh.ellipsoid(tuple(fc), (rf * 0.98, rf * 1.0, rf * 0.36)), foot_col)
        R._feet.append((foot, rf))


def nails(mb, R):
    """Three blunt hoof-nails round the front of each foot."""
    for foot, rf in R._feet:
        for a in (-0.75, 0.0, 0.75):
            d = Vector((math.sin(a), -math.cos(a), 0))
            c = foot + d * rf * 0.9 + Vector((0, -rf * 0.15, rf * 0.22))
            mb.add(nh.ellipsoid(tuple(c), (rf * (0.42 if a == 0 else 0.36), rf * 0.3, rf * 0.26),
                                rotation=None), NAIL, alpha=nh.HORN_ALPHA)


# ---------------------------------------------------------------- horns

def horn(mb, R, H, surf, hn):
    """A horn lofted along a curve in the mid plane, its cross-section an ellipse: base (fore-aft)
    by width (sideways); width < base gives the woolly rhino's sideways-flattened blade."""
    o = H.at(hn["t"], 0, hn.get("u", 0.0))
    p, n = surf.near(o)
    root = p - n * hn["base"] * 0.6
    d = Vector((0, hn["dir"][0], hn["dir"][1])).normalized()
    bend = Vector((0, hn.get("bend", (0, 0))[0], hn.get("bend", (0, 0))[1]))
    steps = 14
    seg = hn["len"] / steps
    bm = bmesh.new()
    loops = []
    pos = root.copy()
    sides = 16
    for i in range(steps + 1):
        t = i / steps
        k = (1 - t) ** hn.get("taper", 1.0)
        bd = max(hn["base"] * k, 0.003)
        wd = max(hn["width"] * k, 0.003)
        side = Vector((1, 0, 0))
        fwd = d.cross(side).normalized()
        ring = []
        for j in range(sides):
            a = j / sides * math.tau
            ring.append(bm.verts.new(pos + side * (math.cos(a) * wd) + fwd * (math.sin(a) * bd)))
        loops.append(ring)
        d = (d + bend * seg).normalized()
        pos = pos + d * seg
    _skin_rings(bm, loops)
    base = nh.contrast(hn.get("color", R.horn_col), R.coat)
    tip = hn.get("tip_color", R.horn_tip)
    mb.add(bm, nh.horn_gradient(root, pos, base, tip), alpha=nh.HORN_ALPHA)


# ---------------------------------------------------------------- folds

def cut_folds(fused, R, H):
    """Folds cut into the fused skin. Each fold: dict(kind="body", a=(y, z), b=(y, z), w, depth,
    lip) - a line in side view (both flanks, over the back where it reaches it), the groove
    sharp at the bottom with an overhanging lip of skin on its front side (-y). kind="ring":
    dict(kind="ring", c=(x?, y, z) centre on a leg, r, z, w, depth) - a horizontal crease round
    a leg. kind="neck": dict(kind="neck", t, w, depth, lip) - round the neck at head-frame-ish
    position given as y. Returns {vert: groove weight} for darkening."""
    weight = {}
    keys = sorted(R.body, key=lambda k: k[0])

    def belly(y):
        return _catmull(keys, y, 1)
    fused.normal_update()
    moves = []
    for v in fused.verts:
        co, n = v.co, v.normal
        disp, g = 0.0, 0.0
        for f in R.folds:
            kind = f.get("kind", "body")
            if kind == "body":
                a, b = Vector(f["a"]), Vector(f["b"])
                pt = Vector((co.y, co.z))
                ab = b - a
                t = (pt - a).dot(ab) / ab.length_squared
                if t < -0.15 or t > 1.15:
                    continue
                fade = nh.smoothstep(-0.15, 0.1, t) * (1 - nh.smoothstep(0.9, 1.15, t))
                nrm = Vector((-ab.y, ab.x)).normalized()       # points toward -y (front) for an upward line
                if nrm.x > 0:
                    nrm = -nrm
                dist = (pt - a).dot(nrm)                         # > 0 in front of the line
                if "xmin" in f and abs(co.x) < f["xmin"]:
                    continue
                # fade out at the belly line so the groove doesn't notch the tops of the legs
                fade *= nh.smoothstep(belly(co.y) - 0.02, belly(co.y) + 0.10, co.z)
                if fade <= 0.0:
                    continue
            elif kind == "ring":
                c = Vector(f["c"])
                if Vector((co.x - c.x, co.y - c.y)).length > f["r"] or abs(co.z - f["z"]) > f["w"] * 4:
                    continue
                fade = 1.0
                dist = co.z - f["z"]                             # > 0 above: the lip hangs from above
            else:
                continue
            w = f["w"]
            groove = math.exp(-(dist / (w * 0.45)) ** 2)
            lip = math.exp(-((dist - w * 0.9) / (w * 0.8)) ** 2) * f.get("lip", 0.6)
            disp += fade * (-groove * f["depth"] + lip * f["depth"] * 0.8)
            g = max(g, fade * groove)
        if disp:
            moves.append((v, n * disp))
        if g > 0.02:
            weight[v] = g
    for v, m in moves:
        v.co += m
    fused.normal_update()
    return weight


def coat(fused, R, z_min=0.12):
    """Shaggy coat: clumped locks pushed out and down, a fringe hanging under the belly and
    throat, longer hair on the withers. z_min (absolute model z) excludes the bare lower legs from
    the growth - tuned for the standing pose; REST callers lower it (rest_spec() drops the whole
    body, legs included, so the standing z_min would otherwise shave the now-low torso bald)."""
    if R.shag <= 0 and R.fringe <= 0:
        return
    keys = sorted(R.body, key=lambda k: k[0])
    for v in fused.verts:
        co, n = v.co, v.normal
        if co.z < z_min:
            continue
        clump = max(0.0, noise.noise(Vector((co.x * 24, co.y * 24, co.z * 7))))
        a = R.shag * (0.5 + 0.5 * noise.noise(co * 8.0)) * clump
        near_leg = any(Vector((co.x - sx * R.leg_x, co.y - ly)).length < R.leg_r[0] * 1.6
                       for sx in (-1, 1) for ly in R.leg_y)
        if R.fringe > 0 and n.z < -0.2 and co.z > 0.25 and not near_leg:
            zb = _catmull(keys, co.y, 1)
            if co.z < zb + 0.12:     # under the belly / throat, not inside the legs
                hang = R.fringe * (0.4 + 0.6 * max(0.0, noise.noise(Vector((co.x * 40, co.y * 40, 0.3)))))
                v.co.z -= hang * min(1.0, -n.z * 1.5)
        if R.hump_hair > 0 and n.z > 0.3:
            a += R.hump_hair * max(0.0, noise.noise(Vector((co.x * 30, co.y * 18, co.z * 5)))) * n.z
        v.co += n * a + Vector((0, 0, -a * 0.5))
    fused.normal_update()


def tail(b, R, col, rest=False):
    keys = sorted(R.body, key=lambda k: k[0])
    y1 = keys[-1][0]
    zb, zt = _catmull(keys, y1 - 0.08, 1), _catmull(keys, y1 - 0.08, 2)
    root = Vector((0, y1 - 0.06, zb + (zt - zb) * 0.72))
    pts = [root, root + Vector((0, 0.07, -0.05)), root + Vector((0, 0.10, -R.tail_len * 0.6)),
           root + Vector((0, 0.10, -R.tail_len))]
    if rest:   # REST: the lowered rump leaves no headroom for the standing droop above - clamp to
        floor = 0.02   # a small floor so the tail rests along the ground instead of clipping through it
        for p in pts[1:]:
            p.z = max(p.z, floor)
    b.add(nh.tube([tuple(p) for p in pts], [0.035, 0.028, 0.018, 0.012], sides=8), col)
    e = pts[-1]
    b.add(nh.ellipsoid(tuple(e + Vector((0, 0, 0.02))), (0.018, 0.016, 0.045)), R.dark)


# ---------------------------------------------------------------- build

def spec_of(R):
    """The nh_neo_quad.Spec the shared details (eyes) and shading read."""
    return q.Spec(name=R.name, head_len=R.head_len, head_r=(0.1, R.head_len), eye_t=R.eye_t,
                  eye_u=R.eye_u / R.head_len, eye_r=R.eye_r, coat=R.coat, dark=R.dark, pale=R.pale,
                  countershade=R.countershade, skin=R.muzzle, voxel=R.voxel)


def build(R):
    """--rest (R.rest): no known species calls this build() directly (they all bypass it with
    their own sculpted-face build(), same situation as diprotodon_optatum.py for nh_neo_quad.build()
    - see each rhino script's own hand-ported rest branch for the real REST exports), but this
    generic path is kept in step with them for any future rhino built straight off this module.
    Folds/creases (cut_folds) and the woolly coat (coat()) are skipped for REST: both are tuned to
    absolute z heights of the standing pose (fold lines, the shag height cutoff) and would land on
    the wrong part of the lowered body; the legs and tail already read R.rest instead."""
    R._feet = []
    s = spec_of(R)
    RB = rest_spec(R) if R.rest else R
    RB._feet = R._feet   # dataclasses.replace() only copies declared fields, not this ad-hoc list
    H = Frame(RB, s)
    b = nh.MeshBuilder()
    col = R.coat
    skin = R.muzzle or R.coat
    b.add(body_loft(RB), col)
    if R.rest:
        legs_rest(b, RB, col, nh.lerp(R.coat, R.dark, 0.4))
    else:
        legs(b, RB, col, nh.lerp(R.coat, R.dark, 0.4))
    head_parts(b, RB, H, col, skin)
    tail(b, RB, col, rest=R.rest)
    fused = b.fuse(voxel=R.voxel, smooth=6, smooth_factor=0.5, max_tris=R.max_tris)
    fused.normal_update()
    grooves = {}
    if not R.rest:
        grooves = cut_folds(fused, RB, H)
        coat(fused, RB)
    cl = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            c = l[cl]
            nc = q.shade(s, l.vert.co, l.vert.normal, (c[0], c[1], c[2]))
            g = grooves.get(l.vert, 0.0)
            if g:
                nc = nh.lerp(nc, tuple(x * 0.45 for x in nc), g * R.fold_dark)
            l[cl] = (nc[0], nc[1], nc[2], 1.0)
    surf = q.Surface(fused)
    belly, _n = surf.hit((0, 0.0, 0.0), (0, 0, 1))
    mb = nh.MeshBuilder()
    mb.add(fused)
    q.details(mb, H, surf)          # eyes (shared code); the spec has no horns / tusks
    for hn in R.horns:
        horn(mb, R, H, surf, hn)
    nails(mb, R)
    nostrils_and_mouth(mb, R, H, surf, skin)
    obj = mb.to_object(R.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{R.name}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}, "
          f"length {obj.dimensions.y:.3f}")
    return obj


def main(R, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10))):
    nh.run(lambda: build(R), R.name, ground=ground, views=views)
