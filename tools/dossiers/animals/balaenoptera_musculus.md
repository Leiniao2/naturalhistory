# Balaenoptera musculus (blue whale)

## 1. Identity
- Balaenoptera musculus (Linnaeus 1758); Balaenopteridae (rorquals), Mysticeti. The largest
  animal known. Look-alike: fin whale (asymmetric jaw colour, taller fin), sei whale.

## 2. Age
- Fossils from the Pleistocene (~1.5-1.25 Ma, Italy); living. Game Quaternary-present: OK.

## 3. Size
- Typically 24-27 m in the Antarctic, 22-24 m in the northern hemisphere; record ~29.9 m
  (female). Up to 150-190 t. Females larger than males. Game sizeCm 2500: OK (typical adult).

## 4. Sexes and life stages
- Females ~1-2 m longer; otherwise alike. Calves ~7 m at birth. Model: adult (either sex).

## 5. Body plan and proportions (side illustrations NOAA, Frederique Lucas size plate)
- Slender: max depth ~0.12-0.14 of length; body widest at the flippers.
- Head ~1/4 of length, broad, flat, U-shaped from above, with a single median rostral ridge
  from the tip to a raised splash guard in front of the paired blowholes.
- Mouth gape back to below the eye (~20 % of length); eye small, just above the mouth corner.
- 55-88 ventral throat grooves from the chin to about the navel (~half the length).
- Flippers slim and pointed, ~1/8 of length, pale below. Dorsal fin tiny (~30 cm), about 3/4
  along the back. Flukes broad (~1/4 of length), notched, with a straight trailing edge.

## 6. Surface
- Smooth skin; geometry: throat pleats, rostral ridge, splash guard. Normal map: fine ripple.

## 7. Colour
- Mottled blue-grey, paler mottles; underside paler, sometimes yellowish (diatoms); flipper
  undersides pale. Known.

## 8. Posture and movement
- Cruises 8-20 km/h, sprints to ~30 km/h; lunge-feeds; long shallow dives. Usually alone or
  in pairs. mapStyle Swim, colonySize 1: OK.

## 9. Physiology and ecology
- Krill filter feeder (up to ~4 t/day); baleen plates black, ~1 m. Throat pouch balloons in
  lunges.

## 10. References
- https://commons.wikimedia.org/wiki/File:Balaenoptera_musculus_NOAA.jpg (best side profile)
- https://commons.wikimedia.org/wiki/File:Balaenoptera_musculus_size_comparison_for_Wikipedia.png
- https://commons.wikimedia.org/wiki/File:Blue_Whale_PSF.jpg (throat grooves line drawing)
- https://en.wikipedia.org/wiki/Blue_whale

## 11. Data problems
- None.

## Model log
- 2026-12-12: own build() in the species script (finer voxel 0.007 -> decimated 16k), broad
  U-shaped rostrum, geometric throat pleats and rostral ridge, fused splash guard (the old dark
  bead row removed), socketed eyes, finer mottling. Verdict good, unverified in-game.

## Face
- Photos: Phillip Colla / Oceanlight.com 27314 and 27317 (side of head, underwater), 27331
  (near head-on from below), 07520 (splash guard head-on at the surface), 21250 and 02309
  (aerial, rostrum from above); NOAA aerial on Commons (Blue_Whale_001_noaa_body_color).
- Landmarks: gape low and almost straight from a blunt, rounded snout tip, sagging slightly
  mid-jaw, then sweeping up behind to the mouth corner; the small eye just above and behind
  the corner in a slight swelling; bowed lower jaws flare a little wider than the upper jaw
  just under the lip; flat broad U-shaped rostrum with a median ridge to a raised fleshy
  splash guard in front of the paired blowholes. No ears, no external facial hair visible.
- 2026-12-14 face rework (species script only): head loft section with a flatter rostrum top,
  a lower-jaw lip ledge (+5.5 %) and upper jaw tucked in (-3 %) along a sourced gape curve,
  a sunk gape line that rises to the corner, eye moved up to the corner (rel_z -0.18 -> -0.04)
  with a soft swelling, splash guard raised 0.006 -> 0.012, blunter snout tip; throat
  pleats now start below the lip; face swellings no longer painted fin-dark. LOD0 17200 tris.
- 2026-12-28 re-audit (b24): refs added: Commons Bluewhale877 (aerial three-quarter), NOAA side,
  Lucas size plate, MV skull/skeleton; iNaturalist research-grade obs 87356579 (underwater side
  of head and flipper), 19213839 (stranded, head-on throat), obs in the set with aerial top views
  (body widest at the flippers, U-shaped rostrum confirmed), a lunge (pleated throat). Proportions,
  fin positions (flipper ~0.23 from snout, dorsal ~0.72) and top view matched (score 2). Face was
  1: a wavy, lumpy gape (a 3 % step in the loft section at the gape aliased by the voxel remesh)
  and a bead eye. Fixed: lip ledge/upper-jaw tuck made continuous and wider (+4 % / -2 %), loft
  80 sides, voxel 0.007 -> 0.006, gape groove broader and shallower, eye r 0.0075 -> 0.0062 and
  sunk, throat pleats deeper (0.0032 -> 0.0045) and darker. LOD0 17200 -> 19200 tris.
