"""
Procedural kakapo (Strigops habroptilus, Holocene to today; New Zealand) for map colonies.

The world's heaviest parrot (up to 4 kg, about 60 cm long), flightless and nocturnal: a plump,
round body of soft moss-green plumage finely barred and mottled with black and yellow, a paler
yellowish-green breast, an owl-like face with a disc of fine, whisker-like feathers round a
short, heavy, hooked grey bill, short folded wings it uses only to break a fall, a short tail
often worn ragged, and short, stout grey legs for walking and climbing.
Built with nh_pal_bird.py (+ nh_birds_ratites_kit.py for the facial disc). Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/strigops_habroptilus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/StrigopsHabroptilus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
import nh_birds_ratites_kit as kit  # noqa: E402

MOSS = (0.36, 0.50, 0.16)
MOSS_DARK = (0.20, 0.30, 0.08)
YELLOW = (0.72, 0.70, 0.30)
BAR = (0.08, 0.09, 0.04)
FACE = (0.62, 0.60, 0.36)

SPEC = nb.Spec(
    name="StrigopsHabroptilus",
    body=(0.21, 0.29, 0.21), body_z=0.31, body_pitch=14,
    neck_len=0.10, neck_r=0.12, neck_lean=20, head_r=0.115,
    beak_len=0.10, beak_h=0.10, beak_w=0.06, beak_hook=0.9,
    leg_len=0.13, leg_r=0.035, thigh_r=0.08, toe_len=0.07,
    wing=0.24, tail=0.10,
    plumage=MOSS, back=MOSS_DARK, pale=YELLOW, head_col=(0.42, 0.52, 0.22), wing_col=MOSS_DARK,
    beak_col=(0.70, 0.68, 0.62), leg_col=(0.48, 0.46, 0.44), eye_r=0.016, shaggy=0.7,
    voxel=0.008, max_tris=8000, ground=(0.28, 0.32, 0.18),
)


def build():
    obj = nb.build(SPEC)
    vs = obj.data.vertices
    ymin = min(v.co.y for v in vs)
    head_y = ymin + SPEC.beak_len + SPEC.head_r * 0.75
    near = [v.co.z for v in vs if abs(v.co.y - head_y) < 0.03]
    head = Vector((0, head_y, max(near) - SPEC.head_r))

    def paint(co, n, c):
        if abs(c[0] - SPEC.beak_col[0]) < 0.03 and abs(c[2] - SPEC.beak_col[2]) < 0.03:
            return None
        if co.z < SPEC.leg_len * 0.75:
            return None  # legs
        d = co - head
        # owl-like facial disc: pale, yellowish, facing forward round the bill
        if d.length < SPEC.head_r * 1.15 and n.y < -0.35:
            return nh.lerp(c, FACE, nh.smoothstep(-0.35, -0.75, n.y))
        # paler yellowish-green breast and belly
        col = nh.lerp(c, nh.lerp(MOSS, YELLOW, 0.55), nh.smoothstep(0.0, -0.7, n.z) * 0.8)
        # fine black and yellow barring and mottling all over the back
        bars = noise.noise(Vector((co.x * 30, co.y * 70, co.z * 70)))
        mott = noise.noise(co * 45)
        col = nh.lerp(col, BAR, 0.55 * nh.smoothstep(0.15, 0.45, bars))
        col = nh.lerp(col, YELLOW, 0.35 * nh.smoothstep(0.2, 0.5, mott))
        return col
    kit.repaint(obj, paint)
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=SPEC.ground, views=((35, 20), (-90, 5), (150, 35)))
