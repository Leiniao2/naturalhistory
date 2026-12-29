# Dinocrocuta gigantea (Dinocrocuta)

## 1. Identity
- *Dinocrocuta gigantea* (Schlosser 1903), Percrocutidae (Feliformia): a giant, hyena-like bone-cracking carnivore,
  closer to cats/nimravids than to true hyenas (Hyaenidae). Living look-alike: spotted hyena *Crocuta crocuta*.

## 2. Age
- Genus 13.7-7 Ma (Middle-Late Miocene); D. gigantea Late Miocene (Turolian), China to Spain incl. Mongolia, India,
  Pakistan, Iran, Turkey, Greece; D. algeriensis in North Africa (Wikipedia). Game Neogene-Neogene: correct.

## 3. Size
- Shoulder height ~1 m; skull ~32-40 cm (Wikipedia, citing Tseng 2009/2012).
- Mass ~200 kg for a 32.2 cm skull (later estimate), older estimates up to 380 kg.
- Head-body length not published; scaling Crocuta (shoulder 0.8 m, HB 1.3-1.6 m, skull ~0.27 m) gives ~1.9-2.3 m.
  sizeCm 200 is consistent: kept.

## 4. Sexes and life stages
- Unknown dimorphism; modelled a generic adult.

## 5. Body plan and proportions
- Skull (NNHM, Tianjin, Commons photos; side + three-quarter + front-quarter): very deep at the back with a high sagittal
  crest, strongly arched forehead (Wikipedia), broad zygomata (~0.6 skull length), short deep blunt muzzle, huge canines and
  conical crushing premolars, deep mandible.
- Postcranium poorly known -> body inferred from Crocuta/Hyaena and the Commons life restoration (File:Dinocrocuta_gigantea.jpg):
  - high withers, back sloping to a lower rump (restoration rump/withers ~0.75 in a walking pose; Crocuta ~0.85): model 0.80;
  - nose-rump : shoulder height ~1.6 (restoration), model ~1.6;
  - chest bottom ~0.42-0.5 of shoulder height (restoration 0.42; Hyaena skeleton ~0.5): model 0.40-0.44;
  - head ~0.20-0.22 of nose-rump (skull 0.32-0.40 m / HB ~1.9 m), model ~0.25 incl. flesh;
  - thick neck, head carried at or just below the withers; digitigrade, 4 toes, non-retractile claws;
  - big rounded upright ears (Crocuta; inferred); short bushy tail ~0.2-0.25 HB, dark brush.
  - Front view (Crocuta front photo): narrow chest, legs close together, head about as wide as the chest.
  - No top view of the animal found (searched Commons "Spotted hyena from above" and web): inferred from Crocuta - slim,
    widest at the chest/shoulders, narrow waist.

## 6. Surface
- Short coarse fur, longer crest along neck/withers (restoration); normal map only (skin detail).

## 7. Colour (inferred)
- Restoration: sandy/tawny brown, dark transverse flank and leg stripes, dark muzzle, dark crest and tail brush.
  Crocuta alternative would be spots. Followed the restoration.

## 8. Posture and movement
- Hyena-like walk/lope; mapStyle Ground, mapLegs 2 (as other quadruped carnivores). Solitary or small groups (colonySize 2 ok).

## 9. Physiology and ecology
- Hypercarnivore/bone-cracker; bite marks on Late Miocene herbivore bones show active hunting and scavenging (Tseng 2012?).
  Savanna/steppe of the Hipparion fauna.

## 10. References
- refs (scratch): 04 Dinocrocuta_gigantea.jpg - life restoration, side (best side profile)
  https://commons.wikimedia.org/wiki/File:Dinocrocuta_gigantea.jpg (CC BY 3.0)
- Dinocrocuta_NNHM.jpg, Dinocrocuta_gigantea_NNHM.jpg - skulls, three-quarter / front-quarter (Beijing NNHM)
- Dinocrocuta.jpg - skull side; Dinocrocuta-Tianjin_Natural_History_Museum.jpg - skull quarter; 巨鬣狗 1/2/4 - skull/mandible, other angles
- Crocuta crocuta front, Crocuta crocuta Etosha 2011 (three-quarter), Masai Mara (side-quarter) - living analogue
- Die vergleichende Osteologie 1821, Hyaena hyaena skeleton (side) - limb proportions
- https://en.wikipedia.org/wiki/Dinocrocuta ; Tseng 2009 Biol J Linn Soc (cranial FEA); Tseng & Binder 2010 Zool J Linn Soc
- No dorsal view found (two searches).

## 11. Data problems
- mapHip 0.47 -> 0.39 to match the rebuilt model's belly/height (builder print). sizeCm, ages, description: fine.

## Face (2026-12-14 face rework)
- Refs: spotted hyena front face (Commons "Hyena Standing in Profile (21819925310)", head-on crop) and side profile
  (Commons "Crocuta crocuta.jpg"), plus the NNHM / Tianjin D. gigantea skulls for the domed forehead and short deep muzzle.
- Old face scored 0-1: tube muzzle wider at the bulbous end than at its base, bead eyes with a floating lid, narrow
  pointed ears, no cheeks, no mouth line.
- New head (8 rounds): own lofted head with superellipse sections and radial offsets for brow ridges, broad zygomatic
  cheeks (+0.095 L) and masseters, hanging upper lips over a set-in chin; muzzle tapering from 0.44 L wide / 0.57 L deep at
  the stop to 0.28 / 0.39 L at the blunt front; dark almond eyes (r 0.026) under the brow at t 0.49, looking forward-out;
  big round-topped cupped ears (0.15 m, half-width 0.064) set wide on the crown, pale inside with dark rims; a smaller,
  deeper black rhinarium with nostrils; dark lip line round the front (arch + philtrum) back to the gape below the eye.
  The forehead dome stays more arched than Crocuta's straight profile, following the Dinocrocuta skull. LOD0 12632 -> 18782 tris.

## Re-audit 2026-12-28 (b20, 4 rounds)
- New refs: iNaturalist research-grade Crocuta crocuta (obs 19079815 head-on face; obs 82251062 side head; obs 21020873
  walking side). Commons Dinocrocuta skull/restoration search timed out under rate limiting; earlier skull notes above used.
- Face corrections (Crocuta face as the living analogue; skull keeps the deep, short muzzle): crown dome lowered
  (top 0.385 -> 0.315 head units) so the forehead runs in a straighter line to the nose as in hyena profiles; cheeks
  widened (half-width 0.355 -> 0.395 at t 0.34); eyes moved down to the stop and turned more forward (eye ray
  x 1.0 -> 0.75, forward 0.55 -> 0.80), bigger (r 0.026 -> 0.030) and less sunk; smaller dark eye surround (no goggles);
  rhinarium broader and flatter, set back flush with the muzzle front (was a protruding ball); whole muzzle darker
  (face mask from t 0.50, amount 0.80) as in Crocuta; ears larger (0.15 -> 0.19 m, half-width 0.064 -> 0.088) with darker
  grey-brown insides. Body unchanged (proportions already matched: nose-rump : shoulder ~1.6). 18782 -> 18784 tris.
- Left: the face is still a loose match (muzzle front rounder than a hyena's); Dinocrocuta soft tissue is inferred.
  Unverified in-game.
