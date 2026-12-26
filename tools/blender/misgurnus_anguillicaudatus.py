"""Procedural pond loach Misgurnus anguillicaudatus. A slender, eel-like loach with a tiny head, ten whiskers around the mouth, a small dorsal fin set mid-back and mottled brown skin; breathes air through its gut.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/MisgurnusAnguillicaudatus.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = dict(
   tail_s=0.90,
   top=[(0,-0.004),(0.03,0.010),(0.10,0.026),(0.2,0.036),(0.4,0.040),(0.65,0.038),(0.85,0.030),(0.90,0.026)],
   bot=[(0,-0.012),(0.03,-0.020),(0.10,-0.030),(0.2,-0.036),(0.4,-0.038),(0.65,-0.034),(0.85,-0.026),(0.90,-0.022)],
   wid=[(0,0.008),(0.03,0.020),(0.10,0.030),(0.2,0.034),(0.4,0.034),(0.65,0.028),(0.85,0.018),(0.90,0.012)],
   col=dict(back=(0.34,0.27,0.16),belly=(0.86,0.80,0.58),fin=(0.55,0.46,0.28),barbel=(0.5,0.42,0.28),iris=(0.3,0.25,0.1)),
   grad0=-0.2,grad1=0.4,
   paint=lambda s,t,b,co: nh.lerp(b,(0.12,0.09,0.05),0.8*max(0.0,vg.blotch(co,36)-0.58)*(t>-0.2)),
   dorsals=[dict(a=0.42,b=0.52,h=0.028,peak=0.3)],
   anals=[dict(a=0.66,b=0.72,h=0.018,peak=0.3)],
   caudal=dict(kind="round",reach=0.08,h=0.036,pw=0.022),
   pect=dict(s=0.12,z=0.15,len=0.04,wid=0.012,drop=0.3,out=0.5),
   pelv=dict(s=0.42,z=0.04,len=0.03,wid=0.012,drop=0.3,out=0.3),
   barbels=[(0.008,0.0,0.014,0.010,0.04,0.012,0.0025),(0.014,-0.010,0.016,0.012,0.045,0.016,0.0025),
            (0.022,-0.020,0.014,0.010,0.04,0.016,0.0025),(0.030,-0.024,0.012,0.008,0.035,0.014,0.0025),
            (0.036,-0.028,0.010,0.006,0.03,0.012,0.0025)],
   eye=(0.045,0.014,0.004,0.9),
)


if __name__ == "__main__":
    vg.run(SPEC, "MisgurnusAnguillicaudatus")
