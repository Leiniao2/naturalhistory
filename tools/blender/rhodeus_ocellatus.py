"""Procedural rosy bitterling Rhodeus ocellatus. A tiny, deep-bodied minnow with a bright turquoise stripe and red-flushed fins; the female grows a long egg-laying tube to place eggs in a mussel's gills.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/RhodeusOcellatus.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

def extras(mb, c):
   # ovipositor: a long, pale pink tube trailing from the vent under the body
   y=-0.5+0.60
   mb.add(nh.tube([(0,y,c.bot(y)+0.004),(0,y+0.05,c.bot(y)-0.028),(0,y+0.14,c.bot(y)-0.070),(0,y+0.25,c.bot(y)-0.100)],
                  [0.0045,0.0038,0.003,0.0016],sides=5),(0.95,0.60,0.55))
SPEC = dict(
   tail_s=0.80,
   top=[(0,-0.016),(0.03,0.008),(0.10,0.058),(0.2,0.112),(0.32,0.142),(0.45,0.142),(0.6,0.108),(0.72,0.056),(0.80,0.040)],
   bot=[(0,-0.034),(0.03,-0.048),(0.10,-0.082),(0.2,-0.110),(0.32,-0.126),(0.45,-0.122),(0.6,-0.090),(0.72,-0.050),(0.80,-0.036)],
   wid=[(0,0.010),(0.03,0.030),(0.10,0.052),(0.2,0.064),(0.32,0.066),(0.45,0.060),(0.6,0.040),(0.72,0.022),(0.80,0.014)],
   col=dict(back=(0.45,0.52,0.45),belly=(0.92,0.80,0.74),fin=(0.88,0.46,0.30),iris=(0.9,0.2,0.1)),
   grad0=-0.2,grad1=0.5,
   paint=lambda s,t,b,co: nh.lerp(nh.lerp(b,(0.20,0.75,0.78),0.95*nh.smoothstep(0.30,0.0,abs(t+0.05))*nh.smoothstep(0.42,0.52,s)*nh.smoothstep(0.9,0.75,s)),(0.2,0.2,0.2),0.0),
   dorsals=[dict(a=0.32,b=0.62,h=0.095,peak=0.25,sweep=0.8,color=((0.92,0.5,0.35),(0.30,0.22,0.22)))],
   anals=[dict(a=0.56,b=0.70,h=0.06,peak=0.3,color=((0.92,0.5,0.35),(0.30,0.22,0.22)))],
   caudal=dict(kind="fork",reach=0.24,h=0.100,pw=0.03,notch=0.35,color=((0.9,0.5,0.35),(0.9,0.55,0.4))),
   pect=dict(s=0.22,z=0.15,len=0.09,wid=0.02,drop=0.3,out=0.5),
   pelv=dict(s=0.42,z=0.04,len=0.07,wid=0.02,drop=0.3,out=0.3),
   eye=(0.08,0.020,0.014,0.9),
   mouth=[(0.004,-0.030),(0.025,-0.034)],
   extras=extras,
)


if __name__ == "__main__":
    vg.run(SPEC, "RhodeusOcellatus")
