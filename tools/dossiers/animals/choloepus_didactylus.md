# Choloepus didactylus (Linnaeus's two-toed sloth), model TwoToedSloth

1. **Identity**: Choloepodidae (Megalonychidae); two-toed sloth of N South America. Look-alike: Hoffmann's two-toed sloth.
2. **Age**: Choloepus from the Pleistocene; living. Game: Quaternary-present OK.
3. **Size**: head-body 58-86 cm, no visible tail, 4-8.5 kg (ADW). sizeCm 65 OK.
4. **Sexes / stages**: no visible dimorphism (no speculum in Choloepus); young are small copies. No form needed.
5. **Body plan** (refs/04 Buffalo Zoo side, refs2/03 face close-up front, refs2/05 mount side, refs/08 front-from-below): bigger than three-toed, longer muzzle ending in a large bare dark nose pad, small eyes, two claws on the hands and three on the feet, limbs of similar length, no tail.
6. **Surface**: long shaggy hair, parting on the belly.
7. **Colour**: buff to tan-brown coat, paler face with darker brown hair round it, dark brown limbs, black nose. Known.
8. **Posture/movement**: hangs/crawls; nocturnal. mapStyle Ground, mapHip 0.4 OK.
9. **Ecology**: folivore/omnivore.
10. **References** (Commons): refs/04 Buffalo Zoo (side, hanging); refs2/03 Shoushan Zoo (face front close-up); refs2/05 arp mount (side, face); refs/08 (front from below); refs/01-03 Paresseux deux doigts (hanging, side). No top view of crawling animal.
11. **Data**: none wrong.

Model review 2026-12-17 (w_vert2), 2 rounds: nose pad enlarged (snout_r 0.040 -> 0.050) so the big black nose reads; darker brown hood framing the pale face (nh_tree_sloth hood option). 3800-cap tris unchanged. Unverified in-game.

## 2026-12-28 re-audit (batch 23), 3 rounds
- New references (iNaturalist research grade, viewed only): C. didactylus obs263891931 (side/three-quarter, crawling across a road at
  night - long arms reaching forward, long golden-buff shaggy coat), obs109070314 (front, crawling on the forest floor: pale face,
  large dark nose pad on a tapering muzzle, small dark-ringed eyes); C. hoffmanni obs5148975 (front face close-up) and obs323458611
  (front, crawling) as second face sources.
- Old model (nh_tree_sloth): ball head with a pig-like ball snout stuck on, bead eyes, lumpy potato coat; face 0.
- New: built with bradypus_tridactylus.build_fine: sculpted head with the muzzle tapering from the facial disc (muzzle_len 0.55 head
  radii) to a big bare nose pad (half-width 0.36 head radii, brown-black) with nostrils and mouth line, eyes in plain dark rings (no
  lid), short hair on the whole face, smoother flowing coat (lock_k 0.45), brighter golden-buff coat (0.58/0.46/0.31 -> 0.62/0.50/0.34,
  tips 0.84/0.74/0.56). quality.json detail skin -> fur. LOD0 4640 -> 10426 tris. Length 1.14 still the longest side.
