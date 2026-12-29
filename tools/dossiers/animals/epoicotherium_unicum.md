# Epoicotherium unicum

## 1. Identity
- Epoicotherium unicum Simpson 1927; Epoicotheriidae, Palaeanodonta. A tiny, highly fossorial
  "rapid-scratch" digger. Look-alikes: golden moles (Chrysochloridae), marsupial mole.

## 2. Age
- Early Oligocene (Orellan), White River Group, North America (Rose & Emry 1983). Game
  Paleogene: OK.

## 3. Size
- Small, about mole size (skull ~3 cm; Rose & Emry 1983). Game sizeCm 20: plausible, kept.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions
- Skull and forelimb convergent with golden moles/talpids: narrow pointed snout, reduced eyes,
  no external ears (inferred), very robust short forelimbs with enlarged digging claws, short
  hind limbs, short tail (Rose & Emry 1983, J. Morphol. 175:33; Wikipedia Epoicotheriidae).
- Model r2: compact egg-shaped trunk (length 0.72 -> 0.58), back continuous from snout to
  rump, 3 large claws per forefoot, tiny eyes, no ears, tail 0.12.
- Face landmarks (golden moles Chrysochloridae as the living face analogue; palaeanodont skull): leathery shovel nose pad with forward nostrils, eyes tiny and hidden in fur, mouth small and under the snout, no external ears.

## 6. Surface
- Fur (inferred). Normal map only.

## 7. Colour
- Unknown; sandy fawn (golden-mole-like) with paler belly (inferred).

## 8. Posture and movement
- Subterranean burrower in loose sediment. mapStyle Ground, mapDefense Hide: OK.

## 9. Physiology and ecology
- Insectivore (ants, termites, larvae); game diet "Carnivore" kept (insect eaters use it).

## 10. References
- https://pubmed.ncbi.nlm.nih.gov/30053775/ (Rose & Emry 1983, skull + postcranium)
- https://en.wikipedia.org/wiki/Epoicotheriidae
- No life photo, top or front view found; body inferred from golden moles (Amblysomus,
  Chrysochloris) side and dorsal photos.

## 11. Data problems
- None clear (size not given precisely in sources).

## Model log
- 2026-12-13: removed squared hump (flat-capped neck tube r 0.15 -> 0.11, forelimb shoulder
  masses fore_r 0.07 -> 0.052) and covered the trunk with one smooth egg; shorter trunk,
  shorter tail. Tris 9544 -> 9544.
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): tiny set-in eyes instead of beads, nose pad with carved forward nostrils (face_res 1). Face 1 -> 2. Tris 9.5k -> 10.8k.

## Model iterate 2026-12-28 (b27 re-audit)
- Refs: Wikipedia "Palaeanodonta 4" montage (bottom panel: Epoicotherium-type epoicotheriid, side life
  restoration: mole body, pinkish pointed snout, tiny eyes, short tapering tail, big fore claws). No
  top/front view: inferred from golden moles / talpids.
- r0 scored face 1, colour 1: bulbous head wider than the shoulders with a pinched tube snout and a
  pink disc with two big black nostril balls; pale sandy coat; lumpy fur noise.
- r1-r5: head narrowed (head_w 0.48 -> 0.38, head_h 0.38 -> 0.30), wedge muzzle (no bulb) shortened
  0.9 -> 0.65 with a pink tip (muzzle_col), smaller nostrils (0.25 -> 0.16), small set eyes (0.036,
  lids), body egg extended forward to hide the shoulder ridge, darker grey-brown coat, fur noise
  halved, tail 0.12 -> 0.20. Tris 10.75k -> 10.77k. Unverified in-game.
