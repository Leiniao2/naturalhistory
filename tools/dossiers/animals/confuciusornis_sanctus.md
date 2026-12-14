# Confuciusornis sanctus

## 1. Identity
- Confuciusornis sanctus Hou et al. 1995; Avialae, Confuciusornithidae (pygostylian).
  Oldest known toothless beaked bird. Look-alike: a crow-sized bird with streamer tail
  (paradise flycatcher / long-tailed widowbird for the streamers).

## 2. Age
- Yixian and Jiufotang Fms, Liaoning; 125-120 Ma (Wikipedia). Game Cretaceous: OK.

## 3. Size
- Total length ~50 cm, wingspan up to 70 cm (Wikipedia; prehistoric-wildlife.com "about
  70 cm"); mass 0.2-0.5 kg. Model shows wings spread -> sizeCm = wingspan:
  sizeCm 30 -> 70 (fixed; prompt and existing_species.txt x6).

## 4. Sexes and life stages
- About half the specimens carry two long ribbon tail feathers longer than the body (probably
  males). Model: streamer form.

## 5. Body plan and proportions
- Primaries >3.5x hand length, longer than in any living bird; secondaries short (Wikipedia).
  Huge curved claw on digit I. Toothless horny beak. Short pygostyle tail + 2 racket-tipped
  streamers.
- Model span:body (bill tip to tail fan) 1.48/0.59 = 2.5 -> 1.18/0.59 = 2.0
  (70 cm span / ~33-35 cm body).

## 6. Surface
- Feathers: ragged short-secondary fan + 11 long overlapping primaries; streamers as ribbons.

## 7. Colour
- Melanosomes: grey, red-brown and black, zebra-finch-like; streamers dark (Wikipedia).
  Model: brown with dark primaries and paler underside (cell-noise square spots removed).

## 8. Posture and movement
- Flapping flier, perhaps limited; mapStyle Soar, wingBeat 3.5: OK.

## 9. Physiology and ecology
- Fish bones in one gut; omnivore: OK.

## 10. References
- https://en.wikipedia.org/wiki/Confuciusornis ; https://www.prehistoric-wildlife.com/?p=1180
- Commons: Confuciusornis restorations (side, perched), many slab skeletons (dorsal/ventral,
  wings spread - top view of the plumage outline). Front flight view inferred.

## 11. Data problems
- sizeCm 30 -> 70 (wingspan rule). Done.

## Model log
- 2026-12-13: slab membrane wings with square cell-noise patches -> short secondary fan +
  11 long overlapping primaries (the Confuciusornis long hand), big digit-I claw; span:body
  2.5 -> 2.0. 9524 -> 9572 tris. good.
