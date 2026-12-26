"""Procedural grass carp Ctenopharyngodon idella. Long, torpedo-shaped herbivorous carp with large olive scales, a broad rounded head and a short dorsal fin; grinds plants with comb-like throat teeth.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/CtenopharyngodonIdella.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = dict(
   tail_s=0.82,
   top=[(0,-0.014),(0.03,0.010),(0.10,0.046),(0.2,0.078),(0.32,0.092),(0.45,0.092),(0.6,0.074),(0.72,0.050),(0.82,0.038)],
   bot=[(0,-0.030),(0.03,-0.040),(0.10,-0.062),(0.2,-0.080),(0.32,-0.088),(0.45,-0.086),(0.6,-0.068),(0.72,-0.046),(0.82,-0.034)],
   wid=[(0,0.012),(0.03,0.034),(0.10,0.054),(0.2,0.062),(0.32,0.064),(0.45,0.058),(0.6,0.042),(0.72,0.026),(0.82,0.016)],
   col=dict(back=(0.26,0.32,0.18),belly=(0.80,0.78,0.60),fin=(0.42,0.44,0.34),iris=(0.7,0.6,0.3)),
   grad0=-0.2,grad1=0.5,
   paint=lambda s,t,b,co: nh.lerp(b,(0.12,0.14,0.08),0.35*(1 if (int(co.y*45)+int(co.z*45))%2 else 0)*(0.2<s<0.8)*(t>-0.1)),
   dorsals=[dict(a=0.42,b=0.58,h=0.075,peak=0.2,sweep=0.8)],
   anals=[dict(a=0.64,b=0.74,h=0.05,peak=0.3)],
   caudal=dict(kind="fork",reach=0.22,h=0.085,pw=0.03,notch=0.32),
   pect=dict(s=0.20,z=0.1,len=0.09,wid=0.02,drop=0.3,out=0.5),
   pelv=dict(s=0.46,z=0.05,len=0.06,wid=0.02,drop=0.3,out=0.3),
   eye=(0.075,0.014,0.012,0.9),
   mouth=[(0.004,-0.028),(0.035,-0.034)],
)


if __name__ == "__main__":
    vg.run(SPEC, "CtenopharyngodonIdella")
