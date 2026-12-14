"""
Procedural Eryon arctiformis (Late Jurassic polychelidan lobster, Solnhofen, Germany) for map colonies.

A flat, broad-bodied lobster about 10-15 cm long, a relative of today's blind deep-sea
lobsters: a wide, almost rectangular, flattened carapace with notched, saw-toothed side
margins and small eyes in notches at the front corners, a short, tapering abdomen tucked
behind it ending in a broad tail fan, and four pairs of slender legs ending in pincers, the
first pair long and thin with elongated claws. It crawled over the soft lagoon floor.
Painted sandy orange-brown with paler joints. Faces -Y, pivot at the body centre (Swim style,
like the other seabed crustaceans).

Usage:
  blender --background --python tools/blender/eryon_arctiformis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eryon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

SHELL = (0.72, 0.46, 0.26)
DARK = (0.46, 0.26, 0.14)
LEG = (0.82, 0.62, 0.42)
PALE = (0.92, 0.82, 0.66)


def shell_col(co, n):
    c = nh.lerp(PALE, SHELL, nh.smoothstep(-0.5, 0.3, n.z))
    # dark rim and a faint midline groove
    rim = nh.smoothstep(0.18, 0.23, abs(co.x)) if co.y < 0.08 else 0.0
    c = nh.lerp(c, DARK, 0.6 * rim)
    if co.y > 0.08 and math.sin(co.y * 75) > 0.75:
        c = DARK
    return c


def shield(outline, centre, h, rim=0.86, ridges=(), rings=10, lip=0.006, hinge=None, lift=0.0):
    """Low domed carapace over a closed, star-shaped outline [(x, y), ...] (seen from above, round
    centre): an elliptic dome rising from a thin flat marginal flange (rim .. 1), plus raised
    ridges [(x0, width, height)] running fore-aft; a nearly flat underside. hinge (y0, half width):
    along that straight rear edge the dome stays high instead of dropping to the flange (the
    prosoma is tallest at its hinge); lift raises the front of a shield toward its hinge."""
    cx, cy = centre
    bm = bmesh.new()
    n = len(outline)
    top, bot = [], []
    for k in range(rings + 1):
        rho = k / rings
        rt, rb = [], []
        for x, y in outline:
            px, py = cx + (x - cx) * rho, cy + (y - cy) * rho
            u = min(rho / rim, 1.0)
            if hinge:
                w = nh.smoothstep(hinge[0] - 0.05, hinge[0], y) * (1.0 - nh.smoothstep(hinge[1] - 0.06, hinge[1] + 0.04, abs(x)))
                u *= 1.0 - 0.5 * w
            z = h * (1.0 - u * u) ** 0.6 + lip * (1.0 - nh.smoothstep(rim, 1.0, rho))
            z += lift * (1.0 - nh.smoothstep(cy - 0.12, cy + 0.12, py))
            for x0, w, rh in ridges:
                z += rh * math.exp(-((abs(px) - x0) / w) ** 2) * (1.0 - u * u) ** 0.5
            rt.append(bm.verts.new((px, py, z)))
            rb.append(bm.verts.new((px, py, -lip * 0.8 * (1.0 - rho * rho))))
        top.append(rt)
        bot.append(rb)
    for rows, flip in ((top, False), (bot, True)):
        for k in range(rings):
            for i in range(n):
                q = [rows[k][i], rows[k][(i + 1) % n], rows[k + 1][(i + 1) % n], rows[k + 1][i]]
                if k == 0:
                    q = [rows[0][0], rows[1][(i + 1) % n], rows[1][i]]
                    if i:
                        continue
                    q = None
                if q:
                    bm.faces.new(q[::-1] if flip else q)
        # centre fan
        for i in range(n):
            f = [rows[0][0], rows[1][i], rows[1][(i + 1) % n]]
            bm.faces.new(f[::-1] if flip else f)
    for i in range(n):
        bm.faces.new([top[-1][i], bot[-1][i], bot[-1][(i + 1) % n], top[-1][(i + 1) % n]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def smooth_loop(pts, n=2):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        pts = out
    return pts


def carapace_outline(n=160):
    """seen from above, centred at (0, -0.14): subcircular, a little wider than long, the
    front margin concave between the orbital corners, five deep notches a side, each followed
    by a stout forward-pointing marginal spine, the hind margin gently concave."""
    cy = -0.14
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n          # 0 = straight ahead (-Y), increasing clockwise
        a = abs(((th + math.pi) % (2 * math.pi)) - math.pi)   # 0 front .. pi rear
        sx = 1.0 if math.sin(th) >= 0 else -1.0
        ry = 0.215 if a < math.pi / 2 else 0.225
        rx = 0.262
        r = 1.0 / math.sqrt((math.sin(a) / rx) ** 2 + (math.cos(a) / ry) ** 2)
        r *= 1.0 - 0.09 * math.exp(-(a / 0.42) ** 2)                 # concave front
        r *= 1.0 - 0.10 * math.exp(-((math.pi - a) / 0.38) ** 2)     # concave hind margin
        a0, a1, k = math.radians(30), math.radians(140), 5
        if a0 < a < a1:
            f = (a - a0) / (a1 - a0) * k
            t = f - math.floor(f)
            r += 0.042 * nh.smoothstep(0.0, 0.1, t) * (1.0 - t) ** 1.6 * (1.0 - 0.3 * f / k)
        pts.append((sx * r * math.sin(a), cy - r * math.cos(a)))
    return pts


def mirror(half):
    return half + [(-x, y) for x, y in reversed(half[1:-1])]


def build():
    mb = nh.MeshBuilder()
    # ---- carapace: broad, flat, subcircular (about as wide as long), the front margin
    # concave between the orbital corners, the sides cut into deep notches with stout,
    # forward-pointing marginal spines (Solnhofen specimens), the hind margin concave
    out = carapace_outline()
    mb.add(shield(out, (0, -0.14), 0.055, rim=0.88, rings=12,
                  ridges=((0.0, 0.014, 0.008), (0.11, 0.016, 0.006))), shell_col)
    # small spines along the front margin and the median carina
    for sx in (1, -1):
        for x in (0.05, 0.12):
            b = Vector((sx * x, -0.345 + 0.01 * (x > 0.1), 0.012))
            mb.add(kit.cone(b, b + Vector((sx * 0.006, -0.03, 0.004)), 0.007, sides=4), DARK, smooth=False)
        # small eyes in the orbital notches at the front corners
        mb.add(nh.ellipsoid((sx * 0.165, -0.325, 0.02), (0.012, 0.012, 0.01), subdivisions=2), (0.1, 0.08, 0.06))
        # short antennae with a broad antennal scale, and antennules
        mb.add(kit.limb([(sx * 0.05, -0.33, 0.01), (sx * 0.07, -0.4, 0.012), (sx * 0.1, -0.47, 0.01), (sx * 0.15, -0.52, 0.008)],
                        [0.006, 0.004, 0.003, 0.0015], sides=5), LEG)
        mb.add(kit.limb([(sx * 0.02, -0.335, 0.012), (sx * 0.03, -0.39, 0.014), (sx * 0.035, -0.43, 0.012)],
                        [0.004, 0.003, 0.0015], sides=4), LEG)
        sc = [(0.0, 0.0), (0.03, -0.01), (0.045, -0.05), (0.03, -0.075), (0.01, -0.06)]
        mb.add(nh.flat_panel([(sx * (0.09 + x), -0.34 + y, 0.012) for x, y in sc][::sx], thickness=0.005), SHELL)
    for y in (-0.25, -0.15, -0.05):
        b = Vector((0, y, 0.062))
        mb.add(kit.cone(b, b + Vector((0, -0.02, 0.012)), 0.006, sides=4), DARK, smooth=False)

    # ---- abdomen: six segments, about 0.55x the carapace width at its root, tapering, each
    # tergite with a pointed side lobe (pleuron); then the tail fan
    y0, y1 = 0.075, 0.42
    rows = [(0, y0 - 0.01, 0.012, 0.13, 0.022)]
    for k in range(6):
        t = (k + 0.5) / 6
        ya, yb = y0 + (y1 - y0) * k / 6, y0 + (y1 - y0) * (k + 1) / 6
        hw = 0.14 - 0.06 * t
        rows.append((0, ya + 0.006, 0.012 - 0.012 * t, hw * 0.97, 0.022 - 0.006 * t))
        rows.append((0, (ya + yb) / 2, 0.014 - 0.012 * t, hw, 0.025 - 0.006 * t))
    rows.append((0, y1 + 0.01, 0.0, 0.07, 0.018))
    rows.append((0, y1 + 0.02, 0.0, 0.0, 0.0))
    abd = kit.Spine(rows, steps=3)
    mb.add(abd.mesh(sides=20, power=2.0), shell_col)
    for k in range(6):
        t = (k + 0.5) / 6
        y = y0 + (y1 - y0) * (k + 0.5) / 6
        c, tan, hw, hh = abd.at(abd.s_at_y(y))
        for sx in (1, -1):
            pl = [(sx * (hw - 0.015), y - 0.026, c.z - 0.002), (sx * (hw + 0.012), y - 0.012, c.z - 0.008),
                  (sx * (hw + 0.04), y + 0.012, c.z - 0.012), (sx * (hw + 0.012), y + 0.024, c.z - 0.01),
                  (sx * (hw - 0.015), y + 0.026, c.z - 0.004)]
            mb.add(nh.flat_panel(pl if sx > 0 else pl[::-1], thickness=0.008), SHELL)
        b = Vector((0, y, c.z + hh - 0.004))
        mb.add(kit.cone(b, b + Vector((0, 0.02, 0.008)), 0.005, sides=4), DARK, smooth=False)
    # tail fan: a pointed telson between two broad, oval uropods with spiny margins
    tel = mirror([(0.0, 0.405), (0.035, 0.41), (0.045, 0.47), (0.03, 0.53), (0.0, 0.56)])
    mb.add(shield(smooth_loop(tel, 1), (0, 0.47), 0.012, rim=0.8, rings=5, lip=0.003), shell_col)
    for sx in (1, -1):
        for xo, ln, w in ((0.05, 0.16, 0.04), (0.095, 0.15, 0.04)):
            cx, cy = sx * xo, 0.485
            uo = [(cx + sx * w * math.sin(a) * (1.0 if a < math.pi else 0.7), cy - ln * 0.5 * math.cos(a))
                  for a in [i * 2 * math.pi / 14 for i in range(14)]]
            mb.add(shield(uo if sx > 0 else uo[::-1], (cx, cy), 0.008, rim=0.8, rings=4, lip=0.003), shell_col)
            b = Vector((cx + sx * w * 0.8, cy + ln * 0.35, 0.0))
            mb.add(kit.cone(b, b + Vector((sx * 0.01, 0.025, 0.0)), 0.005, sides=3), DARK, smooth=False)

    # ---- first pereiopods: long, slender, sickle-like chelae hugging the carapace's front
    # sides, the fingers curving in at the front (about as long as the carapace)
    for sx in (1, -1):
        b = Vector((sx * 0.14, -0.2, -0.012))
        pts = [b, b + Vector((sx * 0.14, 0.03, -0.004)), b + Vector((sx * 0.2, -0.06, 0.0)),
               b + Vector((sx * 0.19, -0.2, 0.002))]
        mb.add(kit.limb(pts, [0.014, 0.014, 0.013, 0.012], sides=8, steps=4), LEG)
        w0 = pts[-1]
        fing = [w0, w0 + Vector((-sx * 0.005, -0.08, 0.002)), w0 + Vector((-sx * 0.04, -0.16, 0.002)),
                w0 + Vector((-sx * 0.09, -0.2, 0.0))]
        mb.add(kit.limb(fing, [0.012, 0.009, 0.005, 0.0], sides=8, steps=4), DARK)
        fing2 = [w0 + Vector((-sx * 0.012, -0.01, -0.004)), w0 + Vector((-sx * 0.02, -0.08, -0.004)),
                 w0 + Vector((-sx * 0.05, -0.15, -0.002)), w0 + Vector((-sx * 0.08, -0.18, 0.0))]
        mb.add(kit.limb(fing2, [0.008, 0.006, 0.004, 0.0], sides=6, steps=4), DARK)
        # pereiopods 2-5: short, slender, the tips (small pincers) just showing past the margin
        for k, y in enumerate((-0.14, -0.07, 0.0, 0.06)):
            b = Vector((sx * 0.1, y, -0.014))
            kn = b + Vector((sx * 0.15, -0.01 + 0.01 * k, -0.004))
            ft = kn + Vector((sx * 0.06, 0.02 + 0.01 * k, -0.02))
            mb.add(kit.limb([b, kn, ft], [0.009, 0.007, 0.003], sides=6), LEG)
    return kit.finish(mb, "Eryon", pivot="center", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "Eryon", background=(0.04, 0.10, 0.13), views=((35, 35), (-90, 5), (0, 89)))
