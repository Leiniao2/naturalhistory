"""Procedural suckermouth catfish Hypostomus plecostomus. Armoured, flat-bellied body with bony scutes, a tall sail-like dorsal fin and a round sucker mouth on the underside of the head.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/HypostomusPlecostomus.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

def extras(mb, c):
   # sucker-disc mouth on the underside of the snout, with pale lip ring and tiny barbel
   mb.add(nh.ellipsoid((0,-0.455,-0.050),(0.040,0.040,0.012),subdivisions=2),(0.80,0.75,0.60))
   mb.add(nh.ellipsoid((0,-0.455,-0.057),(0.026,0.026,0.008),subdivisions=2),(0.14,0.09,0.08))
SPEC = dict(
   tail_s=0.86,
   top=[(0,-0.012),(0.03,0.020),(0.10,0.062),(0.2,0.098),(0.3,0.115),(0.45,0.105),(0.6,0.075),(0.75,0.050),(0.86,0.034)],
   bot=[(0,-0.034),(0.03,-0.046),(0.10,-0.056),(0.2,-0.060),(0.35,-0.060),(0.5,-0.052),(0.65,-0.038),(0.86,-0.022)],
   wid=[(0,0.016),(0.03,0.052),(0.10,0.080),(0.2,0.092),(0.3,0.086),(0.45,0.066),(0.6,0.044),(0.75,0.028),(0.86,0.016)],
   ex=0.8,
   col=dict(back=(0.26,0.20,0.14),belly=(0.62,0.55,0.42),fin=(0.28,0.22,0.15),iris=(0.7,0.55,0.2)),
   grad0=-0.5,grad1=0.3,
   paint=lambda s,t,b,co: nh.lerp(b,(0.08,0.06,0.04),0.8*max(0.0,vg.blotch(co,45)-0.62)*(t>-0.2)),
   dorsals=[dict(a=0.22,b=0.40,h=0.135,peak=0.2,sweep=0.9,color=((0.30,0.24,0.16),(0.16,0.12,0.09))),dict(a=0.62,b=0.66,h=0.02,peak=0.3)],
   anals=[dict(a=0.62,b=0.70,h=0.03)],
   caudal=dict(kind="fork",reach=0.18,h=0.07,pw=0.03,notch=0.2),
   pect=dict(s=0.20,z=0.20,len=0.11,wid=0.025,drop=0.3,out=0.6),
   pelv=dict(s=0.45,z=0.0,len=0.07,wid=0.02,drop=0.3,out=0.4),
   eye=(0.12,0.062,0.012,0.85),
   extras=extras,
)


if __name__ == "__main__":
    vg.run(SPEC, "HypostomusPlecostomus")
