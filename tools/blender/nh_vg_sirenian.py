"""
Shared builder for the swimming sirenians added by the video-gap pass (prefix `pinniped`):
a parameterised variant of metaxytherium_floridanum.py (same spine sweep, flipper and crescent
fluke helpers) with its own snout bend, girth, flipper/fluke scale, tusks and colours.
Faces -Y, pivot at the body centre.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import metaxytherium_floridanum as M  # noqa: E402
import delphinus_delphis as dd  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

IVORY = (0.90, 0.86, 0.74)
_ORIG = {k: list(getattr(M, k)) for k in ("HALF_W", "HALF_H_TOP", "HALF_H_BOT")}


def configure(P):
    M.SNOUT_BEND = math.radians(P["bend"])
    M._SPINE = M._spine_table()
    sw = P.get("girth", lambda q: 1.0)
    sh = P.get("height", sw)
    M.HALF_W = [(q, v * sw(q)) for q, v in _ORIG["HALF_W"]]
    M.HALF_H_TOP = [(q, v * sh(q)) for q, v in _ORIG["HALF_H_TOP"]]
    M.HALF_H_BOT = [(q, v * sh(q)) for q, v in _ORIG["HALF_H_BOT"]]
    M.BACK, M.FLANK, M.BELLY, M.DISC, M.SCAR = P["back"], P["flank"], P["belly"], P["disc"], P.get("scar", M.SCAR)


def _scale_about(bm, c, s):
    c = Vector(c)
    nh.transform(bm, Matrix.Translation(c) @ Matrix.Diagonal((s[0], s[1], s[2], 1.0)) @ Matrix.Translation(-c))
    return bm


def build_model(P):
    def build():
        import nh_cre_core as cc
        from mathutils.bvhtree import BVHTree
        configure(P)
        parts = nh.MeshBuilder()
        grey = (0.5, 0.5, 0.5)
        parts.add(M.sweep(150, 48), grey)
        if P.get("disc_lobes", True):
            for m in M.mouth_parts():
                parts.add(m, grey)
        fk = P.get("fluke", 1.0)
        if fk > 0:
            fl = M.flukes()
            _scale_about(fl, (0, 0.65, M.dd._interp(M.CENTER_Z, M.Q1)), (fk, fk * P.get("fluke_len", 1.0), 1.0))
            parts.add(fl, grey)
        else:   # a plain tapering tail instead of a fluke
            z0 = dd._interp(M.CENTER_Z, M.Q1)
            parts.add(nh.tube([(0, 0.55, z0), (0, 0.80, z0 - 0.01), (0, 1.00, z0 - 0.03)], [0.08, 0.055, 0.0], sides=12,
                              scale_xy=(1.0, 0.7)), grey)
        for sg in (-1, 1):
            f = M.flipper(sg)
            _scale_about(f, (sg * 0.2, -0.60, -0.1), (P.get("flip", 1.0),) * 3)
            parts.add(f, grey)
        fused = parts.fuse(voxel=0.008, smooth=6, smooth_factor=0.5)
        M.sculpt(fused)
        fused = cc.decimate(fused, 13000)
        M.eye_sockets(fused, M.eye_spots(BVHTree.FromBMesh(fused)))
        tree = BVHTree.FromBMesh(fused)
        mb = nh.MeshBuilder()
        mb.add(fused.copy(), M.body_color)
        M.details(mb, tree)
        fused.free()
        tus = P.get("tusk")
        if tus:
            ln, r = tus
            c, fwd, up = M._disc_frame(-0.965)
            for sx in (-1, 1):
                p0 = c + Vector((sx * 0.045, 0, 0)) + fwd * 0.05
                p1 = p0 + fwd * ln * 0.55 + Vector((sx * 0.004, 0, 0))
                p2 = p0 + fwd * ln + Vector((sx * 0.008, 0, 0)) - up * ln * 0.12
                mb.add(nh.tube([tuple(p0), tuple(p1), tuple(p2)], [r, r * 0.8, r * 0.25], sides=8), IVORY)
        obj = mb.to_object(P["name"], roughness=0.6)
        vs = obj.data.vertices
        lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
        hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
        c = (lo + hi) / 2
        for v in vs:
            v.co -= c
        return obj
    nh.run(build, P["name"], background=(0.05, 0.22, 0.32), views=((35, 25), (-90, 5), (0, 80)))
