# Kryptobaatar dashzevegi

## 1. Identity
- Kryptobaatar dashzevegi Kielan-Jaworowska 1970; Multituberculata, Djadochtatheriidae.
  Mouse-sized, rodent-like Mesozoic mammal. Look-alikes: Catopsbaatar (same family), living
  rodents (hamster/gerbil face) for soft tissue.

## 2. Age
- Djadokhta, Baruungoyot and Bayan Mandahu formations, Mongolia/China; Campanian (~75-71 Ma).
  Game Cretaceous: OK.

## 3. Size
- Skull ~3 cm (Wikipedia, Kielan-Jaworowska & Gambaryan 1994). Total length ~15 cm (AMNH
  "Ology" card: 6 in / 15 cm). Game sizeCm was 10 (impossible with a 3 cm skull) -> **15**.

## 4. Sexes and life stages
- No dimorphism known. Model: adult.

## 5. Body plan and proportions
- Skull broad, flat-topped, triangular from above with wide zygomatic arches and a short
  blunt snout (skull cast, Catopsbaatar skulls Kielan-Jaworowska et al.). Large orbits.
- Procumbent upper and lower incisors (known).
- Limbs semi-sprawling (abducted), hind feet large; jerboa-like bounding proposed
  (Kielan-Jaworowska & Gambaryan 1994). Tail long and thin (Catopsbaatar restoration).
- Head ~0.25 of head-body; tail ~0.4 of total. Model: head .20 scale, tail .42: OK.
- Face (Mammal faces rule): eyes large, dark, mid-high on the side under the brow;
  blunt muzzle with small dark nose; round upright pinnae (inferred from rodents);
  paired incisors under the nose. Model r6 scores 2.

## 6. Surface
- Short fur (normal map + light fuzz). No geometry folds.

## 7. Colour (inferred)
- Warm grey-brown, darker back, buff belly (desert rodents).

## 8. Posture and movement
- Quadrupedal, possibly bounding; burrow-sheltering. Game Ground, mapLegs 2 (gait anim),
  mapHip 0.5: left (model belly/height 0.27, hip joint ~0.5).

## 9. Physiology and ecology
- Omnivore/insectivore (sharp anterior teeth). Extratarsal spur reported (Hurum et al. 2006).

## 10. References
- Catopsbaatar life restoration, side (commons File:Catopsbaatar.jpg).
- Kryptobaatar skeleton cast, three-quarter (commons File:Kryptobaatar_dashzevegi.jpg).
- Catopsbaatar skulls, dorsal/lateral/ventral (commons File:Catopsbaatar_catopsaloides_skulls.jpg).
- Catopsbaatar skeletons, dorsal (commons File:Catopsbaatar_catopsaloides.jpg).
- https://en.wikipedia.org/wiki/Kryptobaatar ; https://www.amnh.org/explore/ology/ology-cards/040-kryptobaatar
- No front photo of the animal (extinct); face from the skull + living rodents.

## 11. Data problems
- sizeCm 10 -> 15; description "about 10 centimetres" -> 15 in EN + 9 languages, portrait
  prompt and newspecies copies. Fixed.

## Model review (2026-12-13)
- r0 (nh_cre_dino): spider-sprawl legs, lumpy fur, disc ears, bead eyes, no visible incisors.
- r6 (rebuilt on nh_pal_quad): rodent-like body raised on semi-sprawled legs, broad blunt
  head, lidless dark eyes set in, cupped round ears, small nose, paired incisors, long thin
  tail, neck fill. 9923 -> 11156 tris.

## Re-audit 2026-12-28 (model-iterate, 3 rounds)
- Refs fetched: Commons Catopsbaatar.jpg (life restoration, side), Kryptobaatar_dashzevegi.png (skull outline,
  lateral), Kryptobaatar_dashzevegi.jpg (skeleton cast, 3/4), Kryptobaatar_skull.jpg (skull views). Living face
  analogue: murid rodents (no direct photo needed beyond the restoration).
- Old: hamster-like balloon head (head_w 0.50) with a short blunt muzzle, eyes bulging on the skull top, a large
  brown nose blob, long yellow fang-like incisors.
- New: head narrower and lower (head_w 0.50->0.42, head_h 0.40->0.36) with a longer tapering snout (0.36->0.52, tip
  radius 0.21->0.125), eyes moved down onto the side of the head (Catopsbaatar restoration), smaller nose, incisors
  shortened 0.11->0.08 and slimmer, round pinnae lowered onto the skull after the head change.
- Left: eyes still a little goggle-like; limbs are builder tubes (sprawling elbows not modelled).
- LOD0 11156 -> 11156 tris. Unverified in-game.
