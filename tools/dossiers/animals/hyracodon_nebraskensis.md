# Hyracodon nebraskensis

## 1. Identity
Hyracodon nebraskensis (Leidy 1850); Perissodactyla, Rhinocerotoidea, Hyracodontidae ("running rhinos"). Hornless, pony-like cursorial rhinocerotoid. Look-alike: a big-headed pony / tapir-faced horse.

## 2. Age
Late Eocene (Chadronian) to Oligocene of North America (~37-26 Ma; Wikipedia gives 32-26 Ma for the genus). Game Paleogene: OK.

## 3. Size
~1.5 m long (Wikipedia), pony-sized, shoulder ~0.7-0.8 m (mount). sizeCm 150: OK.

## 4. Sexes and life stages
Unknown. Adult.

## 5. Body plan and proportions (skull photos x2, AMNH-style mount 3/4)
- Skull large and deep: depth ~0.55-0.6 of length; wedge-shaped with a blunt, fairly short muzzle ("short, broad snout", Wikipedia); model head: deep horse-like wedge (new carnivore/wedge muzzle option, blunt tip).
- Long neck with robust vertebrae (Wikipedia); model neck 0.36, angle 40 deg.
- Long slender legs, three toes (middle enlarged), unguligrade; model shoulder/length ~0.58 height:length.
- Deep chest, short tail with tuft.
- Face landmarks (Hyracodon skull, Horsfall 1912 restoration; horse as the living face analogue): eyes high and far back on a long straight face, deep rounded masseter jowls, face narrowing to a soft deep muzzle with large slit nostrils and a mobile upper lip, short gape far forward, tall pointed ears.

## 6. Surface
Short coat; light skin folds (species surface hook). Bake "hide".

## 7. Colour (inferred)
Sandy brown with darker back, pale belly, dark lower legs and muzzle.

## 8. Posture and movement
Runner: mapGait Run. mapHip 0.41 -> 0.40, mapLegFront 0.39, mapLegRear 0.82 (from FBX).

## 9. Physiology and ecology
Browser/grazer of open woodland and plains (White River Group).

## 10. References
- https://en.wikipedia.org/wiki/Hyracodon (size, limbs, snout, neck)
- Commons Hyracodon_nebrascensis.JPG (skull, lateral), Hyracodon_1.JPG (skull, 3/4, second source), Hyracodon_nebraskensis.jpg (mounted skeleton, 3/4 front)
- No top view or life restoration fetched (Commons rate-limited); width inferred from the mount.

## 11. Data problems
None.

## Model log
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): set eyes under a brow, masseter jowls, tapered face (snout_r 0.34/0.16) ending in a soft rounded muzzle with slit nostrils and a fused upper lip, short lip line, larger cupped pointed ears (0.34). Face 1 -> 2. Tris 12.2k -> 14.9k.
- 2026-12-28 model-iterate (batch 28), 5 rounds. Refs (Wikipedia media): modern restoration (side, dark bg),
  Harder (three-quarter), Knight (running side), Horsfall 1912 pair, Abel 1919 skeleton (side), AMNH mount,
  skull (side). The head was a long narrow duck-bill tube with large slit nostrils; the skull is deep
  (depth ~0.5 of length) with a blunt deep muzzle. Changes: head_h 0.37 -> 0.42, head_w 0.32 -> 0.34,
  snout 0.85 -> 0.74 with deeper root/tip (0.34/0.16 -> 0.4/0.22), deeper jaw (0.22 -> 0.25), soft muzzle pad
  moved back, nostrils 0.4 -> 0.28, eye 0.065 -> 0.075, ears shorter and rounded (0.34 point -> 0.28 round,
  as in the modern restoration), muzzle colour closer to the coat. Tested and rejected a short "round"
  muzzle (hippo-like notch). Tris 14902 -> ~15k.
