"""
Procedural golden pheasant (Chrysolophus pictus), an adult male walking, for map colonies.

A pheasant about 100 cm long, two thirds of it the tail. A silky golden-yellow crest lying back
over the crown; a cape (ruff) of orange feathers barred blue-black over the nape and the sides
of the neck, fanned in display; rusty-buff face, cheeks and throat with a little bare yellow skin
round the pale yellow eye; a metallic green mantle with black scale edges; a golden-yellow lower
back and rump; scarlet breast, belly and flanks; deep blue tertials over dark brown flight
feathers; a very long, arched tail of cinnamon feathers densely mottled black, with long scarlet-
tipped coverts along its sides at the base; yellow bill and legs. Body built with nh_pal_bird
(as pavo_cristatus.py), then repainted and given its crest, cape and tail.

Usage:
  blender --background --python tools/blender/chrysolophus_pictus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GoldenPheasant.fbx
Faces -Y, pivot on the ground (Ground, mapLegs 1).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_birds_ratites_kit as rk  # noqa: E402
import nh_co_birds_kit as co  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402

FEMALE = "--female" in sys.argv     # the hen (femaleModel): mottled brown, short tail, no crest or cape
NAME = "GoldenPheasantFemale" if FEMALE else "GoldenPheasant"
GOLD = (1.00, 0.76, 0.10)          # crest and rump
GOLD_PALE = (1.00, 0.86, 0.35)
CAPE = (1.00, 0.64, 0.12)          # orange cape
CAPE_BAR = (0.05, 0.07, 0.20)      # its blue-black bars
FACE = (0.82, 0.52, 0.28)          # rusty-buff face and throat
SKIN = (0.98, 0.85, 0.20)          # bare skin round the eye
SCARLET = (0.86, 0.07, 0.05)
SCARLET_DEEP = (0.62, 0.04, 0.04)
GREEN = (0.08, 0.42, 0.22)         # mantle
BLUE = (0.08, 0.12, 0.48)          # tertials
FLIGHT = (0.28, 0.18, 0.11)
TAIL = (0.66, 0.46, 0.24)          # cinnamon
TAIL_DARK = (0.10, 0.07, 0.05)
BEAK = (0.92, 0.80, 0.38)
LEGS = (0.82, 0.70, 0.38)

SPEC = nb.Spec(
    name=NAME,
    body=(0.08, 0.17, 0.085), body_z=0.23, body_pitch=4,
    neck_len=0.11, neck_r=0.036, neck_lean=22, head_r=0.036,
    beak_len=0.028, beak_h=0.019, beak_w=0.015, beak_hook=0.15,
    leg_len=0.15, leg_r=0.011, thigh_r=0.036, toe_len=0.045,
    wing=0.14, tail=0.0,
    plumage=SCARLET, back=GOLD, pale=SCARLET, head_col=FACE, wing_col=BLUE,
    beak_col=BEAK, leg_col=LEGS, eye_r=0.0058, shaggy=0.25,
    voxel=0.0055, max_tris=8000, ground=(0.40, 0.42, 0.28),
)


def frame(s):
    """Body centre, neck base, head centre and the body's rotation, as nb.build placed them."""
    bx, by, bz = s.body
    bc = Vector((0, 0, s.body_z))
    n0 = bc + nb._rot_x(Vector((0, -by * 0.75, bz * 0.35)), s.body_pitch)
    lean = math.radians(s.neck_lean)
    n2 = n0 + Vector((0, -math.sin(lean), math.cos(lean))) * s.neck_len
    hc = n2 + Vector((0, -s.head_r * 0.3, s.head_r * 0.3))
    return bc, n0, hc


BC, N0, HC = frame(SPEC)


def cape_bars(co_, base=CAPE):
    """Orange feathers with blue-black bars, the bars following the cape's curve."""
    d = Vector(co_) - HC
    k = math.sin((d.z * 0.8 - d.y * 0.6) * 340 + abs(d.x) * 40)
    return nh.lerp(base, CAPE_BAR, nh.smoothstep(0.55, 0.75, k))


HEN = (0.68, 0.57, 0.38)            # hen: buff-brown
HEN_PALE = (0.80, 0.68, 0.48)
HEN_BAR = (0.16, 0.11, 0.07)


def hen_col(p, n):
    """Buff-brown, densely barred black-brown, paler and more finely barred below; plain buff face."""
    p = Vector(p)
    base = nh.lerp(HEN, HEN_PALE, nh.smoothstep(0.0, -0.7, n.z))
    k = math.sin(p.z * 420 + p.y * 120 + 2.0 * noise.noise(p * 60))
    return nh.lerp(base, HEN_BAR, 0.85 * nh.smoothstep(0.3, 0.7, k))


def paint(co_, n, c):
    s = SPEC
    p = Vector(co_)
    if FEMALE:
        if nb._close(c, BEAK, 0.03) or p.z < s.leg_len * 0.75:
            return None
        if (p - HC).length < s.head_r * 1.25:
            return nh.lerp(HEN_PALE, HEN, 0.4)
        return hen_col(p, n)
    if nb._close(c, BEAK, 0.03) or p.z < s.leg_len * 0.75:
        return None
    d = p - HC
    hr = s.head_r
    # head: rusty-buff face and throat, golden crown (under the crest), bare yellow eye skin
    if d.length < hr * 1.25:
        if d.z > hr * 0.35:
            return GOLD
        e = Vector((abs(d.x) - hr * 0.72, d.y + hr * 0.35, d.z - hr * 0.2))
        if e.length < hr * 0.33:
            return SKIN
        return FACE
    # neck: the cape behind and at the sides, buff throat in front
    if p.z > N0.z - 0.01 and p.y < N0.y + 0.05:
        if n.y < -0.55 and p.z > N0.z + 0.02:
            return FACE
        return cape_bars(co_)
    rel = p - BC
    bx, by, bz = s.body
    # folded wing along the flank: deep blue tertials above, brown flight feathers below
    if abs(p.x) > bx * 0.72 and rel.y > -by * 0.45 and BC.z - bz * 0.35 < p.z < BC.z + bz * 0.75 and abs(n.x) > 0.3:
        if p.z > BC.z + bz * 0.38 and rel.y > -by * 0.1:
            return BLUE
        return nh.lerp(FLIGHT, (0.55, 0.42, 0.25), 0.4 * (math.sin(p.y * 260) > 0.6))
    # mantle: metallic green, black-scaled, just behind the cape
    if n.z > 0.2 and rel.y < -0.02 and p.z > BC.z + 0.03:
        return nh.lerp(GREEN, (0.02, 0.10, 0.06), 0.6 * nh.smoothstep(0.4, 0.9, math.sin(p.y * 300) * math.sin(p.x * 260)))
    # golden lower back and rump
    if n.z > 0.15 and rel.y >= -0.02 and abs(p.x) < bx * 0.75:
        return nh.lerp(GOLD, GOLD_PALE, 0.3 * max(0.0, noise.noise(p * 40)))
    # scarlet underparts
    return nh.lerp(SCARLET, SCARLET_DEEP, 0.35 * max(0.0, noise.noise(p * 45)) + 0.2 * nh.smoothstep(-0.3, -0.9, n.z))


def hen_tail(obj, mb, s):
    """The hen's tail: about half the cock's length, barred buff and brown, vaulted."""
    bx, by, bz = s.body
    t0 = BC + nb._rot_x(Vector((0, by * 0.8, bz * 0.35)), s.body_pitch)
    for x0, L, w in ((0.0, 0.34, 0.04), (0.012, 0.3, 0.036), (-0.012, 0.3, 0.036), (0.022, 0.24, 0.03), (-0.022, 0.24, 0.03)):
        pts = co.curve(t0 + Vector((x0, 0, 0)), (x0 * 1.5, 1.0, 0.18), L, bend=(0, 0, -0.5), n=12)
        ws = [w * (1 - 0.85 * nh.smoothstep(0.75, 1.0, i / 12)) for i in range(13)]
        ws[-1] = 0.0
        mb.add(co.ribbon(pts, ws, up=(math.copysign(min(1.0, abs(x0) * 30), x0) if x0 else 0.0, -0.15, 1), thick=0.006),
               lambda c_, n: nh.lerp(HEN, HEN_BAR, 0.75 * nh.smoothstep(0.6, 0.95, math.sin(Vector(c_).y * 300))))
    return rk.attach(obj, mb)


def build():
    s = SPEC
    obj = nb.build(s)
    rk.repaint(obj, paint)
    mb = nh.MeshBuilder()
    bx, by, bz = s.body
    hr = s.head_r
    # the cape: a flared shell of barred orange feathers round the neck, from under the head to
    # the shoulders (the throat in front stays buff, the breast below it scarlet)
    top, bot = HC + Vector((0, hr * 0.5, -hr * 0.55)), N0 + Vector((0, 0.02, -0.005))
    ts = [i / 15 for i in range(16)]
    pts = [tuple(top.lerp(bot, t)) for t in ts]
    rad = [0.034 + 0.024 * math.sin(math.pi * min(1.0, t * 0.62 / 0.85 * 0.85 + 0.0) * 0.85) - 0.012 * nh.smoothstep(0.8, 1.0, t) for t in ts]
    cape = nh.tube(pts, rad, sides=32, scale_xy=(1.0, 0.9))
    if FEMALE:
        return hen_tail(obj, mb, s)

    def cape_col(c_, n):
        if n.y < -0.3:
            # the fore-neck between the cape's edges: rusty throat, then scarlet
            return FACE if c_[2] > HC.z - hr * 0.9 else SCARLET
        return cape_bars(c_)
    mb.add(cape, cape_col)
    # the silky golden crest: a mop over the crown, lying back over the nape
    crest = nh.ellipsoid((0, 0, 0), (hr * 0.82, hr * 1.95, hr * 0.46), subdivisions=3,
                         rotation=Matrix.Rotation(math.radians(-8), 3, "X"),
                         deform=lambda u: 1.0 + 0.1 * math.sin(u.x * 25) * max(0.0, u.z))
    nh.transform(crest, Matrix.Translation(HC + Vector((0, hr * 0.55, hr * 0.02))))
    gold = lambda c_, n: nh.lerp(GOLD, GOLD_PALE, 0.5 * max(0.0, noise.noise(Vector(c_) * 120)))  # noqa: E731
    mb.add(crest, gold)
    for k in range(7):
        a = (k - 3) / 3
        root = HC + Vector((a * hr * 0.4, hr * 0.2, hr * 0.62))
        pts = co.curve(root, (a * 0.2, 1.0, -0.25), 0.085, bend=(0, 0, -0.5), n=7)
        mb.add(co.ribbon(pts, [0.010, 0.012, 0.012, 0.010, 0.008, 0.005, 0.003, 0.0], up=(0, 0, 1), thick=0.005), gold)
    # the long tail: central feathers cinnamon, densely mottled black, arching back and down
    t0 = BC + nb._rot_x(Vector((0, by * 0.8, bz * 0.35)), s.body_pitch)
    for x0, L, w in ((0.0, 0.66, 0.046), (0.012, 0.56, 0.04), (-0.012, 0.55, 0.04), (0.022, 0.44, 0.034), (-0.022, 0.43, 0.034), (0.03, 0.32, 0.028), (-0.03, 0.31, 0.028)):
        pts = co.curve(t0 + Vector((x0, 0, 0)), (x0 * 1.5, 1.0, 0.22), L, bend=(0, 0, -0.75), n=16)
        ws = [w * (0.8 + 0.2 * nh.smoothstep(0.0, 0.3, i / 16)) * (1 - 0.85 * nh.smoothstep(0.75, 1.0, i / 16)) for i in range(17)]
        ws[-1] = 0.0

        def tail_col(c_, n):
            p = Vector(c_)
            # a net of black bars and spots on cinnamon
            k = math.sin(p.y * 330 + math.sin(p.x * 400) * 1.5) + 0.6 * noise.noise(p * 160)
            return nh.lerp(TAIL, TAIL_DARK, 0.75 * nh.smoothstep(0.7, 1.0, k))
        # vaulted like a pheasant's: the outer feathers slope down at the sides
        mb.add(co.ribbon(pts, ws, up=(math.copysign(min(1.0, abs(x0) * 30), x0) if x0 else 0.0, -0.15, 1), thick=0.006), tail_col)
    # long scarlet-tipped coverts along the sides of the tail base
    for sx in (-1, 1):
        for k in range(3):
            root = t0 + Vector((sx * (0.02 + 0.008 * k), -0.03, -0.005 - 0.006 * k))
            pts = co.curve(root, (sx * 0.15, 1.0, 0.05), 0.12 + 0.03 * k, bend=(0, 0, -0.5), n=8)
            ws = [0.011, 0.012, 0.012, 0.011, 0.01, 0.008, 0.006, 0.003, 0.0]
            pos = co.along(pts)
            mb.add(co.ribbon(pts, ws, up=(0, 0, 1), thick=0.005),
                   lambda c_, n, pos=pos: nh.lerp(GOLD, SCARLET, nh.smoothstep(0.35, 0.7, pos(c_))))
    return rk.attach(obj, mb)


if __name__ == "__main__":
    nb.main(SPEC) if False else nh.run(build, NAME, ground=SPEC.ground, views=((35, 20), (-90, 5), (150, 35)))
