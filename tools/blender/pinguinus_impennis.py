"""
Procedural great auk (Pinguinus impennis, Pleistocene - 1844; North Atlantic) for map colonies.

The largest auk and the original "penguin": a flightless seabird about 80 cm tall and 5 kg,
swimming with its short, stiff wings. Glossy black back, head and throat, white belly, a big
white oval patch between the eye and the bill, and a huge, deep, laterally flattened black bill
with a hooked tip and white grooves across it. Shown swimming, like the penguins.
Built with nh_pal_bird.build_penguin (+ nh_birds_ratites_kit.py for the deep bill and the face
patch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/pinguinus_impennis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PinguinusImpennis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
import nh_birds_ratites_kit as kit  # noqa: E402

BLACK = (0.05, 0.05, 0.06)
WHITE = (0.94, 0.93, 0.90)

SPEC = nb.Penguin(
    name="PinguinusImpennis",
    length=1.30, girth=0.25, beak_len=0.04, flipper=0.30,
    back=BLACK, belly=WHITE, beak_col=BLACK, foot_col=(0.10, 0.09, 0.09),
    eye_r=0.022, max_tris=9000,
)


def build():
    L, g = SPEC.length, SPEC.girth
    obj = nb.build_penguin(SPEC)
    vs = obj.data.vertices
    ymin = min(v.co.y for v in vs)
    head_y = ymin + SPEC.beak_len + g * 0.5          # centre of the head (before: -L*0.45)
    near = [v.co.z for v in vs if abs(v.co.y - head_y) < 0.03]
    head_z = (max(near) + min(near)) / 2
    head = Vector((0, head_y, head_z))

    def paint(co, n, c):
        d = co - head
        # white oval patch in front of and above the eye
        p = Vector((0, d.y + g * 0.33, d.z - g * 0.13))
        if abs(co.x) > g * 0.16 and (p.y / (g * 0.14)) ** 2 + (p.z / (g * 0.10)) ** 2 < 1.0:
            return WHITE
        # black head and throat (summer plumage), the white belly starting on the breast
        if d.y < g * 0.9:
            return nh.lerp(BLACK, c, nh.smoothstep(g * 0.6, g * 0.9, d.y))
        return None
    kit.repaint(obj, paint)

    mb = nh.MeshBuilder()
    base = head + Vector((0, -g * 0.40, -g * 0.04))
    blen = g * 1.05
    pts, radii = [], []
    for k in range(8):
        u = k / 7
        drop = g * 0.30 * nh.smoothstep(0.65, 1.0, u) ** 1.3
        pts.append(base + Vector((0, -blen * u, -drop)))
        radii.append(max(0.004, g * 0.34 * (1 - 0.55 * u) * (1 - 0.7 * nh.smoothstep(0.8, 1.0, u))))

    def bill_col(co, n):
        u = (base.y - co.y) / blen
        groove = any(abs(u - t) < 0.025 for t in (0.42, 0.52, 0.62)) and abs(co.x) > g * 0.035
        return WHITE if groove else BLACK
    mb.add(nh.tube([tuple(p) for p in pts], radii, sides=16, scale_xy=(0.33, 1.0)), bill_col, alpha=nh.HORN_ALPHA)
    obj = kit.attach(obj, mb)
    # pivot back at the centre of the whole bird
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, background=(0.05, 0.22, 0.32), views=((35, 25), (-90, 5), (0, 80)))
