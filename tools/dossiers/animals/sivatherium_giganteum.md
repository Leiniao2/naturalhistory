# Sivatherium giganteum - dossier

## 1. Identity
Sivatherium giganteum (Falconer & Cautley 1836), Giraffidae (Sivatheriinae). A massive, short-necked,
okapi-like giraffid with two pairs of ossicones. Closest living look-alike: okapi (body plan), with a moose-like
head silhouette from the broad palmate rear ossicones.

## 2. Age
Genus late Miocene - early Pleistocene, ~7-0.8 Ma (Wikipedia). PBDB genus record: first 23.0-? Ma (Aquitanian, likely
misassigned material), last 1.8-0.012 Ma (Late Pleistocene). S. giganteum: Pliocene - early Pleistocene of the Siwaliks, last ~1 Ma.
Game: Neogene -> Quaternary. OK.

## 3. Size
- Shoulder height ~2.2 m, total height ~3 m (Wikipedia).
- Mass ~1,246 kg mean (857-1,812 kg; Basu et al. 2016), older estimate 400-500 kg.
- Iofrida 2022 skeletal (1 m bar): nose-rump ~3.5 m, withers 2.25 m, rump 2.0 m, top of ossicones ~3.2 m.
- sizeCm 400 (body length incl. tail) - OK.

## 4. Sexes and life stages
Dimorphism in ossicones is uncertain (some skulls lack the big rear pair - possibly females). Modelled: adult with full
rear ossicones (the recognisable form).

## 5. Body plan and proportions (Iofrida 2022 skeletal, checked vs. Abel 1919 skull and the Warsaw / MEPAN mounts)
- total height : nose-rump length ~0.91; withers : length ~0.65; rump lower than withers (~0.88x).
- chest depth ~1.05 m (0.30 of length); ground-belly ~1.25 m (0.36 of length; 0.39 of total height).
- head ~0.75 m (0.21 of length), deep and broad; held ~20-40 deg below horizontal.
- neck short, very thick, rising ~45 deg from powerful shoulders with tall withers spines.
- limbs erect, unguligrade, 2 hoofed toes; robust (graviportal) but long cannons.
- rear ossicones: from the back of the skull a stout stem runs out sideways (nearly horizontal), curves up at ~40 deg
  from vertical, and widens into a broad flattened palm with short blunt tines on its upper rim (front view: U/V,
  tip span ~2.5x skull width, Abel 1919; side view: broad blade, Iofrida). Small conical anterior ossicones over the orbits.
- tail short, tufted, to about the hock.

## 6. Surface
Short coat (inferred from giraffids). Geometry: muscle masses, withers, ossicone palms and tines. Normal map: fine skin.

## 7. Colour (inferred)
Unknown; restorations vary (giraffe-like blotches in museum models, plain brown or okapi-striped in drawings). Kept: plain
brown coat, darker back, paler belly and pale lower legs; ossicones dark at root, pale at the tines.

## 8. Posture and movement
Walk/trot like large ruminants; small groups. mapStyle Ground, mapLegs 2 OK. mapHip 0.44 -> 0.38 (belly/total height of
the new model 0.38; skeletal 0.39).

## 9. Physiology / ecology
Mixed feeder (browse + grass); savanna, open woodland. Herbivore OK.

## Face (face rework 2026-12-14)
Refs: okapi front + side head photos (Commons), Harder paintings (side), Warsaw model, Abel 1919 and MEPAN skulls (front).
Old face scored front 1 / side 0-1: builder tube snout, bead eyes with a stuck-on lid, ears hidden under the ossicone
stems. New: the script's own lofted head (14 measured rows): skull widest across the orbits (0.49 head length),
flat broad forehead, deep jaw angle (0.60 HL deep) with masseter cheeks, slightly convex moose-like nose into a broad
muzzle (0.35 HL wide) with overhanging upper-lip lobes, comma nostrils, mouth line and cleft, a small chin; eyes high on
the side (t 0.31) under a bony rim, eye r 0.021->0.025; broad okapi-like ears (0.46 HL) set low behind the eyes under the
rear ossicones, held out and up, dark inside; front ossicones moved back over the orbits (t 0.40->0.33). Darker muzzle,
pale lips/chin (inferred). Body, neck and rear ossicones unchanged.

## 10. References
- Side (skeletal): Ivan Iofrida 2022, https://commons.wikimedia.org/wiki/File:Sivatherium_giganteum_skeletal.png (best side view, scale bar)
- Front (skull): Abel 1919, https://commons.wikimedia.org/wiki/File:Sivatherium_skull,_from_Abel,_O._(1919)._Die_St%C3%A4mme_der_Wirbeltiere.jpg
- Front (skull, real fossil): https://commons.wikimedia.org/wiki/File:MEPAN_Sivatherium.jpg
- Three-quarter (mount): https://commons.wikimedia.org/wiki/File:Sivatherium_giganteum_skeleton.jpg
- Three-quarter rear (restoration drawing): https://commons.wikimedia.org/wiki/File:Sivatherium_(PSF).png
- Three-quarter (museum models): https://commons.wikimedia.org/wiki/File:Sivatherium_Warsaw.jpg , https://commons.wikimedia.org/wiki/File:Sivatherium_giganteum_2.jpg
- Side (painting): Heinrich Harder, https://commons.wikimedia.org/wiki/File:Sivatherium_hharder.png
- Ossicone fossil: https://commons.wikimedia.org/wiki/File:Sivatherium_ossicone.jpg
- Living relative: okapi photos (Commons, Okapia johnstoni).
- Text: https://en.wikipedia.org/wiki/Sivatherium ; PBDB taxa/single.json?name=Sivatherium
- No top view found: inferred from the skeletal + okapi (broad barrel chest, narrower loins).

## 11. Data problems
- mapHip 0.44 -> 0.38 (fixed; matches new model and skeletal).
- sizeCm, ages, description: OK.

## Re-audit 2026-12-28
- Refs re-fetched: Commons "Sivatherium giganteum skeleton.jpg" (3D mount, three-quarter), "Sivatherium Warsaw.jpg"
  (museum model, three-quarter), "Sivatherium (PSF).png" (rear three-quarter drawing); okapi captive photos (iNat) for
  the face.
- Before: builder legs = ellipsoid muscle blobs (lumpy forearms and gaskins, knobby joints), eyes small (r 0.025).
- Fixes: the lofted giraffid legs of samotherium_boissieri.py (knee .50 / hock .54 of chest floor with point of hock,
  fetlock, cloven hooves) with stout radii for this graviportal giraffid (leg_r 0.085 -> 0.105/0.10); eye r 0.025 ->
  0.031 (okapi-sized). Body, head and ossicones unchanged (they matched the skeletal).
- mapHip 0.38 -> 0.37 (builder belly 0.653 / height 1.763). Longest side = length (1.89 vs 1.76).
- Left: the 3D mount shows a longer, more upright neck than the Iofrida skeletal followed here.
