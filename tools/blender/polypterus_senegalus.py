"""Procedural Senegal bichir Polypterus senegalus. Slim, armoured, snake-headed fish with a row of small spiny finlets along its back, fleshy fan-shaped pectoral fins and paired lungs; keeps a spiracle on top of the head.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/PolypterusSenegalus.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

def extras(mb, c):
   for i in range(9):
       s=0.33+0.052*i
       y=s-0.5
       mb.add(nh.tube([(0,y,c.top(y)-0.006),(0,y+0.012,c.top(y)+0.020)],[0.0075,0.0],sides=4),(0.30,0.34,0.20))
       fish_fin_col=(0.30,0.34,0.20)
   # tubular nostrils
   for sx in (1,-1):
       mb.add(nh.tube([(sx*0.014,-0.5+0.014,0.016),(sx*0.015,-0.5+0.008,0.026)],[0.0035,0.0025],sides=5),(0.40,0.42,0.30))
SPEC = dict(
   tail_s=0.88,
   top=[(0,-0.004),(0.03,0.012),(0.10,0.032),(0.2,0.042),(0.4,0.046),(0.65,0.042),(0.85,0.034),(0.88,0.030)],
   bot=[(0,-0.016),(0.03,-0.024),(0.10,-0.034),(0.2,-0.040),(0.4,-0.042),(0.65,-0.038),(0.85,-0.030),(0.88,-0.026)],
   wid=[(0,0.012),(0.03,0.026),(0.10,0.038),(0.2,0.042),(0.4,0.040),(0.65,0.034),(0.85,0.022),(0.88,0.016)],
   col=dict(back=(0.34,0.38,0.22),belly=(0.86,0.82,0.52),fin=(0.36,0.40,0.24),iris=(0.5,0.4,0.15)),
   grad0=-0.1,grad1=0.5,
   paint=lambda s,t,b,co: nh.lerp(b,(0.12,0.15,0.08),0.6*max(0.0,vg.blotch(co,30)-0.5)*(t>-0.1)),
   dorsals=[dict(a=0.80,b=0.88,h=0.028,peak=0.3)],
   anals=[dict(a=0.68,b=0.84,h=0.03,peak=0.3)],
   caudal=dict(kind="round",reach=0.12,h=0.038,pw=0.025),
   pect=dict(s=0.17,z=0.15,len=0.11,wid=0.04,drop=0.35,out=0.55,color=((0.34,0.38,0.22),(0.60,0.60,0.30))),
   pelv=dict(s=0.50,z=0.05,len=0.045,wid=0.02,drop=0.3,out=0.3),
   eye=(0.045,0.020,0.0065,0.9),
   mouth=[(0.004,-0.012),(0.04,-0.022),(0.065,-0.022)],
   extras=extras,
)


if __name__ == "__main__":
    vg.run(SPEC, "PolypterusSenegalus")
