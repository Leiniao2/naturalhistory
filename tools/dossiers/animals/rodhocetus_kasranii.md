# Rodhocetus kasranii

## 1. Identity
- Rodhocetus kasranii Gingerich et al. 1994; Protocetidae, Archaeoceti. A four-legged early
  whale that swam mainly with its big webbed hind feet. Look-alikes: a long-snouted otter /
  crocodile-shaped seal; relatives Maiacetus, Qaisracetus.

## 2. Age
- Lutetian, ~47-46 Ma, Domanda/Habib Rahi Fm, Balochistan, Pakistan (Wikipedia). Game
  Paleogene: OK.

## 3. Size
- 2-3 m long; R. kasranii ~340-590 kg (Wikipedia; size chart on Commons ~2.9 m). sizeCm 300: OK.

## 4. Sexes and life stages
- Unknown (Maiacetus shows little dimorphism). Model: adult.

## 5. Body plan and proportions (Commons size chart after Gingerich 2001; FMNH skull casts)
- Skull ~0.2 of length, long narrow snout, heterodont teeth; nares above the upper canines.
- Body fusiform, depth ~0.15 of length; tail long and muscular, tapering, used as a rudder.
- Forelimbs short with long, probably webbed hands; hind limbs with very long, slender,
  non-weight-bearing metatarsals and toes (four toes with pointed nails) = the main paddles.
- Fluke: no evidence. The 1994 reconstruction gave it one; Gingerich et al. 2001 (complete
  hands and feet) restored a paddling hind-foot swimmer without a fluke. Followed here.
- No top view found; inferred from the size chart and protocetid skeletons.
- **Face landmarks (2026-12-14):** Face (protocetid skulls; Maiacetus/Rodhocetus restorations): long narrow toothed rostrum; slit nostrils on top a third of the way back; forehead rising to the cranium; eyes high on the side under a supraorbital shelf above the mouth corner; long gape; small external ears (still amphibious).

## 6. Surface
- Probably short fur rather than blubber (Wikipedia). Smooth skin with normal map.

## 7. Colour
- Unknown; dark grey-brown above, pale below (kept).

## 8. Posture and movement
- Surface paddler by alternate hind-foot strokes; could haul out. mapStyle Swim: OK.

## 9. Physiology and ecology
- Fish-eater of shallow Tethys coastal seas.

## 10. References
- https://commons.wikimedia.org/wiki/File:Rodhocetus_size.png (side profile; best side)
- https://commons.wikimedia.org/wiki/File:Rodhocetus_FMNH.jpg (skull, 3/4)
- https://commons.wikimedia.org/wiki/File:Rodhocetus_skull.jpg (skull with mirror: lateral + ventral)
- https://en.wikipedia.org/wiki/Rodhocetus ; Gingerich et al. 2001, Science 293:2239.
- No top or front view of the whole animal found.

## 11. Data problems
- Script docstring already says "without a fluke", consistent with Gingerich 2001.

## Model log
- 2026-12-13: limbs rebuilt in the species script (builder limbs off): short arms with long
  5-toed webbed hands, long hind legs with very long 4-toed webbed feet trailing back; smooth
  28-sided body (nh_pal_whale opt-in sides/rings/smooth_profile), thicker muscular tail.
  No fluke (sources). Verdict good; unverified in-game.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): eyes moved up under a brow shelf with lids, forehead/rostrum/jaw sculpt, dorsal slit nostrils, long lip line, small cupped ears.

## 2026-12-28 re-audit (batch 23), 2 rounds
- Refs (Commons via en/de Wikipedia media lists, also protocetid relatives): Rodhocetus_FMNH.jpg (skull, lateral), Rodhocetus.jpg (N.
  Tamura life restoration, three-quarter: dark limbs and paddles like the flanks), Rodhocetus_size.png (side silhouette with limbs),
  Maiacetus inuus lateral skeleton (Gingerich 2009, closest complete protocetid), Aegicetus skeleton, Georgiacetus restoration.
  No top view: inferred from the skeletons.
- Old: limbs and paddles painted belly-white by the whale builder's height-based countershading, an even comb of 7 equal fangs per
  side, eye r 0.013, hammered "skin" bake.
- New: limbs repainted a darker flank colour (species-local limb_colour, outside the trunk profile), basilosaurus_cetoides.heterodont_teeth
  (3 front + 4 cheek, interlocking, size 0.017), eye r 0.013 -> 0.011, quality detail skin -> none. 14638 -> 15206 tris.
