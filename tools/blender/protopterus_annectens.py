"""Procedural West African lungfish Protopterus annectens. Eel-like air-breathing lungfish with a single fin running round the tail and thin whip-like paired fins; buries itself in mud and sleeps in a mucus cocoon through the dry season.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/ProtopterusAnnectens.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

def extras(mb, c):
   col=(0.55,0.47,0.38)
   for sx in (1,-1):
       for (s,ln,dx) in ((0.23,0.17,0.5),(0.44,0.22,0.35)):
           y=s-0.5; z=c.bot(y)+0.012
           x=c.sx(y,z)*0.9
           mb.add(nh.tube([(sx*x,y,z),(sx*(x+0.03*dx),y+ln*0.4,z-ln*0.25),(sx*(x+0.05*dx),y+ln*0.8,z-ln*0.20),(sx*(x+0.07*dx),y+ln,z-ln*0.12)],
                          [0.0042,0.0034,0.0024,0.0008],sides=5),col)
SPEC = dict(
   tail_s=0.90,
   top=[(0,-0.006),(0.03,0.012),(0.10,0.032),(0.2,0.044),(0.4,0.048),(0.65,0.044),(0.85,0.034),(0.90,0.030)],
   bot=[(0,-0.020),(0.03,-0.028),(0.10,-0.038),(0.2,-0.044),(0.4,-0.046),(0.65,-0.040),(0.85,-0.030),(0.90,-0.026)],
   wid=[(0,0.014),(0.03,0.030),(0.10,0.042),(0.2,0.046),(0.4,0.046),(0.65,0.038),(0.85,0.026),(0.90,0.018)],
   col=dict(back=(0.34,0.30,0.26),belly=(0.70,0.62,0.50),fin=(0.36,0.32,0.28),iris=(0.2,0.15,0.1)),
   grad0=-0.2,grad1=0.5,
   paint=lambda s,t,b,co: nh.lerp(b,(0.10,0.08,0.07),0.8*max(0.0,vg.blotch(co,44)-0.62)),
   dorsals=[dict(a=0.34,b=0.90,h=0.026,prof="flat")],
   anals=[dict(a=0.60,b=0.90,h=0.022,prof="flat")],
   caudal=dict(kind="tip",reach=0.10,h=0.028,pw=0.02),
   eye=(0.06,0.018,0.0055,0.9),
   mouth=[(0.004,-0.022),(0.04,-0.030)],
   extras=extras,
)


if __name__ == "__main__":
    vg.run(SPEC, "ProtopterusAnnectens")
