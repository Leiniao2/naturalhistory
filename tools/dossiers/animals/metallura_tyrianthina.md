# Tyrian metaltail (Metallura tyrianthina)

Model: `tools/blender/metallura_tyrianthina.py` -> `Models/Species/TyrianMetaltail` (male, hovering) and `TyrianMetaltailFemale` (`--female`).

## Reference
Wikimedia Commons refs 01-08 (01, 03, 08: males; 07: female in the hand, close-up; 05: hovering, showing the tail).
- **Male:** muted bronze-green, brighter and spangled on the crown. The throat gorget is dark green-black and shows emerald only in the light. Small white spot behind the eye. Fine straight black bill, about head length. Dusky brown wings. Coppery-red to purple "metal" tail.
- **Female (strong dimorphism):** green upperparts, but the throat and breast are cinnamon-rufous, speckled with green spots; same coppery tail.

## Comparison (r1)
- Head: a ball sphere on an egg body.
- Colour: neon green, glossy (roughness 0.35); the gorget was glowing emerald rather than dark.
- Bill: thick at the base.
- Wings: thin blades (chord 0.11), grey.
- Tail: violet-pink.
- No female.

## Rounds
- **r2:** wedge head (`head_loft`, 5 stations; flat forehead into the bill); fused body at finer resolution (max_tris 2400 -> 5000); `nh.eye`; wings broader (chord 0.15) and brown; tail recoloured copper/purple; new `--female` (cinnamon underparts with green spots) and species.json `femaleModel`.
- **r3:** colours muted (GREEN 0.15/0.30/0.08); gorget darkened to near-black with a sparse emerald glitter; bill thinner and longer (base r 0.0075, tip at -0.155); smaller postocular spot; roughness 0.55. Male and female each 6516 tris (male was 2944). Remaining: the eye socket is a little bulgy. Unverified in-game.
