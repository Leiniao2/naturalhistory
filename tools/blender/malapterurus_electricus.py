"""Procedural electric catfish Malapterurus electricus. A stout, sausage-shaped African catfish with no dorsal fin, a long adipose fin joined to a rounded tail, small eyes and six barbels. A thick electric organ sheaths the whole body.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/MalapterurusElectricus.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = dict(
   tail_s=0.90,
   top=[(0,-0.008),(0.03,0.016),(0.1,0.050),(0.2,0.072),(0.4,0.082),(0.6,0.074),(0.8,0.056),(0.9,0.044)],
   bot=[(0,-0.022),(0.03,-0.032),(0.1,-0.050),(0.2,-0.066),(0.4,-0.074),(0.6,-0.066),(0.8,-0.046),(0.9,-0.036)],
   wid=[(0,0.016),(0.03,0.040),(0.1,0.066),(0.2,0.078),(0.4,0.080),(0.6,0.068),(0.8,0.046),(0.9,0.032)],
   col=dict(back=(0.48,0.38,0.34),belly=(0.84,0.76,0.70),fin=(0.52,0.42,0.38),barbel=(0.5,0.4,0.36),iris=(0.3,0.25,0.15)),
   paint=lambda s,t,b,co: nh.lerp(b,(0.12,0.08,0.08),0.85*max(0.0,vg.blotch(co,26)-0.64)*(t>-0.4)),
   dorsals=[dict(a=0.62,b=0.90,h=0.024,prof="flat",color=((0.50,0.40,0.36),(0.30,0.24,0.22)))],
   anals=[dict(a=0.64,b=0.88,h=0.040,prof="flat")],
   caudal=dict(kind="round",reach=0.10,h=0.050,pw=0.04),
   pect=dict(s=0.18,z=0.2,len=0.06,wid=0.02,drop=0.2,out=0.5),
   pelv=dict(s=0.50,z=0.10,len=0.04,wid=0.02,drop=0.3,out=0.3),
   barbels=[(0.012,-0.010,0.030,0.04,0.12,0.04,0.0045),(0.032,-0.034,0.020,0.022,0.07,0.04,0.004),(0.045,-0.040,0.012,0.014,0.06,0.04,0.004)],
   eye=(0.07,0.030,0.0055,0.9),
   mouth=[(0.005,-0.026),(0.04,-0.032),(0.08,-0.030)],
)


if __name__ == "__main__":
    vg.run(SPEC, "MalapterurusElectricus")
