# Sinodelphys szalayi (dossier)

1. **Identity**: *Sinodelphys szalayi* Luo et al., 2003. Described as the oldest metatherian, but **Bi et al. 2018
   (Nature 558: 390) reinterpreted it as an early eutherian**, close to Eomaia/Ambolestes (Wikipedia follows this).
   Look-alike: small opossum / tree shrew.
2. **Age**: ~125 Ma, Early Cretaceous (Barremian-Aptian), Yixian Fm., Liaoning. Game Cretaceous OK.
3. **Size**: ~15 cm total, ~30 g (Wikipedia). sizeCm 15 OK.
4. **Sexes**: unknown (single specimen CAGS00-IG03).
5. **Body plan**: long low body, head ~1/4 of head-body with a pointed snout; short limbs with scansorial (climbing)
   hands/feet and curved claws (Luo et al. 2003; refs/05-06 ZooKeys foot/hand drawings); tail long (~head-body,
   from the fur/tail impression; Eomaia comparison); small rounded ears (inferred).
6. **Surface**: fur halo preserved (refs/01-04).
7. **Colour**: unknown; fur impression brownish (preservation). Model grey with paler belly (inferred, as Eomaia
   restorations).
8. **Posture/movement**: scansorial quadruped. mapStyle Ground, mapLegs 2, mapHip 0.28 OK.
9. **Ecology**: insectivore in Jehol forests.
10. **References** ($S/sinodelphys_szalayi/refs, refs_eomaia): refs/01-04 holotype slabs and MNHN cast (dorsolateral,
    fur outline); refs/05-06 ZooKeys 465 foot and wrist drawings (skeleton detail); refs_eomaia/01 Eomaia life
    restoration (side, independent artist); refs_eomaia/04 Eomaia outline drawing (side); refs_eomaia/02,03,05,06
    Eomaia fossils (second angle). No front or top life view found; inferred.
11. **Data problems**: group "Early metatherian" -> **"Eutherian mammal"** (fixed; Bi et al. 2018); description
    sentence on metatherian teeth rewritten (en + 9 langs), portrait prompt, newspecies copies.
    **Open**: evolution.json still routes the metatherian line through it (repenomamus -> sinodelphys grants "pouch";
    sinodelphys -> didelphodon_vorax and -> thylacosmilus_atrox), and tools/evolution/requirements_4.py has the same
    edges. Re-rooting the metatherian line (e.g. via didelphodon_vorax) is a design change left to the user.

## Model notes (2026-12-13)
r0: leggy (belly clearance 0.50 of height), tail hooked down into the ground. r2: shoulder 0.30->0.25, hip
0.34->0.28, wider/deeper torso, tail raised (angle 12, curl -45), slightly larger ears. 10280 tris (unchanged).

- **Face landmarks:** no soft tissue known; face from Eomaia/Sinodelphys restorations with the Virginia opossum (Didelphis) as analogue: long pointed snout ~45% of head length ending in a pink rhinarium; large dark eyes ~1/3 back along the head, set in orbits with a weak brow; thin rounded ears behind the eyes; short mouth line. Photos: lf3/opossum, refs_eomaia/01.

## Model log
- 2026-12-14 face rework: large dark set eyes (eye 0.12, sink 0.3), pink nose pad + side nostrils, mouth line, cupped round ears (ear_cup 0.6); score 1 -> 2

## Re-audit 2026-12-28 (model-iterate, 3 rounds)
- References: holotype slabs (Wikipedia media list: Sinodelphys_szalayi_7, part+counterpart), no life restoration
  on Wikipedia/Commons found; living analogues from iNaturalist research-grade: Marmosa mouse opossums
  (side face, climbing three-quarter), Didelphis virginiana (front face).
- Changes: eye 0.12 -> 0.145, dark eye mask (mouse-opossum pattern), ears 0.27 -> 0.36 with pink inner,
  thinner tail held clear of the ground (tail_angle 16, curl -42), LOD0 13.3k -> 9.8k tris (max_tris 6800).
- Map: mapHip 0.28 -> 0.21 (belly/height of the model; low, sprawling small opossum).
- Still differs: Marmosa eyes are larger still and the head rounder; feet are simple paws (no opposable hallux);
  coat colour unknown (grey kept). Face scored 1-2.
