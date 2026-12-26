"""Procedural Andinichthys bolivianensis (Late Cretaceous Bolivia). One of the oldest known catfishes: a small, flat-headed, scaleless fish with barbels, a dorsal spine and an adipose fin. Body is reconstructed from living basal catfish.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/AndinichthysBolivianensis.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = dict(
   tail_s=0.84,
   top=[(0,-0.010),(0.03,0.016),(0.10,0.050),(0.22,0.082),(0.35,0.092),(0.5,0.080),(0.7,0.050),(0.84,0.032)],
   bot=[(0,-0.025),(0.03,-0.036),(0.10,-0.052),(0.22,-0.070),(0.35,-0.074),(0.5,-0.060),(0.7,-0.034),(0.84,-0.022)],
   wid=[(0,0.018),(0.03,0.050),(0.10,0.072),(0.22,0.076),(0.35,0.066),(0.5,0.050),(0.7,0.030),(0.84,0.016)],
   col=dict(back=(0.36,0.30,0.20),belly=(0.80,0.74,0.60),fin=(0.32,0.27,0.19),barbel=(0.4,0.34,0.24),iris=(0.5,0.4,0.2)),
   paint=lambda s,t,b,co: nh.lerp(b,(0.20,0.16,0.10),0.55*max(0.0,vg.blotch(co,18)-0.55)*(t>0)),
   dorsals=[dict(a=0.25,b=0.36,h=0.085,peak=0.25,sweep=0.8),dict(a=0.68,b=0.76,h=0.03,peak=0.4)],
   anals=[dict(a=0.60,b=0.76,h=0.040,peak=0.3)],
   caudal=dict(kind="fork",reach=0.20,h=0.075,pw=0.025,notch=0.35),
   pect=dict(s=0.20,z=0.25,len=0.08,wid=0.02,drop=0.2,out=0.5),
   pelv=dict(s=0.50,z=0.10,len=0.05,wid=0.02,drop=0.3,out=0.3),
   barbels=[(0.012,-0.012,0.036,0.05,0.22,0.05,0.005),(0.03,-0.034,0.020,0.02,0.08,0.05,0.004),(0.045,-0.040,0.012,0.014,0.07,0.05,0.004)],
   eye=(0.08,0.034,0.011,0.9),
   mouth=[(0.005,-0.030),(0.04,-0.034),(0.075,-0.032)],
)


if __name__ == "__main__":
    vg.run(SPEC, "AndinichthysBolivianensis")
