"""
Procedural Alpheus heterochaelis (bigclaw snapping shrimp / pistol shrimp, western Atlantic) for map colonies.

A small caridean shrimp, about 4-5 cm long, that lives in burrows and oyster reefs and
hunts by sound: one claw is hugely enlarged (about half the body length), a swollen,
smooth palm with a short fixed finger and a short, hammer-like movable finger whose
plunger snaps shut so fast that it fires a cavitation bubble, stunning small prey with
one of the loudest sounds in the sea. The other claw is small and slender. A smooth,
rounded carapace whose front hoods over the eyes (seen as dark spots through the shell),
a tiny rostrum, long whip-like antennae and short forked antennules with a flat antennal
scale, slender walking legs, a segmented abdomen with rounded side plates, swimmerets
and a tail fan. Translucent olive-green / brown with paler bands, the big claw darker
olive-brown and tipped orange.

Built with the prawn helpers of nh_jur_kit.py, like palaeopalaemon_newberryi.py.
Faces -Y, pivot at the body centre (Swim style, like the other prawns).

Usage:
  blender --background --python tools/blender/alpheus_heterochaelis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AlpheusHeterochaelis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BODY = (0.40, 0.42, 0.22)       # translucent olive green
BODY_LIGHT = (0.62, 0.62, 0.40)
BAND = (0.26, 0.24, 0.12)       # darker olive-brown segment edges
BELLY = (0.80, 0.76, 0.58)
LEG = (0.66, 0.60, 0.40)
CLAW = (0.30, 0.28, 0.14)       # darker big claw
CLAW_LIGHT = (0.48, 0.42, 0.22)
CLAW_TIP = (0.95, 0.48, 0.14)   # orange tip
EYE = (0.05, 0.04, 0.04)
ANTENNA = (0.72, 0.50, 0.30)

ABD_Y0, ABD_Y1, SEGS = 0.0, 0.40, 6


def axis_z(y):
    """Body axis: level carapace, the abdomen arching a little and dipping to the tail."""
    if y <= 0.0:
        return 0.03
    t = y / ABD_Y1
    return 0.03 + 0.03 * math.sin(t * math.pi * 0.7) - 0.07 * t * t


def body_col(co, n):
    c = BODY
    m = noise.noise(co * 18.0)
    c = nh.lerp(c, BODY_LIGHT, 0.25 + 0.2 * m)
    if co.y > ABD_Y0 + 0.005:
        f = ((co.y - ABD_Y0) / ((ABD_Y1 - ABD_Y0) / SEGS)) % 1.0
        c = nh.lerp(c, BAND, 0.85 * (1.0 - nh.smoothstep(0.0, 0.22, f)))   # dark front edge of each tergite
        c = nh.lerp(c, BODY_LIGHT, 0.5 * nh.smoothstep(0.55, 0.8, f) * (1.0 - nh.smoothstep(0.8, 0.95, f)))
    elif -0.03 < co.y < -0.005:
        c = nh.lerp(c, BAND, 0.6)                                          # carapace hind edge
    return nh.lerp(BELLY, c, nh.smoothstep(-0.7, 0.0, n.z))


def body():
    """Carapace (rounded, hooding the eyes at the front) and abdomen, fused into one shell."""
    rows = [(0, -0.34, 0.05, 0.0, 0.0), (0, -0.33, 0.05, 0.035, 0.025), (0, -0.30, 0.045, 0.065, 0.05),
            (0, -0.24, 0.035, 0.075, 0.075), (0, -0.14, 0.03, 0.08, 0.085), (0, -0.04, 0.03, 0.075, 0.08),
            (0, 0.0, axis_z(0.0), 0.065, 0.07)]
    seg = (ABD_Y1 - ABD_Y0) / SEGS
    for s in range(SEGS):
        for f, k in ((0.15, 0.93), (0.6, 1.0)):
            y = ABD_Y0 + seg * (s + f)
            t = y / ABD_Y1
            rows.append((0, y, axis_z(y), (0.066 - 0.034 * t) * k, (0.068 - 0.036 * t) * k))
    rows.append((0, ABD_Y1 + 0.015, axis_z(ABD_Y1 + 0.015), 0.0, 0.0))
    spine = kit.Spine(rows, steps=3)
    parts = [spine.mesh(sides=20, power=2.0)]
    # rounded side plates (pleura) hanging down the abdomen's flanks
    for s in range(SEGS - 1):
        y = ABD_Y0 + seg * (s + 0.55)
        t = y / ABD_Y1
        for sx in (1, -1):
            parts.append(nh.ellipsoid((sx * (0.05 - 0.025 * t), y, axis_z(y) - 0.045 * (1 - 0.4 * t)),
                                      (0.02, seg * 0.48, 0.035 * (1 - 0.4 * t)), subdivisions=2))
    # the hood over the eyes: the carapace front bulges forward on both sides of the rostrum
    for sx in (1, -1):
        parts.append(nh.ellipsoid((sx * 0.032, -0.31, 0.055), (0.034, 0.04, 0.03), subdivisions=3))
    return kit.fuse_parts(parts, 0.0055, 3800, smooth=6)


def big_claw(mb, sx):
    """The snapping claw: a swollen smooth palm about half the body length, a short fixed finger
    and a short, thick movable finger hinged on top, held forward. Dark olive, tipped orange."""
    base = Vector((sx * 0.05, -0.22, -0.03))
    merus = base + Vector((sx * 0.07, -0.08, -0.01))
    carpus = merus + Vector((sx * 0.03, -0.07, 0.01))
    palm0 = carpus + Vector((sx * 0.01, -0.005, 0.005))
    plen = 0.25
    pc = palm0 + Vector((0, -plen * 0.5, 0.0))
    front = palm0 + Vector((0, -plen, 0.0))
    y_tip = front.y - 0.08

    def col(co, n):
        t = nh.smoothstep(front.y + 0.0, y_tip + 0.02, co.y)
        c = nh.lerp(CLAW, CLAW_LIGHT, 0.35 * (1.0 + n.z) * 0.5 + 0.15 * noise.noise(co * 25.0))
        return nh.lerp(c, CLAW_TIP, t)

    parts = [
        nh.tube([base, merus, carpus], [0.020, 0.024, 0.026], sides=10),
        nh.ellipsoid(tuple(carpus), (0.03, 0.03, 0.028), subdivisions=3),
        nh.tube([carpus, palm0 + Vector((0, -0.04, 0))], [0.03, 0.05], sides=10),
        # swollen palm, a little flattened from side to side, deepest near its front
        nh.uv_ellipsoid(tuple(pc), (0.072, plen * 0.52, 0.072), 22, 14,
                        deform=lambda v: 1.0 + 0.10 * max(0.0, -v.y) - 0.08 * max(0.0, v.y)),
        # fixed finger: short and blunt, below
        kit.limb([front + Vector((0, 0.03, -0.03)), front + Vector((0, -0.03, -0.032)), Vector((front.x, y_tip, front.z - 0.022))],
                 [0.030, 0.022, 0.010], sides=10),
    ]
    b = nh.MeshBuilder()
    for p in parts:
        b.add(p, (0.5, 0.5, 0.5))
    fused = b.fuse(voxel=0.005, smooth=5, smooth_factor=0.5, max_tris=1500)
    mb.add(fused, col)
    # movable finger (dactyl): a thick hooked hammer above, slightly open
    h = front + Vector((0, 0.035, 0.035))
    pts = [h, h + Vector((0, -0.05, 0.022)), h + Vector((0, -0.10, 0.006)), Vector((front.x, y_tip - 0.004, front.z - 0.002))]
    mb.add(kit.limb(pts, [0.032, 0.028, 0.018, 0.006], sides=10, steps=3), col)
    # plunger knob under the dactyl and the socket line on the palm
    mb.add(nh.ellipsoid(tuple(front + Vector((0, -0.005, 0.02))), (0.016, 0.016, 0.014), subdivisions=2), CLAW)
    mb.add(nh.tube([front + Vector((sx * 0.055, 0.04, 0.0)), front + Vector((sx * 0.045, -0.01, 0.0))], [0.004, 0.003], sides=4), CLAW_TIP)


def small_claw(mb, sx):
    """The minor claw: a slender limb with a small, narrow pincer, held forward under the head."""
    base = Vector((sx * 0.05, -0.22, -0.03))
    merus = base + Vector((sx * 0.06, -0.06, -0.03))
    carpus = merus + Vector((sx * 0.01, -0.09, 0.0))
    wrist = carpus + Vector((-sx * 0.005, -0.06, 0.005))
    mb.add(kit.limb([base, merus, carpus, wrist], [0.013, 0.012, 0.010, 0.010], sides=8), LEG)
    palm_end = wrist + Vector((0, -0.06, 0.0))
    mb.add(nh.tube([wrist, wrist.lerp(palm_end, 0.5), palm_end], [0.012, 0.015, 0.012], sides=8), CLAW_LIGHT)
    mb.add(nh.tube([palm_end + Vector((0, 0, 0.004)), palm_end + Vector((0, -0.05, 0.006))], [0.007, 0.0], sides=6), CLAW_TIP)
    mb.add(nh.tube([palm_end + Vector((0, 0, -0.004)), palm_end + Vector((0, -0.045, -0.007))], [0.006, 0.0], sides=6), CLAW_TIP)


def build():
    mb = nh.MeshBuilder()
    mb.add(body(), body_col)
    # tiny rostrum between the eye hoods
    mb.add(nh.tube([(0, -0.31, 0.075), (0, -0.355, 0.068), (0, -0.375, 0.06)], [0.009, 0.005, 0.0], sides=6), BAND)
    # eyes: dark spots seen through the hood
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * 0.033, -0.322, 0.062), (0.019, 0.02, 0.025), subdivisions=2), EYE)
    # tail fan: telson and two pairs of uropods
    yt, zt = ABD_Y1, axis_z(ABD_Y1)

    def fan_col(co, n):
        return nh.lerp(BODY, BAND, nh.smoothstep(yt + 0.07, yt + 0.12, co.y))
    mb.add(nh.flat_panel([(-0.018, yt - 0.01, zt), (0.018, yt - 0.01, zt), (0.022, yt + 0.11, zt - 0.02),
                          (0.0, yt + 0.125, zt - 0.022), (-0.022, yt + 0.11, zt - 0.02)], 0.006), fan_col, smooth=False)
    for sx in (1, -1):
        for k, (ox, ln) in enumerate(((0.035, 0.13), (0.065, 0.12))):
            mb.add(nh.flat_panel([(sx * 0.012, yt - 0.01, zt + 0.003 * k), (sx * (ox + 0.012), yt + 0.02, zt + 0.003 * k),
                                  (sx * (ox + 0.022), yt + ln * 0.85, zt - 0.02), (sx * (ox + 0.004), yt + ln, zt - 0.022),
                                  (sx * 0.016, yt + ln * 0.7, zt - 0.014)], 0.006), fan_col, smooth=False)
    # antennae: long whips sweeping back past the tail
    for sx in (1, -1):
        pts = [(sx * 0.045, -0.31, 0.03), (sx * 0.08, -0.48, 0.05), (sx * 0.2, -0.58, 0.05), (sx * 0.36, -0.42, 0.03),
               (sx * 0.46, -0.05, 0.01), (sx * 0.5, 0.35, -0.01)]
        mb.add(kit.limb(pts, [0.007, 0.005, 0.0035, 0.0025, 0.002, 0.001], sides=5, steps=4), ANTENNA)
        # antennules: a short stalk with two flagella
        st = Vector((sx * 0.02, -0.33, 0.04))
        sm = st + Vector((sx * 0.01, -0.08, 0.02))
        mb.add(nh.tube([st, sm], [0.008, 0.006], sides=5), LEG)
        for k in (0, 1):
            e = sm + Vector((sx * (0.02 + 0.05 * k), -0.14 + 0.03 * k, 0.04 - 0.02 * k))
            mb.add(kit.limb([sm, sm.lerp(e, 0.5) + Vector((0, 0, 0.01)), e], [0.004, 0.003, 0.0], sides=4), ANTENNA)
        # antennal scale: a flat blade beside the antennules
        mb.add(nh.flat_panel([(sx * 0.04, -0.31, 0.02), (sx * 0.065, -0.33, 0.02), (sx * 0.06, -0.43, 0.025),
                              (sx * 0.045, -0.44, 0.025), (sx * 0.035, -0.36, 0.02)], 0.005), BODY_LIGHT)
    # the claws: the big snapper on the shrimp's right (-X when it faces -Y), the small one on the left
    big_claw(mb, -1)
    small_claw(mb, 1)
    # second legs: thin, with the many-ringed carpus of alpheids; then three walking pairs
    for sx in (1, -1):
        b = Vector((sx * 0.05, -0.17, -0.04))
        kn = b + Vector((sx * 0.06, -0.05, -0.02))
        tip = kn + Vector((sx * 0.02, -0.08, -0.05))
        mb.add(kit.limb([b, kn, tip], [0.006, 0.005, 0.002], sides=5), LEG)
        for j in range(4):
            p = kn.lerp(tip, 0.15 + 0.2 * j)
            mb.add(nh.ellipsoid(tuple(p), (0.0065,) * 3, subdivisions=1), BODY_LIGHT)
    for k, y in enumerate((-0.12, -0.08, -0.04)):
        for sx in (1, -1):
            b = Vector((sx * 0.05, y, -0.04))
            kn = b + Vector((sx * 0.08, -0.01 + 0.02 * k, 0.01))
            ft = kn + Vector((sx * 0.04, 0.01 + 0.03 * k, -0.11))
            mb.add(kit.limb([b, kn, ft], [0.009, 0.007, 0.002], sides=6), LEG)
    # swimmerets under the abdomen
    seg = (ABD_Y1 - ABD_Y0) / SEGS
    for s in range(5):
        y = ABD_Y0 + seg * (s + 0.5)
        for sx in (1, -1):
            b = Vector((sx * 0.02, y, axis_z(y) - 0.05))
            mb.add(nh.tube([b, b + Vector((sx * 0.01, 0.02, -0.04))], [0.007, 0.002], sides=5), LEG)
    return kit.finish(mb, "AlpheusHeterochaelis", pivot="center", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "AlpheusHeterochaelis", background=(0.04, 0.10, 0.13), views=((35, 30), (-90, 5), (0, 89)))
