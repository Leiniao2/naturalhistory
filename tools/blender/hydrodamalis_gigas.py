"""
Procedural Hydrodamalis gigas (Steller's sea cow: huge barrel body, tiny head and flippers, bark-like dark skin); video-gap sirenian set.
Built with nh_vg_sirenian.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/hydrodamalis_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HydrodamalisGigas.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_sirenian as vs  # noqa: E402

P = dict(name="HydrodamalisGigas",
    bend=45, girth=lambda q: (0.80 if q<-0.7 else 0.8+0.55*min(1,(q+0.7)/0.35) if q<-0.35 else 1.35 if q<0.25 else 1.35-1.0*(q-0.25)/0.5), height=lambda q: (0.85 if q<-0.7 else 0.85+0.5*min(1,(q+0.7)/0.35) if q<-0.35 else 1.35 if q<0.25 else 1.35-0.9*(q-0.25)/0.5), back=(0.22,0.19,0.16), flank=(0.30,0.26,0.22), belly=(0.40,0.36,0.31), disc=(0.16,0.14,0.12), scar=(0.45,0.42,0.36), fluke=0.9, flip=0.55,
)

if __name__ == "__main__":
    vs.build_model(P)
