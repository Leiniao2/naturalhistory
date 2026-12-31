"""
Procedural chimpanzee (Pan troglodytes) for map colonies.

An adult knuckle-walking on all fours: long, powerful arms that lift the
shoulders well above the hips so the back slopes down to the rump, short bent
legs on flat, grasping feet with a splayed big toe, and the hands curled so the
weight rests on the backs of the fingers. One seamless fused body (torso,
shoulders, arms, legs, neck, head with heavy brow ridge, protruding muzzle and
big sticking-out ears) with shaggy black hair displaced into the surface, then
repainted: coarse black coat with faint brown sheen, and bare pinkish-tan skin
on the face, ears, hands and feet. Crisp details on top: deep-set brown eyes
under the brow, nostrils, mouth line and fingernails.
Faces -Y, pivot on the ground.

--rest: the seated rest pose (ChimpanzeeRest.fbx, species.json restModel) - sitting back on the
rump, the spine rising up through the chest to the shoulders instead of sloping forward from high
shoulders down to a lower rump, knees pulled up and forward with the feet flat on the ground, and
the same curled knuckle-walking fist now hanging down to rest near the knee/lap. A bespoke
alternative to body_parts()/arm()/leg() (body_parts_rest()/arm_rest()/leg_rest()), since this
script does not share a builder with another species; the head is unchanged (built by the same
chimp_head_parts()/build_head()), just carried by a higher HEAD_C.

Usage:
  blender --background --python tools/blender/pan_troglodytes.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/Chimpanzee.fbx (--rest: ChimpanzeeRest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

FUR = (0.045, 0.040, 0.037)       # coarse black hair
FUR_SHEEN = (0.08, 0.065, 0.055)  # faint brownish highlights (stronger read as a brown coat)
SKIN = (0.36, 0.25, 0.19)         # bare tan-brown face, ears, hands, feet (linear: the old 0.80 read as a pale pink mask)
SKIN_DARK = (0.13, 0.09, 0.07)    # creases, brow, around the eyes (adults darken with age)
LIP = (0.32, 0.23, 0.18)
EYE = (0.24, 0.13, 0.06)
PUPIL = (0.02, 0.015, 0.01)
NOSTRIL = (0.12, 0.08, 0.07)
NAIL = (0.55, 0.47, 0.42)

TAG_FUR = (0.0, 0.0, 0.0)         # region tags painted before fusing (red = bare skin)
TAG_SKIN = (1.0, 0.0, 0.0)

VOXEL = 0.0115
MAX_TRIS = 11000

REST = "--rest" in sys.argv   # seated rest pose (ChimpanzeeRest.fbx), opt-in: default behaviour unchanged
HEAD_C = Vector((0.0, -0.28, 0.86)) if REST else Vector((0.0, -0.52, 0.70))  # carried higher, more upright, when seated
HEAD_S = 1.15  # head scale


def h(x, y, z):
    """Point relative to the head centre (head-local units, scaled by HEAD_S)."""
    return HEAD_C + Vector((x, y, z)) * HEAD_S


def hr(*r):
    return tuple(v * HEAD_S for v in r)


# ---------------------------------------------------------------- fused body parts

def body_parts(head=None):
    """The fused parts; head() replaces head_parts() (the chimpanzee's own build passes the cranium
    only and fuses its face separately, finer; nh_ape_variants keeps the default)."""
    parts = []
    # torso: deep chest at the shoulders, slimmer waist, rounded rump lower down
    torso = [(0, -0.30, 0.64), (0, -0.20, 0.64), (0, -0.05, 0.60), (0, 0.12, 0.55), (0, 0.27, 0.50), (0, 0.34, 0.47)]
    parts.append((nh.tube(torso, [0.17, 0.205, 0.19, 0.165, 0.16, 0.10], sides=18, scale_xy=(1.0, 1.08)), TAG_FUR))
    parts.append((nh.ellipsoid((0, -0.20, 0.60), (0.20, 0.17, 0.19), subdivisions=3), TAG_FUR))   # chest
    parts.append((nh.ellipsoid((0, 0.26, 0.47), (0.16, 0.13, 0.15), subdivisions=3), TAG_FUR))    # rump
    for sx in (-1, 1):
        # muscular shoulders and shaggy upper back
        parts.append((nh.ellipsoid((sx * 0.15, -0.22, 0.68), (0.10, 0.12, 0.10), subdivisions=3), TAG_FUR))
    parts.append((nh.ellipsoid((0, -0.14, 0.72), (0.15, 0.20, 0.07), subdivisions=3), TAG_FUR))
    # short thick neck, head carried low and forward
    parts.append((nh.tube([(0, -0.28, 0.68), (0, -0.40, 0.70), h(0, 0.04, -0.01)], [0.12, 0.10, 0.09], sides=14), TAG_FUR))
    parts += (head or head_parts)()
    for sx in (-1, 1):
        parts += arm(sx)
        parts += leg(sx)
    return parts


def head_parts():
    p = []
    # rounded, low cranium sitting behind the brow
    p.append((nh.ellipsoid(h(0, 0.03, 0.03), hr(0.105, 0.115, 0.10), subdivisions=3), TAG_FUR))
    # bare face plate
    p.append((nh.ellipsoid(h(0, -0.065, -0.005), hr(0.083, 0.06, 0.08), subdivisions=3), TAG_SKIN))
    # heavy brow ridge, a continuous shelf over both eyes
    p.append((nh.tube([h(-0.085, -0.075, 0.045), h(-0.042, -0.118, 0.056), h(0, -0.122, 0.052),
                       h(0.042, -0.118, 0.056), h(0.085, -0.075, 0.045)],
                      [0.024, 0.029, 0.027, 0.029, 0.024], sides=10, scale_xy=(1.0, 0.8)), TAG_SKIN))
    # protruding muzzle: broad upper lip, flat nose, jutting chin
    p.append((nh.ellipsoid(h(0, -0.13, -0.058), hr(0.068, 0.065, 0.052), subdivisions=3), TAG_SKIN))
    p.append((nh.ellipsoid(h(0, -0.18, -0.062), hr(0.054, 0.035, 0.042), subdivisions=3), TAG_SKIN))
    p.append((nh.ellipsoid(h(0, -0.15, -0.108), hr(0.05, 0.05, 0.03), subdivisions=3), TAG_SKIN))
    # cheeks with a short fringe of hair at the sides of the face
    for sx in (-1, 1):
        p.append((nh.ellipsoid(h(sx * 0.07, -0.04, -0.05), hr(0.04, 0.06, 0.055), subdivisions=2), TAG_FUR))
        # big round ears standing out from the sides of the head
        ear = nh.ellipsoid((0, 0, 0), hr(0.016, 0.045, 0.052), subdivisions=3,
                           deform=lambda v: 1.0 - 0.25 * max(0.0, -v.x * 0.0 + v.y) ** 2)
        nh.transform(ear, Matrix.Rotation(math.radians(sx * -28), 4, "Z"))
        nh.transform(ear, Matrix.Translation(h(sx * 0.118, 0.025, 0.012)))
        p.append((ear, TAG_SKIN))
    return p


def arm(sx):
    """Long straight arm; the hand is curled into a fist resting on its finger knuckles."""
    x = sx * 0.18
    pts = [(x * 0.9, -0.22, 0.66), (x * 1.08, -0.25, 0.42), (x * 1.12, -0.27, 0.26), (x * 1.1, -0.30, 0.12)]
    p = [(nh.tube(pts, [0.075, 0.062, 0.055, 0.042], sides=12), TAG_FUR),
         (nh.ellipsoid((x * 1.1, -0.255, 0.30), (0.065, 0.07, 0.11), subdivisions=2), TAG_FUR)]  # hairy forearm
    hx, hy = x * 1.1, -0.31
    # back of the hand facing forward, fingers folded under: knuckle pads on the ground
    p.append((nh.ellipsoid((hx, hy, 0.075), (0.05, 0.035, 0.05), subdivisions=3), TAG_SKIN))
    p.append((nh.ellipsoid((hx, hy + 0.012, 0.03), (0.055, 0.045, 0.028), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = (i - 1.5) / 1.5
        p.append((nh.ellipsoid((hx + t * 0.032, hy - 0.012, 0.025), (0.017, 0.02, 0.022), subdivisions=2), TAG_SKIN))
    # thumb tucked against the inner side
    p.append((nh.tube([(hx - sx * 0.04, hy + 0.0, 0.07), (hx - sx * 0.055, hy - 0.02, 0.035)], [0.016, 0.012],
                      sides=6), TAG_SKIN))
    return p


def leg(sx):
    """Short bent leg: thigh forward, knee bent, shin back to a flat, grasping foot."""
    x = sx * 0.13
    pts = [(x, 0.28, 0.46), (x * 1.25, 0.16, 0.28), (x * 1.3, 0.26, 0.12), (x * 1.3, 0.25, 0.06)]
    p = [(nh.ellipsoid((x * 0.95, 0.24, 0.40), (0.085, 0.12, 0.12), subdivisions=3), TAG_FUR),   # thigh
         (nh.tube(pts, [0.075, 0.06, 0.05, 0.042], sides=12), TAG_FUR)]
    fx, fy = x * 1.32, 0.19
    p.append((nh.ellipsoid((fx, fy, 0.03), (0.048, 0.10, 0.032), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = i / 3.0
        p.append((nh.ellipsoid((fx + sx * (0.005 + t * 0.03), fy - 0.10 + t * 0.01, 0.018), (0.013, 0.025, 0.016),
                               subdivisions=2), TAG_SKIN))
    # opposable big toe splayed toward the midline
    p.append((nh.tube([(fx - sx * 0.035, fy - 0.03, 0.025), (fx - sx * 0.07, fy - 0.08, 0.018)], [0.017, 0.013],
                      sides=6), TAG_SKIN))
    return p


# ---------------------------------------------------------------- seated rest pose (bespoke)

def body_parts_rest(head=None):
    """Seated: the rump sits on the ground, so the spine rises up through the chest to the
    shoulders instead of sloping forward from high shoulders down to a lower rump."""
    parts = []
    torso = [(0, 0.30, 0.10), (0, 0.22, 0.28), (0, 0.10, 0.48), (0, -0.02, 0.62), (0, -0.10, 0.72), (0, -0.14, 0.76)]
    parts.append((nh.tube(torso, [0.11, 0.16, 0.19, 0.205, 0.17, 0.11], sides=18, scale_xy=(1.0, 1.08)), TAG_FUR))
    parts.append((nh.ellipsoid((0, -0.08, 0.68), (0.20, 0.17, 0.19), subdivisions=3), TAG_FUR))   # chest
    parts.append((nh.ellipsoid((0, 0.28, 0.09), (0.17, 0.15, 0.12), subdivisions=3), TAG_FUR))    # rump, on the ground
    for sx in (-1, 1):
        # muscular shoulders, now at the top of the upright spine
        parts.append((nh.ellipsoid((sx * 0.15, -0.10, 0.76), (0.10, 0.12, 0.10), subdivisions=3), TAG_FUR))
    parts.append((nh.ellipsoid((0, -0.02, 0.80), (0.15, 0.20, 0.07), subdivisions=3), TAG_FUR))
    # short thick neck, head carried up and a little forward (a slight hunch)
    parts.append((nh.tube([(0, -0.16, 0.76), (0, -0.24, 0.80), h(0, 0.04, -0.01)], [0.12, 0.10, 0.09], sides=14),
                  TAG_FUR))
    parts += (head or head_parts)()
    for sx in (-1, 1):
        parts += arm_rest(sx)
        parts += leg_rest(sx)
    return parts


def arm_rest(sx):
    """Arm hanging down from the (now higher) shoulder; the same curled fist, resting near the
    knee or on the ground in the lap instead of taking the body's weight."""
    x = sx * 0.18
    pts = [(x * 0.9, -0.10, 0.74), (x * 1.05, -0.02, 0.48), (x * 1.08, 0.06, 0.26), (x * 1.05, 0.10, 0.10)]
    p = [(nh.tube(pts, [0.075, 0.062, 0.055, 0.042], sides=12), TAG_FUR),
         (nh.ellipsoid((x * 1.07, 0.03, 0.30), (0.065, 0.07, 0.11), subdivisions=2), TAG_FUR)]  # hairy forearm
    hx, hy = x * 1.05, 0.11
    p.append((nh.ellipsoid((hx, hy, 0.075), (0.05, 0.035, 0.05), subdivisions=3), TAG_SKIN))
    p.append((nh.ellipsoid((hx, hy + 0.012, 0.03), (0.055, 0.045, 0.028), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = (i - 1.5) / 1.5
        p.append((nh.ellipsoid((hx + t * 0.032, hy - 0.012, 0.025), (0.017, 0.02, 0.022), subdivisions=2), TAG_SKIN))
    p.append((nh.tube([(hx - sx * 0.04, hy + 0.0, 0.07), (hx - sx * 0.055, hy - 0.02, 0.035)], [0.016, 0.012],
                      sides=6), TAG_SKIN))
    return p


def leg_rest(sx):
    """Haunch settled on the ground, knee pulled up high and forward, shin back down to a flat
    foot on the ground ahead of the pelvis - the squat of a sitting knuckle-walker."""
    x = sx * 0.13
    pts = [(x, 0.26, 0.12), (x * 1.30, 0.02, 0.40), (x * 1.32, -0.14, 0.18), (x * 1.30, -0.16, 0.06)]
    p = [(nh.ellipsoid((x * 0.95, 0.22, 0.12), (0.095, 0.13, 0.10), subdivisions=3), TAG_FUR),   # haunch/thigh, low
         (nh.tube(pts, [0.085, 0.065, 0.05, 0.042], sides=12), TAG_FUR)]
    fx, fy = x * 1.30, -0.21
    p.append((nh.ellipsoid((fx, fy, 0.03), (0.048, 0.10, 0.032), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = i / 3.0
        p.append((nh.ellipsoid((fx + sx * (0.005 + t * 0.03), fy - 0.10 + t * 0.01, 0.018), (0.013, 0.025, 0.016),
                               subdivisions=2), TAG_SKIN))
    p.append((nh.tube([(fx - sx * 0.035, fy - 0.03, 0.025), (fx - sx * 0.07, fy - 0.08, 0.018)], [0.017, 0.013],
                      sides=6), TAG_SKIN))
    return p


def toe_nails_rest(tree):
    out = []
    for sx in (-1, 1):
        x = sx * 0.13
        fx, fy = x * 1.30, -0.21
        hit, n, _i, _d = tree.find_nearest(Vector((fx - sx * 0.07, fy - 0.08, 0.018)))
        out.append((nh.ellipsoid(hit + n * 0.003, (0.009, 0.009, 0.004), subdivisions=1), NAIL))
    return out


# ---------------------------------------------------------------- sculpt + paint

def skin_weight(bm):
    """Per-vertex 0..1 bare-skin weight from the fused region tags."""
    col = bm.loops.layers.color["Col"]
    w = {}
    for f in bm.faces:
        for l in f.loops:
            w[l.vert] = l[col][0]
    return w


def shaggy(bm, w):
    """Coarse hair: streaky displacement on the coat, longest on the shoulders and forearms."""
    bm.normal_update()
    moves = []
    for v in bm.verts:
        fur = 1.0 - nh.smoothstep(0.2, 0.6, w[v])
        if fur <= 0 or v.co.z < 0.05:
            moves.append(0.0)
            continue
        co, n = v.co, v.normal
        long = 1.0 + 1.2 * nh.smoothstep(0.55, 0.75, co.z) * nh.smoothstep(0.0, -0.25, co.y)  # shoulder cape
        streak = noise.noise(Vector((co.x * 55.0, co.y * 55.0, co.z * 14.0)))
        moves.append(fur * long * (0.003 + 0.004 * streak + 0.002 * noise.noise(co * 90.0)))
    for v, d in zip(bm.verts, moves):
        v.co += v.normal * d
    bm.normal_update()


def paint(bm, w, face=None):
    """face(co, skin) -> rgb: optional face paint for vertices near the head (default: the old one)."""
    col = bm.loops.layers.color["Col"]
    for f in bm.faces:
        for l in f.loops:
            co, n = l.vert.co, l.vert.normal
            s = nh.smoothstep(0.35, 0.65, w[l.vert])
            hair = nh.lerp(FUR, FUR_SHEEN, max(0.0, noise.noise(Vector((co.x * 60, co.y * 60, co.z * 18)))) * 0.8)
            hair = nh.lerp(hair, FUR_SHEEN, 0.25 * max(0.0, n.z))
            skin = nh.lerp(SKIN, SKIN_DARK, 0.25 + 0.25 * noise.noise(co * 40.0))
            rel = co - HEAD_C
            if face is not None and rel.length < 0.26:
                skin = face(co, skin)
            elif rel.length < 0.23:
                # darker skin on the brow and around the eyes, paler muzzle
                if rel.z > 0.0 and rel.y < -0.05:
                    skin = nh.lerp(skin, SKIN_DARK, 0.6)
                if rel.z < -0.04:
                    skin = nh.lerp(skin, SKIN, 0.6)
            c = nh.lerp(hair, skin, s)
            l[col] = (c[0], c[1], c[2], 1.0)


# ---------------------------------------------------------------- crisp details

def details(tree):
    out = []

    def snap(p):
        hit, normal, _i, _d = tree.find_nearest(Vector(p))
        return hit, normal

    for sx in (-1, 1):
        # deep-set eyes under the brow
        hit, n = snap(h(sx * 0.037, -0.16, 0.014))
        e = hit - n * 0.002
        out.append((nh.ellipsoid(e, hr(0.019, 0.013, 0.016), subdivisions=2), EYE))
        out.append((nh.ellipsoid(e + n * 0.011, (0.008, 0.005, 0.008), subdivisions=1), PUPIL))
        # nostrils on the flat nose
        hit, n = snap(h(sx * 0.013, -0.22, -0.035))
        out.append((nh.ellipsoid(hit + n * 0.002, (0.008, 0.005, 0.006), subdivisions=1), NOSTRIL))
    # mouth: a long line across the wide muzzle
    line = []
    for t in (-1, -0.5, 0, 0.5, 1):
        hit, n = snap(h(t * 0.05, -0.23, -0.088 + 0.012 * t * t))
        line.append(hit + n * 0.002)
    out.append((nh.tube(line, [0.004, 0.0055, 0.006, 0.0055, 0.004], sides=5), (0.20, 0.12, 0.10)))
    # pale lower lip
    hit, n = snap(h(0, -0.20, -0.105))
    out.append((nh.ellipsoid(hit + n * 0.002, (0.038, 0.012, 0.01), subdivisions=2), LIP))
    # toenails on the big toes
    for sx in (-1, 1):
        hit, n = snap((sx * 0.13 * 1.32 - sx * 0.072, 0.105, 0.03))
        out.append((nh.ellipsoid(hit + n * 0.003, (0.009, 0.009, 0.004), subdivisions=1), NAIL))
    return out


# ---------------------------------------------------------------- the chimpanzee's own face (re-audit 2026-12-28)
# Measured on face photos (iNaturalist obs 106972358 three-quarter, 148628537 head-on; dossier refs):
# head-on, the face is a tall oval of bare dark grey-brown skin; a heavy, continuous brow ridge juts
# over deep sockets; the eyes face forward, about one eye-width apart, amber-brown with dark sclera;
# a short flat nose with small nostrils sits at the top of a big protruding muzzle (from the side the
# muzzle sticks out about as far as the brow, the long upper lip below the nose ~0.4 of the face height);
# a wide mouth line, a jutting chin; cheekbones under the eyes; big round ears level with the eyes,
# standing out. Fused on its own at a finer voxel so the sockets, brow and lips keep their shape.
FACE_SKIN = (0.20, 0.16, 0.135)     # dark grey-brown bare face (linear)
FACE_MUZZLE = (0.30, 0.24, 0.20)    # a little paler round the mouth
FACE_DARK = (0.08, 0.06, 0.05)     # sockets and creases
EYE_AMBER = (0.30, 0.16, 0.05)


def cranium_only():
    return [(nh.ellipsoid(h(0, 0.03, 0.03), hr(0.10, 0.11, 0.095), subdivisions=3), TAG_FUR)]


def chimp_head_parts():
    p = []
    # cranium (hair) and the neck stub that tucks into the body
    p.append((nh.ellipsoid(h(0, 0.03, 0.03), hr(0.105, 0.115, 0.10), subdivisions=4), TAG_FUR))
    p.append((nh.tube([h(0, 0.09, -0.04), h(0, 0.16, -0.06)], [0.085 * HEAD_S, 0.09 * HEAD_S], sides=16), TAG_FUR))
    # face plate: a tall bare oval
    p.append((nh.ellipsoid(h(0, -0.065, -0.01), hr(0.082, 0.058, 0.088), subdivisions=4), TAG_SKIN))
    # heavy brow ridge: a continuous shelf jutting over both sockets
    p.append((nh.tube([h(-0.080, -0.080, 0.040), h(-0.044, -0.114, 0.048), h(0, -0.118, 0.044),
                       h(0.044, -0.114, 0.048), h(0.080, -0.080, 0.040)],
                      [0.017 * HEAD_S, 0.020 * HEAD_S, 0.018 * HEAD_S, 0.020 * HEAD_S, 0.017 * HEAD_S],
                      sides=12, scale_xy=(1.0, 0.75)), TAG_SKIN))
    for sx in (-1, 1):
        # cheekbones under and outside the sockets
        p.append((nh.ellipsoid(h(sx * 0.055, -0.100, -0.024), hr(0.024, 0.024, 0.022), subdivisions=3), TAG_SKIN))
        # cheeks with a short fringe of hair at the sides of the face
        p.append((nh.ellipsoid(h(sx * 0.072, -0.02, -0.05), hr(0.030, 0.05, 0.045), subdivisions=3), TAG_FUR))
        ear = nh.ellipsoid((0, 0, 0), hr(0.013, 0.042, 0.050), subdivisions=3,
                           deform=lambda v: 1.0 - 0.25 * max(0.0, v.y) ** 2)
        nh.transform(ear, Matrix.Rotation(math.radians(sx * -30), 4, "Z"))
        nh.transform(ear, Matrix.Translation(h(sx * 0.118, 0.02, 0.010)))
        p.append((ear, TAG_SKIN))
    # nose bridge between the sockets, down to a short flat nose on top of the muzzle
    p.append((nh.ellipsoid(h(0, -0.122, 0.005), hr(0.016, 0.018, 0.032), subdivisions=3), TAG_SKIN))
    p.append((nh.ellipsoid(h(0, -0.150, -0.030), hr(0.026, 0.022, 0.020), subdivisions=3), TAG_SKIN))
    # big protruding muzzle: the long upper lip, the wide mouth, a jutting chin
    p.append((nh.ellipsoid(h(0, -0.128, -0.066), hr(0.068, 0.058, 0.050), subdivisions=4), TAG_SKIN))
    p.append((nh.ellipsoid(h(0, -0.170, -0.064), hr(0.060, 0.032, 0.040), subdivisions=3), TAG_SKIN))
    p.append((nh.ellipsoid(h(0, -0.158, -0.104), hr(0.050, 0.040, 0.026), subdivisions=3), TAG_SKIN))
    return p


def chimp_face_paint(co, skin):
    rel = (co - HEAD_C) / HEAD_S
    c = nh.lerp(FACE_SKIN, FACE_DARK, 0.25 + 0.25 * noise.noise(co * 60.0))
    # paler muzzle round the mouth and chin
    c = nh.lerp(c, FACE_MUZZLE, 0.7 * nh.smoothstep(-0.03, -0.07, rel.z) * nh.smoothstep(-0.10, -0.15, rel.y))
    # dark sockets under the brow
    for sx in (-1, 1):
        d = (rel - Vector((sx * 0.036, -0.112, 0.012))).length
        c = nh.lerp(c, FACE_DARK, 0.7 * nh.smoothstep(0.030, 0.014, d))
    # ears: a little paler and browner than the face
    if abs(rel.x) > 0.10:
        c = nh.lerp(c, (0.22, 0.15, 0.11), 0.6)
    return c


def chimp_face_details(tree):
    """Eyes set back in the sockets, nostrils, the mouth line and lower lip on the finer head."""
    out = []

    def snap(p):
        hit, normal, _i, _d = tree.find_nearest(Vector(p))
        return hit, normal

    for sx in (-1, 1):
        # eyeball sunk in the socket: only its front shows, under the brow
        e = h(sx * 0.036, -0.104, 0.012)
        out.append((nh.ellipsoid(e, hr(0.016, 0.014, 0.014), subdivisions=3), (0.05, 0.035, 0.03)))
        out.append((nh.ellipsoid(e + Vector((0, -0.012, 0.0)) * HEAD_S, hr(0.0085, 0.004, 0.0085), subdivisions=2),
                    EYE_AMBER))
        out.append((nh.ellipsoid(e + Vector((0, -0.0145, 0.0)) * HEAD_S, hr(0.0045, 0.002, 0.0045), subdivisions=1),
                    PUPIL))
        hit, n = snap(h(sx * 0.012, -0.172, -0.032))
        out.append((nh.ellipsoid(hit + n * 0.001, hr(0.007, 0.004, 0.005), subdivisions=2), (0.03, 0.02, 0.02)))
    line = []
    for t in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1):
        hit, n = snap(h(t * 0.054, -0.205, -0.088 - 0.004 * t * t))
        line.append(hit + n * 0.0015)
    out.append((nh.tube(line, [0.003] + [0.0045] * 5 + [0.003], sides=6), (0.04, 0.03, 0.025)))
    return out


def build_head():
    hb = nh.MeshBuilder()
    for bm, tag in chimp_head_parts():
        hb.add(bm, tag)
    head = hb.fuse(voxel=0.0045, smooth=4, smooth_factor=0.5, max_tris=4200)
    head.normal_update()
    w = skin_weight(head)
    shaggy(head, w)
    paint(head, w, face=chimp_face_paint)
    return head


def build():
    body = nh.MeshBuilder()
    for bm, tag in body_parts(head=cranium_only):
        body.add(bm, tag)
    fused = body.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5, max_tris=CHIMP_BODY_TRIS)
    fused.normal_update()
    w = skin_weight(fused)
    shaggy(fused, w)
    paint(fused, w)
    tree = BVHTree.FromBMesh(fused)
    head = build_head()
    htree = BVHTree.FromBMesh(head)
    mb = nh.MeshBuilder()
    extra = toe_nails(tree) + chimp_face_details(htree)
    mb.add(fused)
    mb.add(head)
    for bm, c in extra:
        mb.add(bm, c)
    obj = mb.to_object("Chimpanzee", roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


def toe_nails(tree):
    out = []
    for sx in (-1, 1):
        hit, n, _i, _d = tree.find_nearest(Vector((sx * 0.13 * 1.32 - sx * 0.072, 0.105, 0.03)))
        out.append((nh.ellipsoid(hit + n * 0.003, (0.009, 0.009, 0.004), subdivisions=1), NAIL))
    return out


def build_rest():
    body = nh.MeshBuilder()
    for bm, tag in body_parts_rest(head=cranium_only):
        body.add(bm, tag)
    fused = body.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5, max_tris=CHIMP_BODY_TRIS)
    fused.normal_update()
    w = skin_weight(fused)
    shaggy(fused, w)
    paint(fused, w)
    tree = BVHTree.FromBMesh(fused)
    head = build_head()
    htree = BVHTree.FromBMesh(head)
    mb = nh.MeshBuilder()
    extra = toe_nails_rest(tree) + chimp_face_details(htree)
    mb.add(fused)
    mb.add(head)
    for bm, c in extra:
        mb.add(bm, c)
    obj = mb.to_object("ChimpanzeeRest", roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


CHIMP_BODY_TRIS = 8500   # the face (build_head) has its own ~4200


if __name__ == "__main__":
    if REST:
        nh.run(build_rest, "ChimpanzeeRest", ground=(0.40, 0.48, 0.28), views=((35, 20), (-90, 8), (10, 10), (20, 60)))
    else:
        nh.run(build, "Chimpanzee", ground=(0.40, 0.48, 0.28), views=((35, 20), (-90, 8), (10, 10), (20, 60)))
