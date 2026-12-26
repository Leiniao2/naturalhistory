"""Procedural goldfish Carassius auratus. Deep-bodied, scaled carp relative with a single long dorsal fin, no barbels and a gently forked tail; shown in wild-type gold-orange.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/CarassiusAuratus.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = dict(
   tail_s=0.78,
   top=[(0,-0.020),(0.03,0.004),(0.10,0.056),(0.2,0.118),(0.32,0.158),(0.45,0.160),(0.6,0.120),(0.72,0.060),(0.78,0.040)],
   bot=[(0,-0.034),(0.03,-0.050),(0.10,-0.084),(0.2,-0.118),(0.32,-0.138),(0.45,-0.138),(0.6,-0.104),(0.72,-0.052),(0.78,-0.036)],
   wid=[(0,0.010),(0.03,0.030),(0.10,0.056),(0.2,0.070),(0.32,0.074),(0.45,0.068),(0.6,0.048),(0.72,0.026),(0.78,0.016)],
   col=dict(back=(0.82,0.36,0.08),belly=(0.98,0.78,0.40),fin=(0.92,0.50,0.14),iris=(0.9,0.7,0.2)),
   paint=lambda s,t,b,co: nh.lerp(b,(1.0,0.86,0.5),0.25*(1 if (int(co.y*55)+int(co.z*55))%2 else 0)*(0.3<s<0.75)),
   dorsals=[dict(a=0.28,b=0.64,h=0.10,peak=0.2,sweep=0.9,color=((0.9,0.45,0.1),(0.8,0.3,0.06)))],
   anals=[dict(a=0.60,b=0.68,h=0.06,peak=0.3)],
   caudal=dict(kind="fork",reach=0.24,h=0.115,pw=0.03,notch=0.30,color=((0.92,0.48,0.12),(0.98,0.62,0.25))),
   pect=dict(s=0.22,z=0.2,len=0.10,wid=0.02,drop=0.3,out=0.5),
   pelv=dict(s=0.45,z=0.04,len=0.07,wid=0.02,drop=0.3,out=0.3),
   eye=(0.085,0.020,0.014,0.9),
   mouth=[(0.004,-0.032),(0.03,-0.036)],
)


if __name__ == "__main__":
    vg.run(SPEC, "CarassiusAuratus")
