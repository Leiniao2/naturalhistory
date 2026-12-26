"""Procedural common carp Cyprinus carpio. Stout, thick-lipped bottom feeder with an arched back, big scales, a long spiny dorsal fin and two pairs of barbels at the toothless mouth.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/CyprinusCarpio.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = dict(
   tail_s=0.80,
   top=[(0,-0.016),(0.03,0.008),(0.10,0.056),(0.2,0.100),(0.32,0.128),(0.45,0.128),(0.6,0.100),(0.72,0.060),(0.80,0.044)],
   bot=[(0,-0.034),(0.03,-0.048),(0.10,-0.080),(0.2,-0.098),(0.32,-0.106),(0.45,-0.104),(0.6,-0.082),(0.72,-0.050),(0.80,-0.038)],
   wid=[(0,0.012),(0.03,0.034),(0.10,0.058),(0.2,0.070),(0.32,0.072),(0.45,0.066),(0.6,0.046),(0.72,0.026),(0.80,0.016)],
   col=dict(back=(0.34,0.30,0.12),belly=(0.86,0.74,0.40),fin=(0.45,0.36,0.18),barbel=(0.8,0.7,0.4),iris=(0.8,0.6,0.2)),
   grad0=-0.3,grad1=0.5,
   paint=lambda s,t,b,co: nh.lerp(b,(0.95,0.82,0.45),0.35*(1 if (int(co.y*40)+int(co.z*40))%2 else 0)*(0.2<s<0.78)),
   dorsals=[dict(a=0.26,b=0.66,h=0.085,peak=0.15,sweep=0.8,color=((0.40,0.32,0.15),(0.25,0.20,0.10)))],
   anals=[dict(a=0.60,b=0.69,h=0.06,peak=0.3)],
   caudal=dict(kind="fork",reach=0.22,h=0.105,pw=0.035,notch=0.30,color=((0.50,0.38,0.2),(0.62,0.40,0.18))),
   pect=dict(s=0.22,z=0.15,len=0.10,wid=0.02,drop=0.3,out=0.5,color=((0.6,0.44,0.22),(0.7,0.5,0.25))),
   pelv=dict(s=0.45,z=0.05,len=0.07,wid=0.02,drop=0.3,out=0.3,color=((0.6,0.44,0.22),(0.7,0.5,0.25))),
   barbels=[(0.024,-0.030,0.022,0.012,0.04,0.02,0.0035),(0.036,-0.040,0.018,0.010,0.04,0.02,0.0035)],
   eye=(0.085,0.020,0.012,0.9),
   mouth=[(0.004,-0.032),(0.03,-0.040)],
)


if __name__ == "__main__":
    vg.run(SPEC, "CyprinusCarpio")
