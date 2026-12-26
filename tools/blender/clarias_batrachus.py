"""Procedural walking catfish Clarias batrachus. Eel-like air-breathing catfish: a flat bony head with four pairs of whiskers and dorsal and anal fins running most of the body length to a small round tail.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/ClariasBatrachus.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = dict(
   tail_s=0.92,
   top=[(0,-0.006),(0.03,0.010),(0.10,0.028),(0.2,0.040),(0.4,0.046),(0.65,0.044),(0.85,0.038),(0.92,0.034)],
   bot=[(0,-0.016),(0.03,-0.024),(0.10,-0.032),(0.2,-0.040),(0.4,-0.044),(0.65,-0.042),(0.85,-0.036),(0.92,-0.032)],
   wid=[(0,0.012),(0.03,0.034),(0.10,0.050),(0.2,0.050),(0.4,0.042),(0.65,0.032),(0.85,0.022),(0.92,0.016)],
   col=dict(back=(0.28,0.27,0.24),belly=(0.62,0.58,0.48),fin=(0.30,0.29,0.26),barbel=(0.3,0.29,0.26),iris=(0.5,0.4,0.2)),
   paint=lambda s,t,b,co: nh.lerp(b,(0.82,0.80,0.74),0.9*max(0.0,vg.blotch(co,60)-0.72)*(t>-0.3)),
   dorsals=[dict(a=0.18,b=0.92,h=0.020,prof="flat")],
   anals=[dict(a=0.36,b=0.92,h=0.018,prof="flat")],
   caudal=dict(kind="round",reach=0.07,h=0.034,pw=0.03),
   pect=dict(s=0.18,z=0.3,len=0.06,wid=0.02,drop=0.2,out=0.5),
   barbels=[(0.010,0.004,0.024,0.04,0.20,0.05,0.004),(0.018,-0.008,0.026,0.04,0.17,0.05,0.004),
            (0.030,-0.022,0.018,0.03,0.12,0.05,0.004),(0.040,-0.026,0.012,0.02,0.10,0.05,0.004)],
   eye=(0.07,0.022,0.006,0.9),
   mouth=[(0.005,-0.014),(0.04,-0.020),(0.07,-0.018)],
)


if __name__ == "__main__":
    vg.run(SPEC, "ClariasBatrachus")
