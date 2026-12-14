"""
Procedural Phacops latifrons for the map: the classic Middle Devonian phacopid trilobite
(Eifelian-Givetian, about 393-383 million years ago), abundant in the Eifel hills of
Germany and also known from Morocco, Spain and Bolivia; usually 4-6 cm long.

The best-known schizochroal eye of any trilobite: each big kidney-shaped eye carries
dozens of separate, large calcite lenses in vertical rows. The cephalon is dominated by
a huge, tuberculate glabella swelling forward over the front margin; the genal angles
are rounded (no spines), the thorax has 11 segments and the pygidium is small and
rounded. Phacops is famous for being found tightly enrolled, like a pill-bug.

Built on nh_dev_trilobite.Body (shared with Walliserops/Dicranurus) but with a local,
Phacops-only height field and eyes (model-iterate 2026-12): a strongly vaulted shell
(height/length ~0.3, not a flat slab), a huge pear-shaped glabella that is the highest
point of the animal, pleural furrows, pygidial axial rings, and tall kidney-shaped eyes
whose outward-facing visual surface is studded with ~50 domed lenses in vertical files
(not beads on stalks). Colours are unknown: dark grey-brown with a warmer glabella.
Faces -Y, pivot at the body centre (Swim style, like the other trilobites).

Usage:
  blender --background --python tools/blender/phacops_latifrons.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhacopsLatifrons.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_dev_trilobite as tri  # noqa: E402

SPEC = tri.Spec(
    name="PhacopsLatifrons",
    ceph_frac=0.36, pyg_frac=0.15, ceph_w=0.53, thorax_w=0.48, pyg_w=0.36,
    dome=0.30, glabella=0.12, glabella_w=0.27, eye_size=1.0, eye_x=0.60, eye_h=0.0,
    tubercles=0.45, rows_ceph=30, rows_seg=4, rows_pyg=12, cols=38,
    shell=(0.27, 0.25, 0.23), shell_light=(0.55, 0.51, 0.45), axis=(0.42, 0.34, 0.26),
    groove=(0.12, 0.10, 0.08), under=(0.38, 0.32, 0.26),
    lens=(0.10, 0.09, 0.09), lens_light=(0.55, 0.53, 0.50),
)

EYE_RX, EYE_RY, EYE_H = 0.088, 0.12, 0.085   # eye half-width, half-length, wall height


class PhacopsBody(tri.Body):
    def eye_centres(self):
        cl = self.y_ceph - self.y_front
        ey = self.y_ceph - 0.30 * cl
        ex = 0.34
        return [(-ex, ey), (ex, ey)]

    def eyes(self):
        return self.eye_centres()

    def half_width(self, y):
        w = super().half_width(y)
        if y < self.y_ceph:  # rounded genal angles blending into the thorax (no step)
            t = (self.y_ceph - y) / (self.y_ceph - self.y_front)
            w -= (self.s.ceph_w - self.s.thorax_w) * max(0.0, 1.0 - t / 0.16) ** 2
        return w

    def groove(self, y):
        g = super().groove(y)
        if y > self.y_pyg:  # pygidial axial rings / pleural ribs, fading back
            t = (y - self.y_pyg) / (self.y_back - self.y_pyg)
            f = t * 6.0
            d = min(f - math.floor(f), 1.0 - (f - math.floor(f)))
            g = max(g, 0.7 * (1.0 - t) * math.exp(-(d / 0.16) ** 2))
        return g

    def envelope(self, y):
        v = abs(y) / (self.s.length / 2)
        if y < 0:  # blunt, high front: the glabella bulges over the anterior margin
            return max(0.0, 1.0 - v ** 9) ** 0.4
        return super().envelope(y)

    def height(self, x, y):
        s = self.s
        w = self.half_width(y)
        u = min(1.0, abs(x) / w)
        env = self.envelope(y)
        h = s.dome * (1.0 - u ** 2) ** 0.55 * env
        aw = self.axis_width(y)
        if y < self.y_ceph:
            t = (self.y_ceph - y) / (self.y_ceph - self.y_front)
            # huge pear-shaped glabella, highest in its front half, steep in front
            g = s.glabella * (0.3 + 0.7 * math.sin(math.pi * min(1.0, 0.12 + t * 0.92)) ** 0.45 * nh.smoothstep(0.0, 0.4, t))
            h += g * math.exp(-(x / aw) ** 4)
            h -= 0.022 * math.exp(-((abs(x) - aw * 1.04) / 0.022) ** 2)            # axial furrow
            h -= 0.016 * math.exp(-((t - 0.10) / 0.035) ** 2) * math.exp(-(x / aw) ** 4)  # occipital furrow
            h -= 0.010 * math.exp(-((u - 0.88) / 0.04) ** 2) * (1.0 - math.exp(-(x / aw) ** 4))  # border furrow
        elif aw > 0:
            h += 0.05 * math.exp(-(x / aw) ** 4) * env ** 0.5
            h -= 0.018 * math.exp(-((abs(x) - aw * 1.08) / 0.03) ** 2)
            p = self.phase(y)
            if p is not None and y < self.y_pyg:  # pleural furrow along each pleura
                h -= 0.010 * math.exp(-((p - 0.5) / 0.12) ** 2) * nh.smoothstep(1.1, 1.4, abs(x) / aw) * (1.0 - u)
        h -= 0.014 * self.groove(y) * (1.0 - 0.4 * u)
        return h

    def color(self, co, n):
        c = super().color(co, n)
        if co.y < self.y_ceph and n.z > -0.3:  # granulated glabella: warmer, speckled
            aw = self.axis_width(co.y)
            k = math.exp(-(co.x / aw) ** 4)
            c = nh.lerp(c, (0.40, 0.33, 0.26), 0.4 * k)
        return c


def eye_point(body, cx, cy, ztop, sx, a, v):
    """Point on the eye wall: a is the angle round the kidney (0 = straight out), v 0..1 up the wall.
    The inner (glabellar) side is flattened; the wall leans inward toward the palpebral lobe."""
    ca, sa = math.cos(a), math.sin(a)
    rx = EYE_RX * (1.0 if ca >= 0 else 0.45)
    k = 1.0 - 0.30 * v
    x, y = cx + sx * rx * ca * k, cy + EYE_RY * sa * k
    zb = body.height(cx + sx * rx * ca, cy + EYE_RY * sa) - 0.012
    return Vector((x, y, zb + (ztop - zb) * v))


def eye_mesh(body, cx, cy, sx, n_a=36, n_v=6):
    z0 = body.height(cx, cy) + EYE_H
    bm = bmesh.new()
    rings = []
    for i in range(n_v + 1):
        v = i / n_v
        rings.append([bm.verts.new(eye_point(body, cx, cy, z0, sx, 2 * math.pi * j / n_a, v)) for j in range(n_a)])
    for i in range(n_v):
        for j in range(n_a):
            bm.faces.new([rings[i][j], rings[i][(j + 1) % n_a], rings[i + 1][(j + 1) % n_a], rings[i + 1][j]])
    # palpebral lobe: a low dome closing the top
    top = Vector((cx - sx * 0.01, cy, z0 + 0.02))
    c = bm.verts.new(top)
    mid = []
    for j in range(n_a):
        p = rings[-1][j].co
        mid.append(bm.verts.new(p.lerp(top, 0.5) + Vector((0, 0, 0.012))))
    for j in range(n_a):
        bm.faces.new([rings[-1][j], rings[-1][(j + 1) % n_a], mid[(j + 1) % n_a], mid[j]])
        bm.faces.new([mid[j], mid[(j + 1) % n_a], c])
    axis = Vector((cx, cy, 0))
    for f in bm.faces:  # open-bottomed shell: orient by hand (walls out, lobe up)
        c = f.calc_center_median()
        out = Vector((0, 0, 1)) if c.z > z0 + 0.001 else Vector((c.x - axis.x, c.y - axis.y, 0)).normalized()
        f.normal_update()
        if f.normal.dot(out) < 0:
            f.normal_flip()
    return bm, z0


def lens(p, n, r):
    """A low domed lens (18 tris) set into the visual surface."""
    n = n.normalized()
    t1 = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
    t2 = n.cross(t1)
    bm = bmesh.new()
    base = p - n * r * 0.3
    ring0 = [bm.verts.new(base + (t1 * math.cos(2 * math.pi * k / 6) + t2 * math.sin(2 * math.pi * k / 6)) * r)
             for k in range(6)]
    ring1 = [bm.verts.new(p + n * r * 0.35 + (t1 * math.cos(2 * math.pi * (k + 0.5) / 6)
                                                + t2 * math.sin(2 * math.pi * (k + 0.5) / 6)) * r * 0.72)
             for k in range(6)]
    apex = bm.verts.new(p + n * r * 0.62)
    for k in range(6):
        bm.faces.new([ring0[k], ring0[(k + 1) % 6], ring1[k]])
        bm.faces.new([ring0[(k + 1) % 6], ring1[(k + 1) % 6], ring1[k]])
        bm.faces.new([ring1[k], ring1[(k + 1) % 6], apex])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:  # make sure they face outward
        if f.normal.dot(n) < -0.2:
            f.normal_flip()
    return bm


def build():
    s = SPEC
    body = PhacopsBody(s)
    mb = nh.MeshBuilder()
    mb.add(body.shell(), body.color)
    for sx in (-1, 1):
        cx, cy = body.eye_centres()[0 if sx < 0 else 1]
        ebm, z0 = eye_mesh(body, cx, cy, sx)
        mb.add(ebm, lambda co, n, zt=z0: s.shell if co.z > zt - 0.004 else s.lens)
        # lenses in vertical files on the outward-facing visual surface (kidney crescent)
        n_files = 13
        for fi in range(n_files):
            a = math.radians(-78 + 156 * fi / (n_files - 1))
            rows = max(3, round(6 - 3 * abs(a) / math.radians(78)))
            for ri in range(rows):
                v = 0.14 + 0.72 * (ri + (0.5 if fi % 2 else 0.0)) / (rows + 0.5)
                p = eye_point(body, cx, cy, z0, sx, a, v)
                da = eye_point(body, cx, cy, z0, sx, a + 0.02, v) - eye_point(body, cx, cy, z0, sx, a - 0.02, v)
                dv = eye_point(body, cx, cy, z0, sx, a, v + 0.02) - eye_point(body, cx, cy, z0, sx, a, v - 0.02)
                nrm = da.cross(dv) * sx
                if nrm.dot(Vector((sx * math.cos(a), math.sin(a), 0))) < 0:
                    nrm = -nrm
                mb.add(lens(p, nrm, 0.0105),
                       lambda co, n, c=p: s.lens_light if n.z > 0.55 else s.lens)
        # antennae and short leg tips just showing under the pleurae
        yf = body.y_front
        mb.add(nh.tube([(sx * 0.06, yf + 0.06, -0.02), (sx * 0.12, yf - 0.04, -0.018),
                        (sx * 0.22, yf - 0.12, -0.012)], [0.010, 0.008, 0.0], sides=5), s.groove)
        for k in range(s.segments):
            y = body.y_ceph + body.seg * (k + 0.5)
            w = body.half_width(y)
            mb.add(nh.tube([(sx * (w - 0.08), y, -0.03), (sx * (w - 0.005), y + 0.02, -0.05)],
                           [0.010, 0.0], sides=4), s.leg)
    obj = mb.to_object(s.name, roughness=0.5)
    vs = obj.data.vertices
    xs, ys, zs = [v.co.x for v in vs], [v.co.y for v in vs], [v.co.z for v in vs]
    off = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(build, "PhacopsLatifrons", views=((30, 40), (0, 85), (-90, 12), (150, 30)))
