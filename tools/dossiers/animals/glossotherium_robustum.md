# Glossotherium robustum

1. **Identity**: Glossotherium robustum (Owen 1842), Mylodontidae, Pleistocene pampas of Argentina, Uruguay and southern Brazil. A large grazing/digging ground sloth. Living look-alikes: none; tree sloths (face, hair) and anteaters/armadillos (claws, posture).
2. **Age**: Glossotherium ~1.8 Ma (Ensenadan) to ~12-10 ka (Lujanian). Quaternary fits.
3. **Size** (Wikipedia; Fariña et al. 2013): 3-4 m long with tail, 1000-1500 kg. sizeCm 320 fits.
4. **Sexes and stages**: no clear dimorphism known; juveniles look like small adults. One model.
5. **Body plan** (refs_glosso 03 Vienna mount, 01 MLP front mount, 05 skull plate (Owen), 04 mandible, 02 Horsfall restoration, 06 Tamura size comparison):
   - quadruped; long barrel that swells into a very broad pelvis; hips the highest point; the back slopes to the shoulders; height/length (snout to rump) ~0.5;
   - legs short and massive; forelimbs strong; hand on its outer edge with three big curved digging claws folded in (scratch marks in the Pampas palaeoburrows match them); hind foot turned on its outer edge (pedolateral), one big claw;
   - head carried low on a short thick neck; skull broad and deep, the muzzle wide and square (flaring premaxillae - a grazer), deep mandible with a forward spout; small eyes high on the side; small ears;
   - tail thick, tapering, about 1/4 of total length.
   - **Face**: inferred from the skull and living sloths: hairy face, small dark eyes in a dark mask, bare nose pad with comma nostrils facing forward, broad lips.
6. **Surface**: dense coarse hair (from Mylodon hide), dermal ossicles in the skin (known for Glossotherium). Shag in the geometry; ossicles as small pale bumps.
7. **Colour**: inferred: brown with paler tips (Mylodon hair is yellowish- to reddish-brown).
8. **Movement**: slow quadrupedal walk; digger; could rear. mapStyle Ground, mapLegs 2, mapHip 0.34, mapDefense Rear fit.
9. **Ecology**: grazer/mixed feeder on open grassland; burrows (Krotovinas up to 1.5-2 m wide).
10. **References**: refs_glosso 01-06 (Commons); Wikipedia "Glossotherium"; Owen 1842 plates.
11. **Data problems**: none (description says "up to 3 m"; sources say 3-4 m - not wrong enough to change).

## Model rounds (2026-12-28)
- r0 (old, nh_neo_quad, 26,936 tris): a sausage body with a tapir head; boxy, eyes as beads on discs.
- r1: new ground-sloth builder in glossotherium_robustum.py (on nh_megatherium helpers): pear-shaped trunk, broad pelvis, low head with a wide muzzle (snout_w 1.55), digging claws x1.25, ossicles.
- r2-r4: bare skin only on the nose pad (the whole muzzle had read grey), nostrils moved onto the nose front, snout top straightened, jaw flange reduced.
- r5: long-snout decimation fix (face kept dense), feet joined to legs. 12.8k tris (was 26.9k).
- Unverified in-game.
