"""Procedural upside-down catfish Synodontis nigriventris. A small Congo catfish with reversed countershading (dark belly, pale back) for swimming upside down; tall spiny dorsal, branched barbels, forked tail, blotched.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/SynodontisNigriventris.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = dict(
   tail_s=0.80,
   top=[(0,-0.010),(0.03,0.020),(0.10,0.058),(0.22,0.108),(0.35,0.120),(0.5,0.095),(0.7,0.058),(0.8,0.040)],
   bot=[(0,-0.026),(0.03,-0.040),(0.10,-0.064),(0.22,-0.082),(0.35,-0.086),(0.5,-0.070),(0.7,-0.042),(0.8,-0.030)],
   wid=[(0,0.016),(0.03,0.048),(0.10,0.070),(0.22,0.076),(0.35,0.064),(0.5,0.046),(0.7,0.026),(0.8,0.016)],
   col=dict(back=(0.82,0.74,0.50),belly=(0.12,0.10,0.09),fin=(0.55,0.46,0.30),barbel=(0.72,0.64,0.44),iris=(0.2,0.15,0.1)),
   grad0=-0.3,grad1=0.3,
   paint=lambda s,t,b,co: nh.lerp(b,(0.18,0.13,0.08),0.8*max(0.0,vg.blotch(co,40)-0.6)*(t>0.0)),
   dorsals=[dict(a=0.24,b=0.38,h=0.12,peak=0.2,sweep=0.8,color=((0.70,0.62,0.40),(0.22,0.17,0.10))),dict(a=0.66,b=0.72,h=0.03,peak=0.4)],
   anals=[dict(a=0.60,b=0.72,h=0.04,peak=0.3)],
   caudal=dict(kind="fork",reach=0.22,h=0.085,pw=0.03,notch=0.45,color=((0.70,0.62,0.40),(0.30,0.24,0.14))),
   pect=dict(s=0.20,z=0.2,len=0.10,wid=0.02,drop=0.3,out=0.5),
   pelv=dict(s=0.48,z=0.05,len=0.06,wid=0.02,drop=0.3,out=0.3),
   barbels=[(0.012,-0.010,0.038,0.05,0.26,0.05,0.005),(0.032,-0.036,0.020,0.025,0.10,0.06,0.004),(0.046,-0.042,0.012,0.016,0.09,0.06,0.004)],
   eye=(0.085,0.040,0.013,0.9),
   mouth=[(0.005,-0.030),(0.04,-0.036),(0.075,-0.034)],
)


if __name__ == "__main__":
    vg.run(SPEC, "SynodontisNigriventris")
