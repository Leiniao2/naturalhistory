"""
Procedural Machairodus aphanistus (Late Miocene Eurasia, best known from the
Cerro de los Batallones pits near Madrid; a lion-sized early machairodontine)
for map colonies.

A long-legged, lion-like build caught mid-stride: a longer, more level back than
Smilodon, slimmer limbs on long feet, a moderately thick neck and a long tail
hanging in a loose curve with the tip lifted. The head has a somewhat longer
muzzle than Smilodon's and shorter, flatter, blade-like upper sabres that reach
only to about the level of the chin. Built with nh_sabretooth.py.
Coat: plain, muted sandy tawny with a darker back line, pale belly, throat and
muzzle and a slightly darker tail tip (the real coat is unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/machairodus_aphanistus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MachairodusAphanistus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="MachairodusAphanistus",
    withers=0.96, croup=0.90, length=1.12, girth=0.95,
    fore=1.02, hind=1.0, paw=0.9, neck=0.76, head=0.86, head_z=-0.05, muzzle=0.04,
    sabre=0.165, sabre_depth=0.034, sabre_flat=0.28,
    tail=((0, 0.0, 0.0), (0, 0.16, -0.04), (0.02, 0.32, -0.18), (0.05, 0.42, -0.36), (0.09, 0.47, -0.52),
          (0.13, 0.46, -0.62)),
    tail_r=(0.055, 0.045, 0.038, 0.034, 0.031, 0.029),
    coat=(0.70, 0.56, 0.38), coat_dark=(0.55, 0.42, 0.27), pale=(0.88, 0.82, 0.69),
    spot=(0.30, 0.21, 0.12), spots=0.75, tail_tip=0.45,
)

# Machairodus had a proportionally longer neck than a tiger (Anton; Salesa et al. 2005 skeletal): the
# head sits a neck-length ahead of the withers instead of tucked against the chest. Species-only
# override of the shared layout (same pattern as anisodon_grande.py).
NECK_FWD = 0.13


_BaseLayout = st.Layout


class Layout(_BaseLayout):
    @property
    def head_origin(self):
        return _BaseLayout.head_origin.fget(self) + st.Vector((0, -NECK_FWD, 0))


st.Layout = Layout

_base_spots = st.spots


def _rosette_stripes(p, freq, size):
    """Anton's restoration: larger dark blotches drawn out into short broken vertical stripes on the
    flanks (cells stretched along z), instead of the builder's small round spots."""
    q = st.Vector((p.x * 1.0, p.y * 1.0, p.z * 0.5))
    return _base_spots(q, 12.0, 0.36)


st.spots = _rosette_stripes

if __name__ == "__main__":
    st.main(SPEC, ground=(0.52, 0.48, 0.32))
