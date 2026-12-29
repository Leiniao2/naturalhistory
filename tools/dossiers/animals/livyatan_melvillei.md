# Livyatan melvillei (Livyatan)

## 1. Identity
- *Livyatan melvillei* Lambert et al. 2010; Physeteroidea, a macroraptorial stem sperm whale (with *Zygophyseter*,
  *Brygmophyseter*, *Acrophyseter*). Game group: Toothed whale.
- A sperm whale with a shorter head and huge functional teeth in both jaws, which hunted other whales.
- Closest living look-alike: the sperm whale *Physeter macrocephalus* (body, flukes, skin, colour inferred from it).

## 2. Age
- Tortonian to Zanclean, about 10-5 Ma (holotype 9.9-8.9 Ma, Pisco Fm, Peru); finds also from Chile (Bahia Inglesa),
  Argentina, South Africa, Australia (Beaumaris, ~5 Ma), California (Wikipedia "Livyatan").
- Game: firstAge/lastAge Neogene/Neogene. Matches.

## 3. Size
- Length 13.5-17.5 m, average estimate 14.6 m; skull ~3 m; mass ~57 t (Wikipedia).
- Game sizeCm 1500. Matches (no change).

## 4. Sexes and life stages
- Unknown (one skull). Physeter is strongly dimorphic (males larger, bigger head); modelled as a large adult.

## 5. Body plan and proportions
- Head (snout tip to gape corner) 17-22 % of length (vs 25-33 % in Physeter) (Wikipedia, from skull/body estimate).
  Restoration "LivyatanJF.png" ~18 %. Model: 0.365 / 1.963 = 18.6 %.
- Body depth / length: restorations 0.20-0.21 (JF, multiview). Model 0.188 (incl. hump). Width / length
  (no flippers): multiview top view ~0.17; model ~0.165.
- Skull: short, robust, broad rostrum; deep, wide supracranial basin over the whole snout (spermaceti organ), so the
  head is blunt and broad; mandible robust, each half higher than wide, about as long as the rostrum (not the
  narrow underslung rod of Physeter). Skull photos (front and 3/4, Museo di Storia Naturale di Pisa cast).
- Teeth: 18 upper, 22 lower in life (>= 40), largest 36.2 cm tall, conical, slightly recurved, interlocking.
  Model: 9 + 11 per side, exposed crowns up to ~0.05 units (~37 cm at 14.6 m).
- Eye small, just above and behind the corner of the mouth (Physeter; JF restoration). Blowhole single, S-shaped,
  front-left (inferred from Physeter).
- Flippers short, broad, rounded paddles at ~25-28 % of length (both restorations). Model chord ~0.10, length ~0.17.
- Dorsal: low hump at ~2/3 of length plus knuckles to the tail (Physeter, JF); the multiview restoration's tall
  orca fin is speculative and not followed.
- Flukes: broad, thick, triangular, straight trailing edge, median notch; span ~0.25-0.28 L (multiview top view,
  Physeter fluke photos). Model 0.29 L.

## 6. Surface
- Wrinkled "prune" skin on the flanks (Physeter) -> wavy horizontal wrinkles in geometry; knuckles in geometry;
  fine skin in the normal map (skin). Pale scars on the head (inferred).

## 7. Colour (inferred)
- Dark blue/slate grey, paler grey belly, pale lips and chin (Physeter, JF restoration); pinkish mouth; ivory teeth.

## 8. Posture and movement
- Swims with vertical fluke strokes; solitary or small groups; ambush/bite of large prey. Game mapStyle Swim,
  colonySize 1: fine. The lower jaw is marked (mark_jaw) so the game opens it on bites.

## 9. Physiology and ecology
- Apex predator of baleen whales and other marine mammals; spermaceti organ in the basin (echolocation, ramming?).

## 10. References
- Wikipedia "Livyatan" and "Sperm whale" (numbers above).
- Commons "LivyatanJF.png" - life restoration, three-quarter/side (best side profile).
- Commons "Livyatan melvillei multiview rev.jpg" - restoration, side + top (second independent source; speculative
  colour/dorsal fin).
- Commons "Livyatan skull.jpg" - skull cast, front view; "Livyatan melvillei skull.jpg",
  "Physeteroidea - Livyatan melvillei.JPG" - skull, three-quarter/side.
- Commons sperm whale photos: underwater side views (mother and calf), aerial top views ("Sperm whale Tim Cole NMFS
  crop"), fluke from behind (Kaikoura), skeletons (Lee Kong Chian museum etc.).
- Front view of a whole Livyatan: none found (skull front used, plus Physeter head-on).

## 11. Data problems
- None found: sizeCm 1500, ages, description (9 Ma, 13-17 m, 36 cm teeth) agree with the sources.

## Face (2026-12-14 face rework)
- Refs: front = head-on juvenile sperm whale (Tony Wu, tonywublog.com) + Livyatan skull cast front (Commons
  "Livyatan skull.jpg"); side = "LivyatanJF.png" restoration head + Pisa skull cast side.
- Old face scored 1: a "mushroom" front (dome over a flat upper-lip ledge, narrow jaw below), a sausage-like lower
  jaw whose rear end hung below the throat (palate sloped down to a low gape corner), a bead eye on the gape line,
  and a see-through open mouth.
- Fixes (species script only): head section with the equator lifted 0.045 and the lower half tapering to the lip
  (front = rounded shield, lip as wide as the jaw rim); palate level/slightly rising to the corner (hinge z
  -0.06 -> -0.02) with the throat dropping right behind it so the jaw blends in; lower jaw wider (0.92-1.04 x head
  half-width at rim, was 0.80-0.97), deeper (0.050-0.108) with a flatter top; a pink mouth interior (tongue/floor
  and back of the gape, darker toward the throat); eye moved up and back (0.052 above the corner, y -0.605),
  r 0.0085 -> 0.0092, with a low eye mound and brow fold. Body, length and size unchanged; LOD0 17220 tris.

## Re-audit 2026-12-28 (3 rounds)
- Refs re-checked: LivyatanJF.png (side/three-quarter), Livyatan_melvillei.jpg (blue restoration, second
  artist), Livyatan skull casts front (Livyatan_skull.jpg) and three-quarter (Livyatan_melvillei_skull.jpg),
  Physeter photos (head, mother+calf side, fluke) from the earlier Physeter audit.
- Old head kept a level Physeter-like box top and a flat front wall; both restorations show the dome highest
  over the eyes with the top line sloping to a rounded, bullet-shaped snout.
- Changes: HALF_H_TOP at y -0.985/-0.965/-0.93/-0.86/-0.76: 0.084/0.100/0.112/0.122/0.132 ->
  ~0.055/0.065/0.075/0.095/0.120 (snout tip depth ~0.6 of the head at the eyes); HALF_W at the tip
  0.070/0.092/0.108 (y -0.995/-0.985/-0.965) -> 0.054/0.077/0.095 at -0.99/-0.975/-0.95 (rounded nose
  instead of a flat face); lower teeth 0.040 -> 0.047 long, 0.0098 -> 0.0108 radius (the skull's lower
  teeth are as big as the upper ones). Body, length, flukes and data unchanged. LOD0 17220 tris (hero).
- Data: none wrong (sizeCm 1500, Neogene).
