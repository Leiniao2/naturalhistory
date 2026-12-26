"""Procedural silver carp Hypophthalmichthys molitrix. Silvery, fine-scaled filter feeder with a big head, upturned mouth, eyes set low on the head, and a sharp keel along the belly.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/HypophthalmichthysMolitrix.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = dict(
   tail_s=0.80,
   top=[(0,-0.010),(0.03,0.016),(0.10,0.052),(0.2,0.088),(0.32,0.108),(0.45,0.108),(0.6,0.084),(0.72,0.052),(0.80,0.040)],
   bot=[(0,-0.030),(0.03,-0.048),(0.10,-0.080),(0.2,-0.108),(0.32,-0.120),(0.45,-0.118),(0.6,-0.090),(0.72,-0.054),(0.80,-0.038)],
   wid=[(0,0.010),(0.03,0.030),(0.10,0.050),(0.2,0.060),(0.32,0.062),(0.45,0.056),(0.6,0.040),(0.72,0.022),(0.80,0.014)],
   col=dict(back=(0.30,0.36,0.38),belly=(0.88,0.90,0.88),fin=(0.62,0.64,0.62),iris=(0.7,0.7,0.6)),
   grad0=-0.1,grad1=0.7,
   paint=lambda s,t,b,co: nh.lerp(b,(1,1,1),0.18*vg.blotch(co,70)),
   dorsals=[dict(a=0.38,b=0.52,h=0.10,peak=0.25,sweep=0.8,color=((0.5,0.52,0.5),(0.3,0.32,0.3)))],
   anals=[dict(a=0.58,b=0.70,h=0.07,peak=0.3)],
   caudal=dict(kind="fork",reach=0.24,h=0.105,pw=0.03,notch=0.45,color=((0.6,0.62,0.6),(0.38,0.4,0.38))),
   pect=dict(s=0.20,z=0.15,len=0.10,wid=0.02,drop=0.3,out=0.5),
   pelv=dict(s=0.45,z=0.04,len=0.06,wid=0.02,drop=0.3,out=0.3),
   eye=(0.065,-0.012,0.012,0.9),
   mouth=[(0.004,-0.018),(0.03,-0.038)],
)


if __name__ == "__main__":
    vg.run(SPEC, "HypophthalmichthysMolitrix")
