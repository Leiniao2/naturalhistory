"""Procedural sea lamprey Petromyzon marinus. Eel-shaped jawless fish with no paired fins, seven round gill openings on each side and a round sucker mouth lined with rings of horny teeth; a blood-feeding parasite of fish.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/PetromyzonMarinus.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

def extras(mb, c):
   import math
   zc=(c.top(-0.5)+c.bot(-0.5))/2; y=-0.5+0.006
   mb.add(nh.ellipsoid((0,y,zc),(0.030,0.014,0.030),subdivisions=3),(0.78,0.70,0.52))
   mb.add(nh.ellipsoid((0,y-0.008,zc),(0.020,0.008,0.020),subdivisions=3),(0.35,0.10,0.10))
   for k in range(12):
       a=k/12*math.tau
       mb.add(nh.tube([(0.015*math.cos(a),y-0.010,zc+0.015*math.sin(a)),(0.012*math.cos(a),y-0.022,zc+0.012*math.sin(a))],[0.0032,0.0],sides=4),(0.94,0.90,0.80))
   for k in range(4):
       a=k/4*math.tau+0.4
       mb.add(nh.tube([(0.006*math.cos(a),y-0.012,zc+0.006*math.sin(a)),(0.0,y-0.026,zc)],[0.0030,0.0],sides=4),(0.94,0.90,0.80))
   # seven gill pores along each flank
   for sx in (1,-1):
       for i in range(7):
           yy=-0.5+0.155+0.020*i
           zz=(c.top(yy)+c.bot(yy))*0.5+0.004
           mb.add(nh.ellipsoid((sx*(c.sx(yy,zz)+0.001),yy,zz),(0.003,0.006,0.006),subdivisions=1),(0.06,0.04,0.04))
   # eye
   for sx in (1,-1):
       yy=-0.5+0.10; zz=(c.top(yy)+c.bot(yy))*0.5+0.01
       mb.add(nh.ellipsoid((sx*(c.sx(yy,zz)),yy,zz),(0.004,0.008,0.008),subdivisions=1),(0.05,0.04,0.03))
SPEC = dict(
   tail_s=0.92,
   top=[(0,0.026),(0.03,0.030),(0.10,0.036),(0.2,0.042),(0.4,0.046),(0.65,0.044),(0.85,0.036),(0.92,0.030)],
   bot=[(0,-0.026),(0.03,-0.030),(0.10,-0.036),(0.2,-0.040),(0.4,-0.044),(0.65,-0.040),(0.85,-0.030),(0.92,-0.026)],
   wid=[(0,0.026),(0.03,0.030),(0.10,0.036),(0.2,0.040),(0.4,0.042),(0.65,0.036),(0.85,0.026),(0.92,0.018)],
   col=dict(back=(0.34,0.28,0.14),belly=(0.86,0.80,0.62),fin=(0.42,0.36,0.20),iris=(0.2,0.15,0.1)),
   grad0=-0.3,grad1=0.5,
   paint=lambda s,t,b,co: nh.lerp(b,(0.12,0.09,0.04),0.85*max(0.0,vg.blotch(co,26)-0.52)*(t>-0.5)),
   dorsals=[dict(a=0.54,b=0.68,h=0.036,peak=0.4),dict(a=0.72,b=0.92,h=0.040,peak=0.4)],
   caudal=dict(kind="tip",reach=0.08,h=0.036,pw=0.022),
   extras=extras,
)


if __name__ == "__main__":
    vg.run(SPEC, "PetromyzonMarinus")
