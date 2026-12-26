"""Procedural West Indian Ocean coelacanth Latimeria chalumnae. Stout, steel-blue fish with white blotches, a three-lobed tail and fleshy lobed fins set on muscular stalks, like limbs.
Table-driven via nh_vg_fish.py. Output: Assets/Resources/Models/Species/LatimeriaChalumnae.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402
import nh_model as nh  # noqa: E402

from mathutils import Vector
import nh_fish as fish
def lobe(mb, p0, d, ln, fl, w, col, col2, sx=1):
   d = Vector(d).normalized()
   p0 = Vector(p0)
   tip = p0 + d * ln
   mb.add(nh.tube([tuple(p0), tuple(p0 + d * ln * 0.5), tuple(tip)], [0.016, 0.013, 0.010], sides=6), col)
   perp = d.cross(Vector((0, 0, 1)))
   if perp.length < 1e-6:
       perp = Vector((1, 0, 0))
   perp.normalize()
   base, edge = [], []
   for i in range(5):
       u = i / 4 * 2 - 1
       b = tip + perp * (w * u)
       base.append(tuple(b))
       edge.append(tuple(b + d * fl * (1 - 0.55 * u * u)))
   fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(col, col2, v), rows=3, th0=0.010, th1=0.002)

def extras(mb, c):
   col=(0.20,0.28,0.40); col2=(0.14,0.20,0.30)
   for sx in (1,-1):
       y=-0.5+0.29; z=c.bot(y)+0.07
       lobe(mb,(sx*c.sx(y,z)*0.9,y,z),(sx*0.55,0.55,-0.55),0.075,0.075,0.050,col,col2)
       y=-0.5+0.52; z=c.bot(y)+0.03
       lobe(mb,(sx*c.sx(y,z)*0.9,y,z),(sx*0.45,0.6,-0.65),0.07,0.07,0.045,col,col2)
   # second dorsal and anal fins on fleshy lobes, middle lobe of the tail
   y=-0.5+0.70; lobe(mb,(0,y,c.top(y)-0.01),(0,0.7,0.7),0.06,0.07,0.04,col,col2)
   y=-0.5+0.70; lobe(mb,(0,y,c.bot(y)+0.01),(0,0.7,-0.7),0.06,0.07,0.04,col,col2)
   y=-0.5+0.82; lobe(mb,(0,y,(c.top(y)+c.bot(y))/2),(0,1,0),0.06,0.10,0.026,col,col2)
SPEC = dict(
   tail_s=0.82,
   top=[(0,-0.020),(0.03,0.020),(0.10,0.066),(0.2,0.105),(0.35,0.118),(0.5,0.112),(0.65,0.092),(0.82,0.050)],
   bot=[(0,-0.040),(0.03,-0.060),(0.10,-0.090),(0.2,-0.112),(0.35,-0.118),(0.5,-0.108),(0.65,-0.080),(0.82,-0.044)],
   wid=[(0,0.020),(0.03,0.050),(0.10,0.080),(0.2,0.094),(0.35,0.096),(0.5,0.084),(0.65,0.060),(0.82,0.030)],
   col=dict(back=(0.14,0.22,0.36),belly=(0.26,0.32,0.44),fin=(0.17,0.24,0.36),iris=(0.7,0.8,0.7)),
   grad0=-0.3,grad1=0.5,
   paint=lambda s,t,b,co: nh.lerp(b,(0.88,0.90,0.95),0.9*(1.0 if vg.blotch(co,34)>0.66 else 0.0)),
   dorsals=[dict(a=0.40,b=0.52,h=0.095,peak=0.25,sweep=0.7,color=((0.20,0.28,0.42),(0.12,0.16,0.26)))],
   caudal=dict(kind="round",reach=0.14,h=0.080,pw=0.04,notch=0.2,color=((0.17,0.24,0.36),(0.20,0.28,0.42))),
   eye=(0.065,0.030,0.020,0.9),
   mouth=[(0.004,-0.030),(0.04,-0.044),(0.08,-0.046)],
   extras=extras,
)


if __name__ == "__main__":
    vg.run(SPEC, "LatimeriaChalumnae")
