# Mesopithecus pentelicus - dossier

## 1. Identity
Mesopithecus pentelicus (Wagner, 1839); Cercopithecidae, Colobinae. A slender, langur-like early leaf monkey of the
Late Miocene of Europe and western Asia (type locality Pikermi, Greece). Closest living look-alike: grey langurs
(Semnopithecus entellus), which it resembles in limb proportions (Delson; Youlatos).

## 2. Age
Genus Late Miocene to Late Pliocene, ~8.2-2.6 Ma (Wikipedia); M. pentelicus Turolian, ~8-5 Ma. Game: Neogene-Neogene. OK.

## 3. Size
Head-body ~40 cm (Wikipedia) to ~45-55 cm implied by mass; body mass mean 13 kg males (10-15), 9 kg females (7-11)
(Pikermi series, via Harvati & Frost / Delson). Tail long, ~1-1.3 x head-body (inferred from langurs; caudal series in
Gaudry/Stromer reconstruction is long). Game sizeCm 45 = head-body (tail excluded by MeshSpan body share): kept.

## 4. Sexes and life stages
Moderately dimorphic in mass (13 vs 9 kg) and canine size. Model: generic adult; no visible sex features.

## 5. Body plan and proportions
Measured on Stromer 1910 / Gaudry 1862 skeletal reconstruction (side) and langur photos:
- skull short, rounded cranium, short colobine face; skull length ~0.29 x shoulder-hip distance;
- slender trunk with deep ribcage, hips slightly higher than shoulders in quadrupedal stance;
- long slim limbs, forelimb a little shorter than hindlimb (intermembral ~0.8-0.85, langur-like);
- hands digitigrade on the ground, long feet with raised heel and opposable hallux; 5 digits (4 modelled + hallux);
- eyes forward-facing under a brow; small rounded ears;
- tail long, carried arched up then hanging back when walking (langur photo).
Model (final): height/length 0.45 incl. tail; belly at 0.53 of height (mapHip 0.53); head-body ~0.53 model units, tail ~0.62.

## 6. Surface
Short dense fur: normal map (detail "fur"). Geometry: limb musculature, brow ridge, cheeks, fingers, nails.

## 7. Colour (inferred)
Unknown. After Semnopithecus and the Zhaotong restoration: grey-brown coat, darker back, pale belly and inner
limbs, paler crown and pale cheek fringe framing a large dark bare face, dark ears, hands and feet, tail darker at tip.

## 8. Posture and movement
Semi-terrestrial quadruped (elbow, calcaneus and phalanges; disputed - some calcaneal analyses say arboreal).
Walks on all fours on the ground, climbs; troops. Game: mapStyle Ground, mapLegs 2 (quadruped), colonySize 4: fine.

## 9. Physiology and ecology
Mixed diet: hard seeds plus leaves (dental microwear); woodland/savanna mosaics with trees.

## 10. References
- Side skeleton: Stromer 1910 Lehrbuch der Palaeozoologie fig. 173 (after Gaudry 1862), Wikimedia Commons
  "Mesopithecus skeleton from Stromer E 1910 ..." - best side profile.
- Mounted elements (skull, fore- and hindlimb), MNHN Paris, Commons "Mesopithecus pentelici skeleton.JPG" - second source for limb lengths.
- Life restoration, three-quarter: Commons "Mesopithecus pentelicus from Zhaotong, China.jpg".
- Front/head-on: Commons "Southern plains grey langur (Semnopithecus dussumieri) female", "Face of monkey Sri Lanka" (living analogue).
- Three-quarter / walking: Commons "20191216 Semnopithecus entellus, Pushkar" (quadrupedal, tail arched).
- Group side views: Commons "20191218 Semnopithecus entellus, Jaigarh Fort".
- Text: https://en.wikipedia.org/wiki/Mesopithecus ; Pikermi body mass (Delson; Harvati & Frost, Acta Palaeontologica Romaniae 5).
- No top view found (Wikimedia "Hanuman langur from above" and a web search); dorsal outline inferred from the
  skeleton (narrow, deep ribcage) and three-quarter photos.

## 11. Data problems
- mapHip 0.54 -> 0.53 (new model's belly line). No other errors; sizeCm 45 kept.

## Face
Living analogue: grey langurs (Semnopithecus). Front: Commons "Southern plains grey langur (Semnopithecus dussumieri)
female head" and "Northern plains gray langur (Semnopithecus entellus) head Udaipur"; side: Commons "Hanuman Langur
(Semnopithecus entellus) side view"; three-quarter: "Face of monkey Sri Lanka". Measured landmarks (head width ~0.10
model units): eyes 0.27 head width apart, eye diameter ~0.09 head width, mostly dark-brown iris, set in shallow
orbits under a straight brow ridge with dark brow hairs; nose 0.016 below and ~0.027 ahead of the eyes, small with
down-and-out slit nostrils; mouth 0.034 and chin 0.046 below the eyes, a nearly straight mouth line, pouting lower
lip and receding chin; bare dark face a rounded shield from brow to chin framed by pale cheek fringe and pale crown;
ears small, dark, tall-oval, a little above eye level ~0.057 behind the eye.
Face rework (2026-12-13): the old head was a dark ball snout with bead eyes, no brow, mouth or nostrils and disc ears.
Rebuilt as a flat face plate, brow bar, cheekbones, short rounded muzzle with nose pad, lips and chin, carved orbits,
nostrils and mouth line, langur eyes with upper lids, tall cup ears; the head is fused finer (voxel 0.0024, head kept
at ~5.7k tris by a head-weighted decimation in the species script). Body unchanged.

## Model log 2026-12-28 (model-iterate batch 28, 3 rounds)
- New refs: iNaturalist research-grade Semnopithecus entellus (face front, sitting side), Wikipedia media
  (Zhaotong restoration three-quarter, Gaudry fig. 31 skeleton side, MNHN mount).
- Face: muzzle pulled back ~0.004 (nose pad 0.018 -> 0.0135 ahead of the eyes) so the dark face is flat and
  langur-like instead of a protruding baboon nose; cheek fringe puffs reduced ~10%. Face front/side ~2.
- Limbs ~15% thicker (fur volume, after the Zhaotong restoration), tail base 0.019 -> 0.022.
  Tris 10646 -> 10646. Remaining: limbs still read slim, small knee seam at the hind leg.
