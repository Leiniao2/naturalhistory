# Mesonyx obtusidens

## 1. Identity
Mesonyx obtusidens Cope 1872; Mesonychidae ("Mesonychia"), hoofed predatory mammals. Wolf-like cursorial carnivore with small hooves. Look-alike: a big-headed wolf.

## 2. Age
Early-middle Eocene, ~53-42.8 Ma (Wikipedia; Bridgerian-Uintan). Game Paleogene: OK.

## 3. Size
1.25-1.5 m long without tail, 20-55 kg (Wikipedia); basicranial skull length 27.9 cm. sizeCm 150 (body length): OK.

## 4. Sexes and life stages
Unknown. Adult.

## 5. Body plan and proportions
- Big head (skull ~0.2 of head+body) with a strong sagittal crest, long, deep muzzle, blunt teeth.
- Digitigrade legs, long; toes ending in small hooves (Wikipedia); model 4 hoof-nails per foot.
- Long tail (~0.5 of body), deep chest. Shoulder ~0.5 of head+body (restorations).
- Model: shoulder 0.62 -> 0.74, width 0.13 -> 0.16, head_len 0.32 -> 0.38 with the carnivore wedge muzzle and a sagittal crest ridge.
- Face landmarks (Mesonyx skull; wolf as the living face analogue): eyes set under a brow at the stop, broad zygomatic cheeks, long muzzle tapering in depth to a black nose leather with side nostrils, long gape with flews, large pointed ears.

## 6. Surface
Short fur; bake only.

## 7. Colour (inferred)
Grey-brown with darker back stripes and dark lower legs, pale belly.

## 8. Posture and movement
Trotting runner, mapGait Run. mapHip 0.40 -> 0.41, mapLegFront 0.31, mapLegRear 0.68 (from FBX).

## 9. Physiology and ecology
Carnivore/scavenger of floodplains and forests.

## 10. References
- https://en.wikipedia.org/wiki/Mesonyx (size, mass, skull, hooves, age)
- Commons File:Mesonyx.jpg - Charles R. Knight 1896 restoration (3/4 front-side): thylacine-like, big head, pointed ears, dark back stripes, ringed tail.
- Only one image could be fetched (Commons HTTP 429); no skeleton photo or front view found in this session.
- No top view found; inferred from the wolf-like skeleton.

## 11. Data problems
None.

## Model log
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): set eyes (0.085) under a brow, stop, cheek flare, flews, muzzle tapering in depth (sculpt) to a nose pad with side nostrils, long lip line, cupped pointed ears 0.24 -> 0.34. Face 1 -> 2. Tris 12.8k -> 17.1k.

## Re-audit 2026-12-28 (model-iterate, 3 rounds)
- Refs fetched: Commons Mesonyx.jpg (Knight 1896, 3/4 side), "Mesonyx model reconstruction at the Natural History
  Museum, London.jpg" and "Natural History Museum, London Mesonyx.jpg" (life-size model, 3/4 and side, 2nd source),
  Mesonyx_reconstruction.jpg (drawing, side), Mesonyx_obtusidens.jpg (restoration, side), Mesonyx_obtusidens_Cope.jpg
  (limb bones). Still no skeleton mount photo, no true front/top view.
- Old: ball cranium on a tapering tube snout, pointed nose, cupped ears baked black, neck long and raised (30 deg),
  thin legs/tail, a tall fin-like sagittal crest.
- New: long low cranium wedge so the big head tapers into a deep blunt muzzle (tip radius 0.13->0.19, width/height
  0.9->0.68, snout 0.8->0.74), crest reduced, neck shorter/lower/thicker (0.27/30deg/0.10 -> 0.25/22deg/0.12),
  thicker legs (fore 0.058->0.066, hind 0.07->0.078) and paws (0.035->0.045), thicker tail (0.05->0.065), warmer
  tawny coat (NHM model), pointed ears fused into the head (bake clean).
- Left: legs/paws are builder columns; hoof-like nails are small.
- LOD0 17105 -> 16759 tris. Unverified in-game.
