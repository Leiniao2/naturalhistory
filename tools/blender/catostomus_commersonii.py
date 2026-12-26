"""Procedural white sucker Catostomus commersonii. A cylindrical North American sucker with a thick-lipped mouth under the snout for sweeping the bottom, an olive back and a forked tail.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/CatostomusCommersonii.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

def extras(mb, c):
   # fleshy, papillose lips of the ventral sucker mouth
   mb.add(nh.ellipsoid((0,-0.470,-0.036),(0.030,0.032,0.010),subdivisions=2),(0.70,0.62,0.50))
   mb.add(nh.ellipsoid((0,-0.466,-0.042),(0.018,0.018,0.006),subdivisions=2),(0.30,0.14,0.12))
SPEC = dict(
   tail_s=0.82,
   top=[(0,-0.010),(0.03,0.014),(0.10,0.044),(0.2,0.068),(0.32,0.078),(0.45,0.078),(0.6,0.064),(0.72,0.046),(0.82,0.036)],
   bot=[(0,-0.030),(0.03,-0.040),(0.10,-0.058),(0.2,-0.072),(0.32,-0.076),(0.45,-0.074),(0.6,-0.062),(0.72,-0.044),(0.82,-0.034)],
   wid=[(0,0.012),(0.03,0.034),(0.10,0.050),(0.2,0.058),(0.32,0.060),(0.45,0.054),(0.6,0.040),(0.72,0.026),(0.82,0.016)],
   col=dict(back=(0.32,0.34,0.20),belly=(0.92,0.90,0.80),fin=(0.52,0.50,0.38),iris=(0.7,0.6,0.3)),
   grad0=-0.2,grad1=0.45,
   paint=lambda s,t,b,co: nh.lerp(b,(0.72,0.62,0.30),0.35*nh.smoothstep(-0.3,0.0,t)*nh.smoothstep(0.9,-0.3,t)),
   dorsals=[dict(a=0.40,b=0.54,h=0.075,peak=0.3,sweep=0.7)],
   anals=[dict(a=0.66,b=0.72,h=0.05,peak=0.3)],
   caudal=dict(kind="fork",reach=0.20,h=0.080,pw=0.03,notch=0.32),
   pect=dict(s=0.20,z=0.15,len=0.09,wid=0.02,drop=0.3,out=0.5),
   pelv=dict(s=0.47,z=0.04,len=0.06,wid=0.02,drop=0.3,out=0.3),
   eye=(0.085,0.020,0.011,0.9),
)


if __name__ == "__main__":
    vg.run(SPEC, "CatostomusCommersonii")
