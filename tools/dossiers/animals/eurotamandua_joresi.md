# Eurotamandua joresi

## 1. Identity
- Eurotamandua joresi Storch 1981; Eurotamanduidae, "Afredentata"/Pholidotamorpha (pangolin
  stem relatives, scaleless). Messel Pit, Germany. Look-alike: a tamandua (arboreal anteater),
  stockier, with a shorter snout.

## 2. Age
- Middle Eocene (Lutetian, ~47.8-46.3 Ma; Wikipedia, Messel). Game Paleogene: OK.

## 3. Size
- ~90 cm long incl. tail (Wikipedia; Messel skeleton, scale bar 50 mm). Game sizeCm 90: OK.

## 4. Sexes and life stages
- One complete skeleton; dimorphism unknown. Model: adult.

## 5. Body plan and proportions (Messel skeleton photo; N. Tamura restoration)
- Tail ~0.4 of total length, thick at the base, tapering; probably prehensile.
- Head ~0.15 of total; elongate tapering, toothless snout, but much shorter and less tubular
  than Myrmecophaga.
- Trunk stout, rounded, back gently arched; legs moderately short, stout; big curved claws
  on the forefeet (third digit largest); plantigrade hind feet.
- Small round ears; small eyes.
- Face landmarks (tamandua as the living face analogue; Messel skeleton): long slightly down-curved tube snout, tiny mouth at the tip, small dark eyes set in, small nose pad with forward nostrils, upright rounded oval ears clearly visible.

## 6. Surface
- No scales preserved (scaleless). Short fur (inferred, normal map). quality.json detail
  "shell" was wrong for a furred mammal -> "skin".

## 7. Colour
- Unknown. Follow restoration/tamandua: tan-olive body, darker back.

## 8. Posture and movement
- Quadrupedal walker, partly arboreal; digging forelimbs. Game Ground, mapLegs 2.
  Measured on the new FBX: legs at 0.25 / 0.61 of length (long tail) -> added mapLegFront 0.25,
  mapLegRear 0.61; hip joint ~0.53-0.64 of height -> mapHip 0.25 -> 0.55.

## 9. Physiology and ecology
- Myrmecophagous (ants/termites); forest. Game diet Carnivore (the game's insectivore bucket): OK.

## 10. References
- File:Eurotamandua_NT_small.jpg - N. Tamura life restoration, side (best side view).
- File:Eurotamandua_joresi.png - Messel skeleton, dorsolateral slab (second source; skeleton).
- No front, top or three-quarter view found (Commons rate-limited); inferred from the skeleton
  and Tamandua. The photo row repeats the restoration in three columns (nothing else found).

## 11. Data problems
- mapHip 0.25 -> 0.55; mapLegFront/Rear added (0.25/0.61); quality detail shell -> skin.

## Classification note (2026-12-13)
- Kept in "Pangolin": first described as an anteater, later allied with pangolins (Pholidota) or palaeanodonts; disputed.

## Model log
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): set eyes with lids, nose pad + nostrils, tiny mouth at the tip, snout tilt 8 -> 12 deg, cupped rounded ears 0.14 -> 0.24. Face 1 -> 2. Tris 11.4k -> 13.3k.

## Model iterate 2026-12-28 (b27 re-audit)
- Refs (Wikipedia media list): "Eurotamandua NT small" (Tamura, side life restoration), "Eurotamandua
  joresi" Messel slab (dorsal-ish skeleton). Tamandua used for the face (closest look-alike).
- r0 scored silhouette 1: stiff thick cone tail (r 0.085), pillar legs making the shoulders and haunches
  read as two square blocks, head carried level, snout with a bulb tip.
- r1-r3: tail r 0.085 -> 0.06, length 0.72 -> 0.78, curl -12 -> -28 (tapering, prehensile-looking);
  trunk slimmer (width 0.15 -> 0.13) with a fuller mid-trunk egg; pillar legs thick 0.9 -> 0.75;
  neck 10 -> 20 deg (head raised as Tamura); wedge snout (no bulb), 1.15 -> 0.92 long, root r 0.27;
  fur noise 0.6. Tris 13.25k -> 13.3k. Unverified in-game.
