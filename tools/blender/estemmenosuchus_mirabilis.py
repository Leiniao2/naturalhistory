"""
Procedural Estemmenosuchus mirabilis (Middle Permian dinocephalian) for map colonies.

The second species of the "crowned crocodile", from the same Ocher locality (Perm region,
Russia) as E. uralensis. Same heavy barrel body, short tail and huge deep skull, but a
smaller animal with differently built horns: instead of one pair of great palmate blades it
carries TWO bony projections on each side of the head - a shorter, round-sectioned horn on
the skull roof that rises almost straight up like a young antler (the pair set well apart,
each with a small knobbed tine), and a second horn on the cheek (jugal) that sticks straight
out sideways.
Built on estemmenosuchus_uralensis.py: its body, limbs, skin sculpting, teeth and details
are reused unchanged; only the horns, their paint mask and the colouring are replaced. The
model is scaled to SIZE of E. uralensis (the game sizes animals by sizeCm anyway). Painted
warmer than E. uralensis - sandy grey-brown, darker and blotched over the back - with the
horns flushed brick-red and pale at the tips.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/estemmenosuchus_mirabilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EstemmenosuchusMirabilis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import estemmenosuchus_uralensis as base  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

NAME = "EstemmenosuchusMirabilis"
SIZE = 0.85

base.NAME = NAME
base.HIDE = (0.56, 0.45, 0.32)        # sandy tan-brown
base.HIDE_DARK = (0.34, 0.26, 0.18)
base.BELLY = (0.76, 0.69, 0.57)
base.MOTTLE = (0.23, 0.18, 0.14)
base.HORN = (0.62, 0.34, 0.24)        # brick-red flush
base.HORN_TIP = (0.84, 0.70, 0.54)
base.EYE = (0.66, 0.42, 0.12)

oriented = base.oriented


def _knob(c, r):
    return oriented(c, (r, r * 0.95, r * 0.9))


def antler(sx):
    """Skull-roof horn: a tall, branching, antler-like horn rising up and a little outward from
    far out on the roof (E. mirabilis skull, Dinosauria Museum casts): a stout beam, flattened
    front-to-back, carrying a forward tine low down and a crown of three knobbed tines (outer,
    upper and rear) at the top."""
    p = [Vector((sx * 0.112, -0.700, 0.900)), Vector((sx * 0.134, -0.704, 0.990)),
         Vector((sx * 0.160, -0.710, 1.055)), Vector((sx * 0.182, -0.716, 1.102))]
    parts = [nh.tube(p, [0.068, 0.052, 0.041, 0.035], sides=16, scale_xy=(0.72, 1.0)),
             _knob(p[-1], 0.036)]
    top = p[-1]
    for d, r in ((Vector((0.072, -0.008, 0.022)), 0.025),     # outer tine, spreading sideways
                 (Vector((-0.004, -0.018, 0.070)), 0.024),    # upper tine
                 (Vector((0.022, 0.050, 0.046)), 0.021)):     # rear tine
        tip = top + Vector((sx * d.x, d.y, d.z))
        parts.append(nh.tube([top, top.lerp(tip, 0.5), tip], [r * 1.25, r * 1.0, r * 0.85], sides=10))
        parts.append(_knob(tip, r * 1.05))
    t0 = p[1].lerp(p[2], 0.3)                                  # low forward tine
    tine = [t0, t0 + Vector((sx * 0.030, -0.042, 0.030)), t0 + Vector((sx * 0.048, -0.072, 0.050))]
    parts.append(nh.tube(tine, [0.026, 0.021, 0.017], sides=10))
    parts.append(_knob(tine[-1], 0.021))
    return parts


def cheek_flange(sx):
    """Cheek (jugal) horn: a thick, knobbly lobe jutting out sideways and a little forward and
    down below the eye, ending in a bulbous knob (about 0.6 of the skull half-width beyond the
    cheek in the cast skull's front view)."""
    p = [Vector((sx * 0.115, -0.755, 0.738)), Vector((sx * 0.170, -0.764, 0.730)),
         Vector((sx * 0.212, -0.772, 0.722)), Vector((sx * 0.236, -0.776, 0.718))]
    end = p[-1] + Vector((sx * 0.006, 0, 0))
    return [oriented((sx * 0.13, -0.76, 0.735), (0.066, 0.064, 0.064)),
            nh.tube(p, [0.064, 0.058, 0.054, 0.050], sides=16, scale_xy=(0.72, 1.25)),   # deep, thin lobe
            oriented(end, (0.040, 0.044, 0.066)),
            _knob(end + Vector((sx * 0.006, -0.010, 0.052)), 0.030),       # lumpy top and bottom of the end
            _knob(end + Vector((sx * 0.010, 0.006, -0.050)), 0.028)]


def ornament(co):
    co = base.local(co)
    ax = abs(co.x)
    t_ant = 0.0
    if -0.82 < co.y < -0.60 and co.z > 0.94 and ax > 0.06:
        t_ant = nh.smoothstep(0.98, 1.16, co.z)
    t_chk = 0.0
    if -0.84 < co.y < -0.70 and 0.64 < co.z < 0.80 and ax > 0.16:
        t_chk = nh.smoothstep(0.18, 0.30, ax)
    return max(t_ant, t_chk)


_body0 = base.body


def body_heavy(b):
    """Deeper, longer barrel with the belly lower and a thin tail tip, as in the reworked
    E. uralensis (belly clearance ~0.3 of back height in the restorations)."""
    _body0(b)
    b.add(oriented((0, 0.0, 0.495), (0.275, 0.48, 0.220), pitch=3, segments=28, rings=18), base.HIDE)
    b.add(nh.tube([(0, 0.74, 0.48), (0, 0.88, 0.40), (0, 1.00, 0.33), (0, 1.07, 0.29)],
                  [0.055, 0.040, 0.022, 0.0], sides=12), base.HIDE)
    b.add(oriented((0, 0.30, 0.600), (0.235, 0.24, 0.225), pitch=-6), base.HIDE)


base.body = body_heavy
base.antler = antler
base.cheek_flange = cheek_flange
base.ornament = ornament


def build():
    obj = base.build()
    obj.data.transform(Matrix.Scale(SIZE, 4))
    return obj


def render_head(path):
    scene = bpy.context.scene
    cam = scene.camera
    head_c = Vector((0.0, -0.84, 0.88)) * SIZE
    out = Path(path)
    for i, off in enumerate((Vector((0.75, -0.75, 0.20)), Vector((0.0, -1.1, 0.08)))):
        cam.location = head_c + off * SIZE
        cam.rotation_euler = (head_c - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out.with_name(f"{out.stem}_head{i}.png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.40, 0.38, 0.27), views=((35, 22), (-90, 6), (25, 65)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        render_head(argv[argv.index("--render") + 1])
