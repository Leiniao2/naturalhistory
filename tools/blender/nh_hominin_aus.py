"""
Shared builder for the australopith-grade hominin models (Orrorin, A. africanus, Paranthropus):
re-uses the A. afarensis model (australopithecus_afarensis.py) with a different stature, colours,
braincase size and, for Paranthropus, a sagittal crest, flaring cheekbones and a heavy jaw.

Faces -Y, pivot on the ground.
"""

import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import australopithecus_afarensis as A  # noqa: E402
import nh_model as nh  # noqa: E402


def run(name, stature, hair, skin, face, brain=1.0, crest=0.0, cheeks=0.0, jaw=0.0, hip=None, hair_tip=None):
    A.NAME = name
    A.S = stature
    A.HAIR = hair
    A.HAIR_TIP = hair_tip or tuple(min(1.0, c * 1.9) for c in hair)
    A.SKIN = skin
    A.FACE = face
    if hip:
        A.HIP = hip
    orig = A.metaball_mesh

    def patched(elems, res, max_tris):
        elems = list(elems)
        c0 = elems[0][0]
        R = elems[0][2]
        k = A.HSC

        def at(dx, dy, dz):
            return c0 + R @ (Vector((dx, dy, dz)) * k)

        for i in range(0, 5):   # braincase, occiput, temples, frontal
            c, ax, r, neg = elems[i]
            elems[i] = (c, tuple(a * brain for a in ax), r, neg)
        if crest > 0:   # sagittal crest: a ridge of bone and muscle along the top of the skull
            elems.append((at(0, 0.0, 0.046 * brain), tuple(a * k for a in (0.006 * crest + 0.004, 0.056, 0.022 * crest + 0.004)), R, False))
            for sx in (-1, 1):   # the big temporalis muscle bulging under it
                elems.append((at(sx * 0.036 * brain, 0.0, 0.012), tuple(a * k for a in (0.013, 0.040, 0.026)), R, False))
        if cheeks > 0:   # flaring cheekbones for the huge chewing muscles
            for sx in (-1, 1):
                elems.append((at(sx * (0.040 + 0.008 * cheeks), -0.050, -0.040), tuple(a * k for a in (0.010 + 0.004 * cheeks, 0.024, 0.024)), R, False))
        if jaw > 0:     # deep, heavy jaw
            elems.append((at(0, -0.056, -0.104), tuple(a * k for a in (0.034 + 0.006 * jaw, 0.032, 0.018 + 0.008 * jaw)), R, False))
            for sx in (-1, 1):
                elems.append((at(sx * 0.034, -0.040, -0.098), tuple(a * k for a in (0.014, 0.026, 0.022 + 0.008 * jaw)), R, False))
        return orig(elems, res, max_tris)

    A.metaball_mesh = patched
    kw = dict(ground=(0.45, 0.42, 0.30), views=((35, 15), (-90, 5), (0, 5)))
    nh.run(A.build, name, **kw)
