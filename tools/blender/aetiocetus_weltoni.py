"""
Procedural Aetiocetus weltoni (late Oligocene, ~26-24 Ma, Yaquina Formation, Oregon) for map
colonies. A ~3 m "toothed baleen whale": it kept a full row of teeth (11 upper / 12 lower per
side) while the palate already carried the blood-vessel foramina that feed baleen in living
mysticetes. A slender, dolphin-sized body; a broad-based, flat, triangular rostrum (no beak
crease and no melon), the eyes at the rostrum base just above the mouth corner, paired
blowholes set about two-thirds of the way back along the rostrum, short paddle flippers,
flukes and a small dorsal fin (soft parts inferred from living mysticetes).

This script also holds the shared archaic-mysticete loft (MystiSpec + build) that the other
Paleogene toothed mysticetes in tools/blender/ reuse (mystacodon_selenensis, janjucetus_hunderi,
mammalodon_colliveri, llanocetus_denticrenatus, coronodon_havensteini) and cetotherium_rathkii.
It replaced the generic nh_cet_gap tube (a round tube with a comb of sticks for baleen).

The body is lofted from per-species half-width / half-height / centre-line tables along Y
(snout tip at -1, fluke tips near +1, faces -Y) with near-elliptical sections, a flatter top on
the rostrum, a sunk mouth line along a per-species gape curve and the lower lip flaring a little
below it. Fin slabs (flippers, flukes, dorsal) are fused into it; the face is sculpted (brow
swelling over the eye, blowhole rims, mouth groove, a faint neck dip) and repainted
analytically (countershading, mottling, dark lip line). Crisp eyes, blowhole slits and teeth
(conical, or flattened multi-cusped blades) are added on top.

Usage:
  blender --background --python tools/blender/aetiocetus_weltoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AetiocetusWeltoni.fbx
"""

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import delphinus_delphis as dd  # noqa: E402  (PCHIP interpolation, loft, fin slab, curve, decimate helpers)

Y_TIP = -1.0
TOOTH = (0.90, 0.87, 0.78)
EYE = (0.02, 0.02, 0.025)
BLOW = (0.04, 0.04, 0.05)


@dataclass
class MystiSpec:
    name: str
    # body tables: (y, value); y runs -1 (snout tip) .. y_ped (end of the tail stock)
    half_w: list
    half_ht: list
    half_hb: list
    center_z: list
    y_ped: float = 0.80
    head_y: float = -0.56        # back of the skull (the head's flat top and face sculpt fade out here)
    flat_top: float = 0.9        # extra superellipse exponent on the rostrum top (flatter, broader)
    flat_bot: float = 0.3
    gape: list = field(default_factory=lambda: [(-1.0, -0.15), (-0.9, -0.28), (-0.8, -0.32), (-0.74, -0.25)])
    corner_y: float = -0.74      # mouth corner
    groove: float = 0.16         # depth of the sunk mouth line (share of the half width)
    lip_flare: float = 0.05      # lower lip bowing out below the gape
    rostrum_narrow: float = 0.0  # upper jaw narrower than the lower lips above the gape (right whales: ~0.5)
    gape_soft: float = 0.06      # width of the mouth-line groove in rel_z units
    eye: tuple = (-0.71, 0.0, 0.013)   # (y, rel_z, radius)
    eye_col: tuple = (0.16, 0.10, 0.06)
    brow: float = 0.004          # swelling over/around the eye
    blow: tuple = (-0.80, 0.014, 0.016)  # (y, half separation, slit length)
    neck_dip: float = 0.0        # faint dip behind the skull
    # teeth: list of dicts {n, y0, y1, len, shape: cone|blade, cusps, lower: bool, rake, width}
    teeth: list = field(default_factory=list)
    flipper: dict = field(default_factory=lambda: dict(y0=-0.56, y1=-0.47, tip=(-0.53, 0.20), droop=34, sweep=0.9,
                                                       lead=0.14, trail=0.10, thick=0.04, root=0.72))
    fluke: dict = field(default_factory=lambda: dict(span=0.24, y0=0.70, tip_y=0.95, back_y=0.93, sweep=-0.09,
                                                     trail=-0.05, thick=0.045))
    dorsal: dict = None          # dict(y0, y1, h, apex_y, hook) or None
    back: tuple = (0.27, 0.29, 0.33)
    flank: tuple = (0.46, 0.48, 0.52)
    belly: tuple = (0.80, 0.80, 0.78)
    fin_top: tuple = None
    lip: tuple = (0.13, 0.13, 0.15)
    mottle: float = 0.25
    cape: float = 0.05           # rel_z of the back/flank boundary
    belly_line: float = -0.45    # rel_z of the flank/belly boundary
    voxel: float = 0.0085
    protect_head: float = 1.0    # 0..1: how much the decimation spares the head
    max_tris: int = 12000
    rings: int = 170
    sides: int = 56
    extra_parts: object = None   # f(spec, parts) -> add more shells before fusing
    extra_sculpt: object = None  # f(spec, v, p, n, r) -> extra offset along the normal
    extra_paint: object = None   # f(spec, p, n, col, r) -> col
    extra_details: object = None  # f(spec, mb, tree)


class Body:
    """The body tables of one spec as functions of y."""

    def __init__(self, s):
        self.s = s

    def w(self, y): return dd._interp(self.s.half_w, y)
    def ht(self, y): return dd._interp(self.s.half_ht, y)
    def hb(self, y): return dd._interp(self.s.half_hb, y)
    def zc(self, y): return dd._interp(self.s.center_z, y)
    def gape(self, y): return dd._interp(self.s.gape, y)

    def rel_z(self, p):
        y = max(min(p.y, self.s.y_ped), Y_TIP)
        d = p.z - self.zc(y)
        return d / max(self.ht(y) if d >= 0 else self.hb(y), 1e-3)

    def outside(self, p):
        y = max(min(p.y, self.s.y_ped), Y_TIP)
        hz = self.ht(y) if p.z >= self.zc(y) else self.hb(y)
        r = math.sqrt((p.x / max(self.w(y), 1e-3)) ** 2 + ((p.z - self.zc(y)) / max(hz, 1e-3)) ** 2)
        return max(0.0, r - 1.0) * min(self.w(y), hz)

    def section(self, y, a):
        s = self.s
        c, sn = math.cos(a), math.sin(a)
        f = nh.smoothstep(s.head_y, s.head_y - 0.08, y)
        n = 2.1 + (s.flat_top * max(sn, 0.0) + s.flat_bot * max(-sn, 0.0)) * f
        x = self.w(y) * math.copysign(abs(c) ** (2.0 / n), c)
        hz = self.ht(y) if sn >= 0 else self.hb(y)
        r = math.copysign(abs(sn) ** (2.0 / n), sn)
        z = self.zc(y) + hz * r
        if y < s.corner_y + 0.03:
            g = self.gape(min(y, s.corner_y))
            fade = nh.smoothstep(s.corner_y + 0.03, s.corner_y - 0.005, y) * nh.smoothstep(Y_TIP + 0.003, Y_TIP + 0.03, y)
            below = r - g
            x *= 1.0 - s.groove * fade * math.exp(-(below / s.gape_soft) ** 2)
            if s.rostrum_narrow:
                x *= 1.0 - s.rostrum_narrow * fade * nh.smoothstep(0.0, 0.18, below)
            if below < 0.0:
                x *= 1.0 + s.lip_flare * fade * nh.smoothstep(0.0, -0.1, below) * nh.smoothstep(-0.85, -0.3, below)
            else:
                x *= 1.0 - 0.03 * fade * (1.0 - nh.smoothstep(0.0, 0.35, below))
        return Vector((x, y, z))


# ---------------------------------------------------------------- fins

def flipper(s, B, sign):
    f = s.flipper
    droop, sweep = math.radians(f["droop"]), f["sweep"]

    def frame(u, v):
        x = sign * (B.w(u) * f["root"] + v * math.cos(droop))
        z = B.zc(u) - B.hb(u) * 0.5 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    a, b, tip = (f["y0"], 0.0), (f["y1"], 0.0), f["tip"]
    t2 = (tip[0] + 0.012, tip[1] - 0.004)
    pts = [a] + dd.curve(a, tip, f["lead"], 10) + [(tip[0] + 0.006, tip[1] + 0.003)] + dd.curve(t2, b, f["trail"], 9) + [b]
    L = max(tip[1], 1e-3)
    th = [f["thick"] * (1.0 - 0.6 * min(1.0, v / L)) for _u, v in pts]
    return dd.fin_slab(pts, th, frame)


def flukes(s, B):
    f = s.fluke
    sp, y0 = f["span"], f["y0"]
    half = [(0.0, y0), (0.035, y0 + 0.035)] + dd.curve((0.035, y0 + 0.035), (sp, f["tip_y"]), f["sweep"], 11) \
        + [(sp + 0.006, f["tip_y"] + 0.012), (sp - 0.002, f["tip_y"] + 0.02)] \
        + dd.curve((sp - 0.01, f["tip_y"] + 0.022), (0.025, f["back_y"]), f["trail"], 10) + [(0.025, f["back_y"]), (0.0, f["back_y"] - 0.018)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [f["thick"] * (1.0 - 0.65 * min(1.0, abs(x) / sp)) for x, _y in pts]
    zp = B.zc(s.y_ped)
    return dd.fin_slab(pts, th, lambda u, v: (Vector((u, v, zp)), Vector((0.0, 0.0, 1.0))))


def dorsal(s, B):
    d = s.dorsal
    base_z = lambda y: B.zc(y) + B.ht(y) - 0.02  # noqa: E731
    front, back = (d["y0"], base_z(d["y0"])), (d["y1"], base_z(d["y1"]))
    top = base_z(d["apex_y"]) + 0.02 + d["h"]
    apex = (d["apex_y"], top)
    notch = (d["y1"] - 0.03, base_z(d["y1"] - 0.03) + d["h"] * 0.25)
    pts = [front] + dd.curve(front, apex, 0.10, 9) + [(apex[0] + 0.008, top - 0.004)] \
        + dd.curve((apex[0] + 0.006, top - 0.01), notch, -d.get("hook", 0.12), 7) + [notch, back]
    pts += dd.curve(back, front, 0.0, 4)[1:]
    th = [0.032 * (1.0 - 0.6 * min(1.0, max(0.0, (v - base_z(u)) / max(d["h"], 1e-3)))) for u, v in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))))


# ---------------------------------------------------------------- surface

def sculpt(s, B, bm):
    bm.normal_update()
    ey, erz, er = s.eye
    ez = B.zc(ey) + erz * (B.ht(ey) if erz >= 0 else B.hb(ey))
    by, bsep, blen = s.blow
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        d = noise.noise(p * 34.0) * 0.0006
        y = max(min(p.y, s.y_ped), Y_TIP)
        r = B.rel_z(p)
        out = B.outside(p)
        if out < 0.01:
            # brow and cheek swelling round the eye (the orbit rim of the skull)
            de = math.hypot((p.y - ey) / (er * 3.2), (p.z - ez - er * 0.4) / (er * 2.4))
            d += s.brow * (1.0 - nh.smoothstep(0.35, 1.0, de)) * nh.smoothstep(0.01, 0.04, abs(p.x))
            dl = math.hypot((p.y - ey) / (er * 1.45), (p.z - ez) / (er * 1.05))
            d += 0.35 * er * math.exp(-((dl - 1.05) / 0.28) ** 2) * nh.smoothstep(0.01, 0.04, abs(p.x))
            # raised rims round the blowholes
            for sx in (-1, 1):
                db = math.hypot((p.x - sx * bsep) / (blen * 0.55), (p.y - by) / (blen * 1.1))
                d += 0.003 * math.exp(-((db - 0.75) / 0.3) ** 2) * (r > 0.5)
            # mouth line: a sunk groove along the gape to the corner
            if p.y < s.corner_y + 0.006:
                gd = abs(r - B.gape(p.y)) * max(B.hb(y), 1e-3)
                d -= 0.003 * (1.0 - nh.smoothstep(0.001, 0.005, gd)) * nh.smoothstep(-0.99, -0.96, p.y) \
                    * nh.smoothstep(s.corner_y + 0.006, s.corner_y - 0.006, p.y)
            if s.neck_dip and r > 0.2:
                d -= s.neck_dip * math.exp(-((p.y - (s.head_y + 0.03)) / 0.05) ** 2)
        if s.extra_sculpt:
            d += s.extra_sculpt(s, B, v, p, n, r)
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def paint(s, B):
    fin_top = s.fin_top or s.back

    def col(p, n):
        y = p.y
        yc = max(min(y, s.y_ped), Y_TIP)
        mott = noise.noise(p * 26.0)
        if y > s.y_ped + 0.02 or B.outside(p) > 0.008:
            c = nh.lerp(fin_top, nh.lerp(s.flank, s.belly, 0.5), nh.smoothstep(0.0, -0.6, n.z) * (y < s.y_ped))
            return nh.lerp(c, s.back, 0.15 * nh.smoothstep(0.2, 0.6, mott))
        r = B.rel_z(p)
        wob = noise.noise(Vector((y * 5.0, 1.3, p.x * 2))) * 0.08
        c = nh.lerp(s.belly, s.flank, nh.smoothstep(s.belly_line - 0.12, s.belly_line + 0.12, r + wob))
        c = nh.lerp(c, s.back, nh.smoothstep(s.cape - 0.25, s.cape + 0.2, r + wob))
        c = nh.lerp(c, nh.lerp(c, s.back, 0.5), s.mottle * nh.smoothstep(0.25, 0.55, mott) * (r > s.belly_line))
        c = nh.lerp(c, nh.lerp(c, s.belly, 0.35), s.mottle * 0.6 * nh.smoothstep(0.3, 0.6, noise.noise(p * 61.0 + Vector((2, 7, 1)))))
        ey, erz, er = s.eye
        ez = B.zc(ey) + erz * (B.ht(ey) if erz >= 0 else B.hb(ey))
        de = math.hypot((p.y - ey) / (er * 2.2), (p.z - ez) / (er * 1.6))
        c = nh.lerp(c, s.lip, 0.7 * (1.0 - nh.smoothstep(0.6, 1.0, de)))
        if y < s.corner_y + 0.004:   # dark lip line
            g = B.gape(y)
            c = nh.lerp(c, s.lip, (1.0 - nh.smoothstep(0.03, 0.09, abs(r - g))) * nh.smoothstep(-0.99, -0.97, y))
        if s.extra_paint:
            c = s.extra_paint(s, B, p, n, c, r)
        return c
    return col


def tooth_shell(root, down, side, fwd, L, wdt, shape, cusps):
    """One tooth from its root point: a curved cone, or a flattened blade with `cusps` points."""
    if shape == "cone":
        mid = root + down * L * 0.55 + fwd * L * 0.08
        tip = root + down * L + fwd * L * 0.2 + side * L * 0.05
        return nh.tube([tuple(root - down * L * 0.15), tuple(mid), tuple(tip)], [wdt, wdt * 0.7, 0.0], sides=7)
    # blade: a triangular crown, the main cusp in the middle and smaller accessory cusps down both edges,
    # outline in (along, down) units from the root
    k = max(1, cusps)
    prof = lambda u: L * (1.0 - 0.6 * abs(u) / wdt)  # noqa: E731
    outline = [(-wdt * 0.75, -0.2 * L), (-wdt, 0.25 * L)]
    for i in range(k):
        u_peak = -wdt + 2 * wdt * (i + 0.5) / k
        if i > 0:
            u_val = -wdt + 2 * wdt * i / k
            outline.append((u_val, prof(u_val) * 0.78))
        outline.append((u_peak, prof(u_peak)))
    outline += [(wdt, 0.25 * L), (wdt * 0.75, -0.2 * L)]
    th = [wdt * 0.42 * (1.0 - 0.5 * max(0.0, v) / L) for _u, v in outline]
    return dd.fin_slab(outline, th, lambda u, v: (root + fwd * u + down * v, side))


def whale_eye(mb, at, out, r, iris):
    """A whale's small almond eye, sunk in the head: only a slim glossy lens shows, the lids and
    the orbit swelling come from the sculpt, the dark ring round it from the paint."""
    out = Vector(out).normalized()
    c = at - out * r * 0.5
    mb.add(nh.ellipsoid(tuple(c), (r * 0.85, r * 1.35, r * 0.8), subdivisions=3), iris)
    mb.add(nh.ellipsoid(tuple(c + out * r * 0.42 + Vector((0, -r * 0.05, 0))), (r * 0.45, r * 0.55, r * 0.5), subdivisions=2),
           (0.01, 0.01, 0.012))
    mb.add(nh.ellipsoid(tuple(c + out * r * 0.62 + Vector((0, -r * 0.3, r * 0.3))), (r * 0.14, r * 0.14, r * 0.14), subdivisions=1),
           (0.85, 0.87, 0.88))


def details(s, B, mb, tree):
    ey, erz, er = s.eye
    for sx in (-1, 1):
        z = B.zc(ey) + erz * (B.ht(ey) if erz >= 0 else B.hb(ey))
        out = Vector((sx, -0.12, 0.08)).normalized()
        at = Vector((sx * B.w(ey) * 1.3, ey, z))
        hit = tree.ray_cast(at + out * 0.05, -out, 0.5)
        if hit[0] is not None:
            at = hit[0]
        whale_eye(mb, at, out, er, s.eye_col)
    by, bsep, blen = s.blow
    for sx in (-1, 1):
        at = Vector((sx * bsep, by, B.zc(by) + B.ht(by) * 1.5))
        hit = tree.ray_cast(at, Vector((0, 0, -1)), 1.0)
        if hit[0] is not None:
            from mathutils import Matrix
            rot = Matrix.Rotation(math.radians(-sx * 14), 3, "Z")   # the slits converge forward, in a shallow V
            mb.add(nh.ellipsoid(tuple(hit[0] + Vector((0, 0, -0.0012))), (blen * 0.16, blen * 0.55, 0.0025),
                                subdivisions=2, rotation=rot), BLOW)
    for row in s.teeth:
        lower = row.get("lower", False)
        n = row["n"]
        for i in range(n):
            t = i / max(1, n - 1)
            y = row["y0"] + (row["y1"] - row["y0"]) * t
            L = row["len"] * (row.get("taper", (1.0, 1.0))[0] * (1 - t) + row.get("taper", (1.0, 1.0))[1] * t)
            g = B.gape(min(y, s.corner_y))
            for sx in (-1, 1):
                zz = B.zc(y) + (g + (0.04 if not lower else -0.05)) * (B.ht(y) if g >= 0 else B.hb(y))
                at = Vector((sx * B.w(y) * 1.5, y, zz))
                hit = tree.ray_cast(at, Vector((-sx, 0, 0)), 1.0)
                if hit[0] is None:
                    continue
                root = hit[0] - Vector((sx * row.get("sink", 0.25) * L, 0, 0))
                down = Vector((sx * row.get("splay", 0.25), row.get("rake", 0.15) * (1 if not lower else -1), -1.0 if not lower else 1.0)).normalized()
                fwd = Vector((0, -1, 0))
                side = Vector((sx, 0, 0))
                mb.add(tooth_shell(root, down, side, fwd, L, row.get("width", L * 0.22), row.get("shape", "cone"),
                                   row.get("cusps", 1)), TOOTH)
    if s.extra_details:
        s.extra_details(s, B, mb, tree)


def build(s):
    B = Body(s)
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(dd.loft(Y_TIP, s.y_ped + 0.02, s.rings, s.sides, B.section), grey)
    parts.add(flukes(s, B), grey)
    for sg in (-1, 1):
        parts.add(flipper(s, B, sg), grey)
    if s.dorsal:
        parts.add(dorsal(s, B), grey)
    if s.extra_parts:
        s.extra_parts(s, B, parts)
    fused = parts.fuse(voxel=s.voxel, smooth=6, smooth_factor=0.5)
    sculpt(s, B, fused)
    fused = dd.d_decimate(fused, s.max_tris, lambda co: s.protect_head * nh.smoothstep(s.head_y + 0.06, s.head_y - 0.04, co.y))
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused.copy(), paint(s, B))
    details(s, B, mb, tree)
    fused.free()
    obj = mb.to_object(s.name, roughness=0.4)
    vs = obj.data.vertices   # pivot at the body centre
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    obj.data.update()
    return obj


def main(s):
    nh.run(lambda: build(s), s.name, background=(0.05, 0.18, 0.24), views=((35, 25), (-90, 4), (180, -40)))


# ---------------------------------------------------------------- Aetiocetus weltoni

SPEC = MystiSpec(
    name="AetiocetusWeltoni",
    # stocky, dolphin-sized (Tamura restoration; depth ~0.18 TL, width ~0.15 TL); skull ~0.21 TL with the
    # rostrum ~0.65 of it, triangular from above, its base ~0.33 and the skull ~0.47 as wide as the skull is long
    half_w=[(-1.0, 0.016), (-0.985, 0.032), (-0.95, 0.045), (-0.88, 0.058), (-0.80, 0.070), (-0.72, 0.086),
            (-0.64, 0.100), (-0.56, 0.112), (-0.45, 0.130), (-0.30, 0.146), (-0.10, 0.150), (0.10, 0.138),
            (0.30, 0.106), (0.45, 0.074), (0.60, 0.044), (0.72, 0.028), (0.80, 0.022)],
    half_ht=[(-1.0, 0.011), (-0.985, 0.021), (-0.95, 0.030), (-0.88, 0.042), (-0.80, 0.054), (-0.72, 0.068),
             (-0.64, 0.086), (-0.56, 0.102), (-0.45, 0.124), (-0.30, 0.150), (-0.10, 0.160), (0.10, 0.150),
             (0.30, 0.120), (0.45, 0.090), (0.60, 0.062), (0.72, 0.044), (0.80, 0.030)],
    half_hb=[(-1.0, 0.013), (-0.985, 0.025), (-0.95, 0.036), (-0.88, 0.050), (-0.80, 0.064), (-0.72, 0.078),
             (-0.64, 0.096), (-0.56, 0.114), (-0.45, 0.140), (-0.30, 0.168), (-0.10, 0.170), (0.10, 0.150),
             (0.30, 0.112), (0.45, 0.078), (0.60, 0.050), (0.72, 0.036), (0.80, 0.026)],
    center_z=[(-1.0, -0.030), (-0.88, -0.026), (-0.72, -0.018), (-0.5, -0.006), (-0.2, 0.0), (0.8, 0.0)],
    head_y=-0.58,
    gape=[(-1.0, -0.12), (-0.95, -0.22), (-0.86, -0.27), (-0.78, -0.28), (-0.74, -0.22)],
    corner_y=-0.74,
    eye=(-0.715, 0.02, 0.0125),
    blow=(-0.79, 0.010, 0.024),
    neck_dip=0.003,
    teeth=[dict(n=10, y0=-0.975, y1=-0.765, len=0.017, taper=(1.3, 0.7), shape="cone", splay=0.08, rake=0.2, sink=0.15),
           dict(n=11, y0=-0.968, y1=-0.77, len=0.014, taper=(1.25, 0.7), shape="cone", splay=0.08, rake=0.2, sink=0.15,
                lower=True)],
    flipper=dict(y0=-0.54, y1=-0.45, tip=(-0.49, 0.22), droop=36, sweep=0.95, lead=0.13, trail=0.10, thick=0.036, root=0.72),
    fluke=dict(span=0.27, y0=0.70, tip_y=0.95, back_y=0.93, sweep=-0.04, trail=-0.06, thick=0.042),
    dorsal=dict(y0=0.08, y1=0.28, h=0.075, apex_y=0.24, hook=0.12),
    back=(0.30, 0.32, 0.36), flank=(0.52, 0.54, 0.58), belly=(0.82, 0.82, 0.80), mottle=0.45, cape=0.35, belly_line=-0.3,
    max_tris=10000,
)

if __name__ == "__main__":
    main(SPEC)
