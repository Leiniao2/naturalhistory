"""
Procedural Mastotermes electrodominicus (Miocene amber of the Dominican
Republic) for map colonies: an extinct giant termite preserved in amber.

A worker of the most primitive living termite family, whose only surviving
member is Australia's giant northern termite: a soft, pale, cockroach-like
body broadly joined to a long, banded abdomen, a big rounded cream-yellow head
with strong biting mandibles and straight, bead-like antennae, no eyes to
speak of. Built on nh_ant.py's worker (termites are not ants, but share the
layout); the Termite subclass below swaps the ant gaster for a broadly joined,
blunt-fronted abdomen with the gut showing through, and the thorax is three
flat broad plates instead of an ant's humped mesosoma. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mastotermes_electrodominicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MastotermesElectrodominicus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402
import nh_ant  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

# worker colours (CSIRO photos of M. darwiniensis): cream-yellow head, milky
# translucent body with the brown wood-filled gut showing through the abdomen
HEAD = (0.90, 0.76, 0.46)
BODY = (0.93, 0.90, 0.81)
BAND = (0.82, 0.77, 0.66)
GUT = (0.58, 0.48, 0.38)
LEG = (0.91, 0.87, 0.76)

PARAMS = dict(
    base=0.085,
    head_w=0.118, head_l=0.130, head_h=0.088, head_heart=0.0, head_pitch=10.0, head_z=0.085,
    neck=0.92,
    eye_r=0.004, eye_y=-0.10,
    mandible=1.0, mandible_teeth=3,
    scape=0.05, funiculus=0.34, fun_segs=18, club_segs=0, ant_r=0.0095,
    scape_dir=(0.6, -0.7, 0.35), fun_dir=(0.40, -0.88, 0.05), fun_dir2=(0.60, -0.70, -0.30),
    # thorax: three flat, broad plates (saddle-shaped pronotum, meso-, metanotum), no ant hump
    meso_len=0.26, meso_h=0.150, meso_w=1.45, groove=0.0, legs=0.82, knee_rise=0.065, leg_r=0.0145,
    meso_profile=((0.0, 0.55), (0.10, 0.92), (0.28, 0.96), (0.37, 0.72), (0.50, 0.94), (0.64, 0.98),
                  (0.72, 0.76), (0.86, 1.02), (1.0, 1.0)),
    waist="hidden",
    # abdomen: broadly joined to the thorax (no waist), fat oval, ten tergites
    gaster_l=0.295, gaster_w=0.165, gaster_h=0.112, gaster_tilt=1.0, gaster_bands=9,
    sting=False,
    head_col=HEAD, meso_col=BODY, waist_col=BODY, gaster_col=BODY, band_col=BAND,
    leg_col=LEG, scape_col=HEAD, antenna_col=(0.86, 0.72, 0.46), mandible_col=(0.42, 0.22, 0.10),
    gloss=0.30,
)


class Termite(nh_ant.Ant):
    """nh_ant worker with a termite abdomen: blunt, broad front joined to the thorax
    (no petiole), widest just behind the middle, rounded tip, gut showing through."""

    def build_gaster(self):
        p, mb = self.p, self.mb
        gl, gw, gh = p["gaster_l"], p["gaster_w"], p["gaster_h"]
        y0 = self.gaster_y0 - 0.02
        tilt = math.radians(p["gaster_tilt"])
        rot = Matrix.Rotation(tilt, 3, "X")
        c = Vector((0.0, y0 + gl, self.base + 0.004 + gh))
        self.gaster_c = c
        bands = p["gaster_bands"]
        gloss = p["gloss"]

        def phase(t):
            return (t * (bands + 0.6)) % 1.0

        def col(co, n):
            local = rot.inverted() @ (co - c)
            t = max(0.0, min(0.999, (local.y / gl + 1.0) * 0.5))
            base = p["gaster_col"]
            # gut through the cuticle: mottled brown mass along the dorsal midline
            up = local.z / gh
            mid = math.exp(-(local.x / (gw * 0.55)) ** 2)
            span = nh.smoothstep(0.10, 0.30, t) * (1.0 - nh.smoothstep(0.80, 0.95, t))
            blot = 0.5 + 0.5 * math.sin(local.y * 61.0 + math.sin(local.x * 47.0) * 2.2) \
                * math.cos(local.x * 39.0 + local.y * 23.0)
            g = span * mid * max(0.0, 0.35 + up) * (0.45 + 0.55 * blot)
            base = nh.lerp(base, GUT, min(0.85, g * 1.4))
            if t > 0.08 and phase(t) > 0.80:
                base = nh.lerp(base, p["band_col"], 0.75)
            return nh_ant.shade(base, gloss)(co, n)

        steps = 30
        pts, radii = [], []
        for i in range(steps + 1):
            t = i / steps
            pts.append(Vector((0.0, -gl + 2 * gl * t, 0.0)))
            semi = 0.62 if t < 0.55 else 0.47
            r = gh * math.sqrt(max(0.0, 1.0 - ((t - 0.55) / semi) ** 2))
            if t > 0.08:
                r *= 1.0 - 0.03 * nh.smoothstep(0.80, 1.0, phase(t))
            radii.append(r)
        radii[-1] = 0.0
        g = nh.tube(pts, radii, sides=16, scale_xy=(gw / gh, 1.0))
        mb.add(nh_ant.oriented(g, rot, c), col)
        self.gaster_tip_pt = c + rot @ Vector((0, gl * 0.95, 0))
        # paired cerci at the tip
        for s in (-1, 1):
            a = c + rot @ Vector((s * gw * 0.18, gl * 0.90, -gh * 0.25))
            mb.add(nh.tube([a, a + Vector((s * 0.025, 0.035, -0.008))], [0.008, 0.0], sides=4),
                   nh_ant.shade(BAND, gloss))


def build(name):
    ant = Termite(PARAMS)
    ant.build()
    obj = ant.mb.to_object(name, roughness=0.5)
    zmin = min(v.co.z for v in obj.data.vertices)
    height = ant.check_legs(obj) - zmin
    hip = ant.hip - zmin
    nh.ground_to_zero(obj)
    print(f"height {height:.3f}, hip {hip:.3f} -> mapHip {hip / height:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(lambda: build("MastotermesElectrodominicus"), "MastotermesElectrodominicus",
           ground=(0.42, 0.34, 0.22), views=((35, 25), (0, 80), (-90, 8)))
