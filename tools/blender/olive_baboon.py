"""
Procedural low-poly olive baboon (Papio anubis) for map colonies.

A male walking on all fours: long arms and legs of similar length, a fuller
shoulder mane, a long dog-like dark muzzle under a heavy brow with close-set
eyes, olive-grey grizzled fur, dark hands and feet, the tail raised at the base
then "broken" and drooping, and a small pinkish-grey rump pad.
Faces -Y, pivot on the ground.

--female: the female (OliveBaboonFemale.fbx, species.json femaleModel), drawn at the male's scale
beside him: about half his weight (FEMALE_SCALE linear), no shoulder mane, a shorter muzzle.

Usage:
  blender --background --python tools/blender/olive_baboon.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/OliveBaboon.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

FUR = (0.43, 0.39, 0.27)        # olive-grey-brown
FUR_DARK = (0.30, 0.28, 0.19)
FUR_LIGHT = (0.66, 0.62, 0.46)  # grizzled tips
SKIN = (0.29, 0.27, 0.27)       # dark grey-charcoal bare skin: muzzle, face, hands, feet
SKIN_LIGHT = (0.42, 0.39, 0.37)
NOSE = (0.17, 0.16, 0.16)
MOUTH = (0.06, 0.05, 0.05)
EYE = (0.42, 0.26, 0.09)
PUPIL = (0.03, 0.02, 0.02)
PAD = (0.62, 0.48, 0.48)        # rump callosities

SEED = 5
FEMALE = "--female" in sys.argv
FEMALE_SCALE = 0.80  # females ~14 kg vs ~24 kg, head-body ~60 vs ~75 cm
NAME = "OliveBaboonFemale" if FEMALE else "OliveBaboon"


def fur(darken=0.0, lighten=0.0):
    """Olive with a fine grizzled salt-and-pepper speckle; slightly darker underneath."""
    def color(co, n):
        c = nh.lerp(FUR, FUR_DARK, nh.smoothstep(-0.2, -0.9, n.z) * 0.5 + darken)
        c = nh.lerp(c, FUR_LIGHT, lighten)
        g = noise.noise(co * 61.0) + 0.5 * noise.noise(co * 137.0)  # fine grain, no large patches
        return nh.lerp(c, FUR_LIGHT if g > 0 else FUR_DARK, min(0.5, abs(g) * 0.6))
    return color


def lumpy(amount, freq=3.0):
    return lambda n: 1.0 + amount * noise.noise(n * freq + Vector((2.0, 7.0, 1.0)))


def body():
    # Shoulders higher and fuller than the narrow hips
    def deform(n):
        k = 1.0 + 0.10 * max(0.0, -n.y)
        if n.z < 0:
            k *= 1.0 - 0.15 * (-n.z) * (1.0 - abs(n.y))
        return k * lumpy(0.04, 5.0)(n)
    return nh.uv_ellipsoid((0, 0.04, 0.55), (0.17, 0.40, 0.19), segments=28, rings=16, deform=deform)


def hand(x, y, z_len=0.1):
    """Dark palm walking on its fingers, with knuckle bumps."""
    parts = [(nh.ellipsoid((x, y - 0.02, 0.03), (0.045, 0.065, 0.03), subdivisions=2), SKIN)]
    for t in (-1, 0, 1):
        parts.append((nh.ellipsoid((x + t * 0.022, y - 0.08, 0.022), (0.016, 0.022, 0.02), subdivisions=1), SKIN))
    return parts


def foot(x, y):
    """Long dark foot, heel back, toes forward."""
    parts = [(nh.ellipsoid((x, y - 0.04, 0.03), (0.045, 0.09, 0.03), subdivisions=2), SKIN)]
    for t in (-1, 0, 1):
        parts.append((nh.ellipsoid((x + t * 0.022, y - 0.13, 0.02), (0.016, 0.024, 0.018), subdivisions=1), SKIN))
    return parts


def arm(x, y, stride):
    # long straight arm, slightly bowed at the elbow, wrist bent so the hand lies flat
    pts = [(x, y, 0.62), (x * 1.08, y + 0.03, 0.36), (x * 1.08, y + stride, 0.12), (x * 1.08, y + stride - 0.01, 0.05)]
    parts = [(nh.ellipsoid((x * 0.95, y + 0.02, 0.54), (0.09, 0.12, 0.16), subdivisions=2), fur()),  # shoulder
             (nh.tube(pts, [0.088, 0.068, 0.052, 0.04], sides=14), fur(0.1))]
    parts += hand(x * 1.08, y + stride)
    return parts


def leg(x, y, stride):
    # thigh forward, knee bent, shin back to the ankle
    pts = [(x, y, 0.55), (x * 1.05, y - 0.10, 0.34), (x * 1.08, y + 0.06 + stride, 0.10), (x * 1.08, y + 0.07 + stride, 0.05)]
    parts = [(nh.ellipsoid((x * 0.9, y + 0.02, 0.48), (0.10, 0.16, 0.17), subdivisions=2), fur()),  # thigh
             (nh.tube(pts, [0.09, 0.062, 0.046, 0.038], sides=14), fur(0.1))]
    parts += foot(x * 1.08, y + 0.07 + stride)
    return parts


def mane(rng):
    """Fuller, shaggier fur over the shoulders and neck, flowing back over the forequarters."""
    col = fur(lighten=0.25)
    parts = [(nh.ellipsoid((0, -0.20, 0.66), (0.23, 0.31, 0.19), subdivisions=3, deform=lumpy(0.10, 4.0)), col)]
    for i in range(8):
        a = rng.uniform(-1.2, 1.2)
        p = (math.sin(a) * 0.18, rng.uniform(-0.40, -0.05), 0.62 + math.cos(a) * 0.1)
        r = rng.uniform(0.055, 0.08)
        parts.append((nh.ellipsoid(p, (r, r * 1.6, r), subdivisions=2, deform=lumpy(0.15, 5.0)), col))
    return parts


def oriented(center, radii, pitch=0.0, segments=20, rings=12, deform=None):
    """UV ellipsoid pitched about X (degrees, + raises the front end) and moved to center."""
    bm = nh.uv_ellipsoid((0, 0, 0), radii, segments=segments, rings=rings, deform=deform)
    nh.transform(bm, Matrix.Rotation(math.radians(-pitch), 4, "X"))
    nh.transform(bm, Matrix.Translation(Vector(center)))
    return bm


HY, HZ = -0.56, 0.67          # cranium centre
MUZZLE_PITCH = -36            # the long muzzle slopes down from the brow
MUZZLE_LEN = 0.20 if FEMALE else 0.27  # brow to nose tip, ~0.55 of the head length (dog-like); shorter in females


def muzzle_axis():
    d = Vector((0, -math.cos(math.radians(-MUZZLE_PITCH)), -math.sin(math.radians(-MUZZLE_PITCH))))
    base = Vector((0, HY - 0.09, HZ + 0.005))  # the nasal bridge runs straight on from the brow
    return base, base + d * MUZZLE_LEN


def face_skin(co, n):
    return nh.lerp(SKIN, SKIN_LIGHT, 0.35 * max(0.0, n.z))


def head_parts():
    """(fused parts, crisp details). Baboon face: a small rounded braincase, a heavy furred brow,
    close-set forward eyes in dark bare skin, and a long deep muzzle with flat, ridged sides
    sloping down to a blunt nose flush with the tip."""
    fuse, detail = [], []
    fuse.append((oriented((0, HY + 0.01, HZ + 0.02), (0.115, 0.13, 0.105)), fur(lighten=0.1)))      # braincase
    for s in (-1, 1):                                                                              # cheek fur
        fuse.append((oriented((s * 0.08, HY + 0.0, HZ - 0.03), (0.045, 0.07, 0.055),
                              deform=lumpy(0.10, 4.0)), fur(lighten=0.2)))
    # bare dark face plate around the eyes, between brow and muzzle root
    fuse.append((oriented((0, HY - 0.085, HZ + 0.0), (0.082, 0.05, 0.058)), face_skin))
    # heavy brow ridge (furred on top)
    # an arch over each eye, dipping a little at the glabella
    fuse.append((nh.tube([(-0.074, HY - 0.092, HZ + 0.040), (-0.040, HY - 0.118, HZ + 0.056), (0, HY - 0.124, HZ + 0.050),
                          (0.040, HY - 0.118, HZ + 0.056), (0.074, HY - 0.092, HZ + 0.040)],
                         [0.012, 0.016, 0.014, 0.016, 0.012], sides=10), face_skin))
    base, tip = muzzle_axis()
    mid = (base + tip) / 2

    def taper(n):  # deep and narrow; narrower and shallower toward the nose
        k = 1.0 - 0.16 * max(0.0, -n.y)
        if abs(n.x) > 0.5:
            k *= 0.94          # flat sides
        return k
    fuse.append((oriented(mid + Vector((0, 0.01, -0.025)), (0.068, MUZZLE_LEN * 0.56, 0.068), pitch=MUZZLE_PITCH, segments=24, rings=14,
                          deform=taper), face_skin))
    for s in (-1, 1):  # maxillary ridges along the upper sides of the muzzle
        a, b = base.lerp(tip, 0.15), base.lerp(tip, 0.75)
        fuse.append((nh.tube([a + Vector((s * 0.056, 0, 0.024)), b + Vector((s * 0.044, 0, 0.020))], [0.015, 0.009],
                             sides=8), face_skin))
    # lower jaw, set back under the muzzle
    jaw_a, jaw_b = base + Vector((0, 0.02, -0.07)), base.lerp(tip, 0.85) + Vector((0, 0, -0.05))
    fuse.append((nh.tube([jaw_a, jaw_b], [0.045, 0.026], sides=10), face_skin))
    # blunt nose at the tip, slightly upturned, with two nostrils facing forward
    detail.append((oriented(tip + Vector((0, 0.02, -0.012)), (0.038, 0.017, 0.026), pitch=MUZZLE_PITCH), NOSE))
    for s in (-1, 1):
        detail.append((nh.ellipsoid(tip + Vector((s * 0.017, 0.006, -0.016)), (0.008, 0.005, 0.007), subdivisions=1), MOUTH))
        line = [base.lerp(tip, t) + Vector((s * 0.04 * (1.1 - t), 0, -0.05 + 0.012 * t)) for t in (0.15, 0.5, 0.88)]
        detail.append((nh.tube(line, [0.004, 0.004, 0.003], sides=4), MOUTH))
        # close-set amber eyes, forward-facing, sunk under the brow
        e = Vector((s * 0.034, HY - 0.117, HZ + 0.026))
        detail.append((nh.ellipsoid(e, (0.014, 0.009, 0.011), subdivisions=2), EYE))
        detail.append((nh.ellipsoid(e + Vector((0, -0.0075, 0)), (0.007, 0.003, 0.007), subdivisions=1), PUPIL))
        # small ears mostly hidden in the fur
        fuse.append((oriented((s * 0.105, HY + 0.05, HZ + 0.05), (0.018, 0.028, 0.03)), SKIN_LIGHT))
    return fuse, detail


def tail_parts():
    # raised at the base, sharply "broken", then hanging down
    pts = [(0, 0.40, 0.60), (0, 0.48, 0.70), (0, 0.55, 0.76), (0, 0.61, 0.74),
           (0, 0.65, 0.62), (0, 0.67, 0.46), (0, 0.66, 0.34)]
    parts = [(nh.tube(pts, [0.04, 0.035, 0.03, 0.028, 0.025, 0.022, 0.0], sides=8), fur(0.1))]
    # small pinkish-grey rump pads
    for s in (-1, 1):
        parts.append((nh.ellipsoid((s * 0.035, 0.435, 0.50), (0.04, 0.025, 0.05), subdivisions=2), PAD))
    return parts


def build():
    rng = random.Random(SEED)
    fb = nh.MeshBuilder()
    fb.add(body(), fur())
    # walking: left-front and right-hind forward
    for p in arm(-0.11, -0.28, -0.10) + arm(0.11, -0.28, 0.06) + leg(-0.11, 0.30, 0.06) + leg(0.11, 0.30, -0.08):
        fb.add(*p)
    fb.add(nh.tube([(0, -0.30, 0.63), (0, -0.50, HZ)], [0.10, 0.085], sides=12), fur())  # neck
    fuse, detail = head_parts()
    # females have no mane: a plain shoulder and nape blend instead, so the neck has no step
    shoulders = [(nh.ellipsoid((0, -0.30, 0.62), (0.15, 0.27, 0.12), subdivisions=3), fur()),
                 (nh.ellipsoid((0, -0.46, HZ), (0.09, 0.12, 0.10), subdivisions=2), fur())]
    for p in (shoulders if FEMALE else mane(rng)) + fuse + tail_parts():
        fb.add(*p)
    fused = fb.fuse(voxel=0.0075, smooth=4, smooth_factor=0.5, max_tris=14000)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for p in detail:
        mb.add(*p)
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    if FEMALE:
        obj.data.transform(Matrix.Scale(FEMALE_SCALE, 4))
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.55, 0.50, 0.30), views=((35, 25), (-90, 8), (20, 65)))
