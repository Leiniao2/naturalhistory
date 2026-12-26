"""Procedural candiru Vandellia cirrhosa. A tiny, almost transparent, eel-like parasitic catfish with a pointed snout and backward-pointing spines on the gill cover.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/VandelliaCirrhosa.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

def extras(mb, c):
   # recurved opercular spines
   for sx in (1,-1):
       for k in range(3):
           y=-0.5+0.17+0.012*k
           mb.add(nh.tube([(sx*0.028,y,0.004-0.006*k),(sx*0.040,y+0.03,0.001-0.006*k)],[0.004,0.0],sides=4),(0.9,0.88,0.8))
SPEC = dict(
   tail_s=0.90,
   top=[(0,-0.004),(0.04,0.010),(0.12,0.028),(0.25,0.036),(0.5,0.034),(0.75,0.030),(0.9,0.022)],
   bot=[(0,-0.010),(0.04,-0.016),(0.12,-0.026),(0.25,-0.032),(0.5,-0.030),(0.75,-0.026),(0.9,-0.018)],
   wid=[(0,0.008),(0.04,0.022),(0.12,0.032),(0.25,0.034),(0.5,0.026),(0.75,0.018),(0.9,0.012)],
   col=dict(back=(0.72,0.70,0.58),belly=(0.88,0.84,0.76),fin=(0.78,0.76,0.66),iris=(0.2,0.15,0.1)),
   grad0=-0.5,grad1=0.5,
   paint=lambda s,t,b,co: nh.lerp(b,(0.42,0.20,0.16),0.45*nh.smoothstep(0.5,0.12,s)*(1-abs(t))*0.5),
   dorsals=[dict(a=0.62,b=0.74,h=0.028,peak=0.3)],
   anals=[dict(a=0.60,b=0.72,h=0.028,peak=0.3)],
   caudal=dict(kind="trunc",reach=0.09,h=0.030,pw=0.016),
   pect=dict(s=0.22,z=0.3,len=0.05,wid=0.015,drop=0.3,out=0.5),
   barbels=[(0.012,-0.002,0.012,0.02,0.05,0.01,0.002)],
   eye=(0.07,0.012,0.004,0.9),
   extras=extras,
)


if __name__ == "__main__":
    vg.run(SPEC, "VandelliaCirrhosa")
