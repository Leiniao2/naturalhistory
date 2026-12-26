"""Procedural Wels catfish (Silurus glanis): long scaleless body, broad flat head with a wide
mouth, two very long upper barbels and four short chin barbels, tiny dorsal, very long anal fin
merging towards a small rounded tail. Olive-brown marbled back, pale belly.
Output: Assets/Resources/Models/Species/SilurusGlanis.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_fish as vg  # noqa: E402

SPEC = dict(
    tail_s=0.90,
    top=[(0, -0.012), (0.03, 0.012), (0.1, 0.040), (0.2, 0.068), (0.35, 0.080), (0.5, 0.072), (0.7, 0.050), (0.85, 0.034), (0.92, 0.030)],
    bot=[(0, -0.026), (0.03, -0.034), (0.1, -0.046), (0.2, -0.064), (0.35, -0.070), (0.5, -0.058), (0.7, -0.034), (0.85, -0.022), (0.92, -0.018)],
    wid=[(0, 0.018), (0.03, 0.046), (0.1, 0.066), (0.2, 0.072), (0.35, 0.062), (0.5, 0.048), (0.7, 0.030), (0.85, 0.018), (0.92, 0.012)],
    ex=1.0,
    col=dict(back=(0.20, 0.22, 0.13), belly=(0.78, 0.74, 0.58), fin=(0.20, 0.20, 0.14), barbel=(0.25, 0.24, 0.16), iris=(0.55, 0.50, 0.2)),
    paint=lambda s, t, base, co: base if (int(abs(co.y * 41)) + int(abs(co.z * 83))) % 5 else tuple(x * 0.8 for x in base),
    dorsals=[dict(a=0.22, b=0.27, h=0.035, peak=0.3)],
    anals=[dict(a=0.40, b=0.90, h=0.042, prof="flat", color=((0.42,0.40,0.27),(0.25,0.24,0.16)))],
    caudal=dict(kind="round", reach=0.10, h=0.050, pw=0.035),
    pect=dict(s=0.17, z=0.30, len=0.06, wid=0.02, drop=0.15, out=0.5),
    pelv=dict(s=0.45, z=0.10, len=0.04, wid=0.02, drop=0.25, out=0.3),
    barbels=[(0.012, -0.012, 0.030, 0.06, 0.16, 0.05, 0.005), (0.012, -0.012, 0.030, 0.04, 0.16, 0.05, 0.005)] ,
    eye=(0.065, 0.026, 0.009, 0.9),
    mouth=[(0.005, -0.030), (0.04, -0.034), (0.07, -0.032)],
)
SPEC["barbels"] = [(0.012, -0.012, 0.030, 0.07, 0.30, 0.05, 0.005),
                   (0.03, -0.034, 0.016, 0.02, 0.05, 0.04, 0.0035),
                   (0.045, -0.040, 0.010, 0.012, 0.045, 0.04, 0.0035)]
if __name__ == "__main__":
    vg.run(SPEC, "SilurusGlanis")
