# Amphicyon ingens (Giant Bear-dog)

## 1. Identity
- *Amphicyon ingens* Matthew 1924; Amphicyonidae (bear-dogs), Carnivora. Largest North American amphicyonine.
- Closest living look-alikes: none in the family; body like a brown bear on longer legs, head like a huge wolf, tail long like a big cat's.

## 2. Age
- PBDB (Amphicyon ingens): 16.3-12.5 Ma (Burdigalian-Serravallian); Wikipedia: early-middle Barstovian, 15.8-14.0 Ma.
- Game: Neogene-Neogene. OK.

## 3. Size
- Mass ~550 kg (Sorkin 2006; Figueirido et al. 2011 regression range for the genus; Wikipedia "Amphicyon").
- Length ~2.5 m, shoulder height ~1.2 m (popular summaries; consistent with brown-bear mass).
- Game sizeCm 250: consistent. No change.

## 4. Sexes and life stages
- Strong dimorphism in the genus (A. major males ~212 kg vs females ~122 kg; A. giganteus 317 vs 157 kg). Model = adult male.

## 5. Body plan and proportions (measured)
Sources: AMNH mount (lateral-quarter photo and white-background three-quarter photo), AMNH silhouette diagram, Siliceo et al. A. major skeletal + restoration (lateral), Uchytel A. ingens restoration, Sansan A. major mount.
- Skull length : head-body ~0.26-0.31 (AMNH silhouette 130/425 = 0.31; Uchytel 0.26; Siliceo A. major 0.20 - ingens has the relatively bigger skull). Model: 0.52 / ~1.85 = 0.28.
- Skull: long snout, high sagittal crest, deep mandible, very large canines (largest of any amphicyonine). Closed head depth at back ~0.42-0.5 skull length (A. major skull MNHN).
- Shoulder height : head-body ~0.5-0.6 (AMNH silhouette 0.59; Uchytel 0.47 crouched). Model 1.15/1.85 = 0.62 (top of shoulder incl. fur).
- Trunk depth : shoulder height ~0.49 (AMNH mount). Belly clearance/height ~0.45 (mapHip 0.44 kept).
- Neck: wide, bear-like, moderately long in mounts.
- Limbs: long upper segments, robust forelimbs; semi-plantigrade (ursid-like), five digits, non-retractile claws.
- Tail: long (up to 28 caudals), thick base, ~0.45-0.55 head-body. Model ~0.5.
- Ears: small-medium, rounded-triangular (inferred; restorations differ).

## 6. Surface
- Fur, moderate length (inferred). Geometry: smooth fur mass; fine texture in normal map ("skin" bake).

## 7. Colour (inferred)
- Restorations range from grey-buff (Uchytel) to tawny brown (Siliceo, Mascall mural). Model: warm brown, darker back, paler belly, darker muzzle, black nose, dark lip line.

## 8. Posture and movement
- Walking quadruped, semi-plantigrade; ambush/grappling predator of horses and camels; solitary. mapStyle Ground, mapLegs 2, mapHip 0.44, colonySize 1: OK.

## 9. Physiology and ecology
- Hypercarnivore/omnivore; plains, savanna and open woodland of Nebraska, California, Colorado, New Mexico.

## 10. References
- Side (best): https://commons.wikimedia.org/wiki/File:Amphicyon_major_skeletal_remains_reconstruction.jpg (Siliceo et al., skeleton + restoration, lateral, A. major)
- Side restoration: https://commons.wikimedia.org/wiki/File:Amphicyon-ingens_reconstruction.jpg (Uchytel, lateral-quarter)
- Side silhouette: https://commons.wikimedia.org/wiki/File:Amphicyon_ingens_(собакомедведь).jpg (AMNH mount with body outline)
- Three-quarter front: https://commons.wikimedia.org/wiki/File:Amphicyon_ingens_White_Background.jpg (AMNH mount)
- Quarter: https://commons.wikimedia.org/wiki/File:Amphicyon_AMNH.jpg, https://commons.wikimedia.org/wiki/File:Amphicyon_ingens.JPG (AMNH mount, two photographers)
- Second mount: https://commons.wikimedia.org/wiki/File:Amphicyon_longiramus_FLMNH.jpg (front-quarter), Sansan A. major mount (rear-quarter)
- Skull: https://commons.wikimedia.org/wiki/File:Amphicyon_major.jpg (MNHN, lateral)
- Life scenes: Mascall mural (John Day Fossil Beds) - lateral running.
- Text: https://en.wikipedia.org/wiki/Amphicyon ; PBDB taxa/single.json?name=Amphicyon ingens
- No true front (head-on) view and no top view found (Wikimedia searches "Amphicyon", "Amphicyonidae", "Amphicyon restoration", "skull dorsal"; web search). Width inferred from three-quarter mounts and brown bear / wolf proportions.

## 11. Data problems
- None found. sizeCm 250, ages, map fields and description agree with the sources.

## Face
- Refs: front = grey wolf (Commons "Front view of a resting Canis lupus ssp.", PD) and brown bear (iNaturalist obs. 5162053, CC BY-NC) as the living face types; side = Uchytel A. ingens restoration and Siliceo et al. A. major restoration; skull = A. major MNHN (orbit ~0.46 of skull length from the front, broad zygomatic arches). No head-on restoration of Amphicyon found.
- Face rework (2026-12-14, 10 rounds): new lofted head with a high crown, a clear stop and a straight-topped muzzle that tapers to a blunt end (depth at t 0.93 ~0.72 of mid-muzzle); wedge-shaped muzzle from the front (narrow bridge, flaring upper lips; half-width 0.30 L at the cheeks -> 0.11 at the nose); brow ridges, zygomatic cheeks and masseter jowls as loft offsets; eyes moved forward and up (t 0.42 -> 0.48, on the stop, eye_r 0.022 -> 0.026) in a dark almond surround; rounded, cupped crisp ears (0.145 m, darker inside) replacing the narrow pointed fused ones; large rhinarium at the top-front of the muzzle with nostrils; dark muzzle fading in from below the eyes; darker lip line to the commissure under the eye; canines a little shorter. Body unchanged. LOD0 20692 -> 20064 tris (max_tris 7300 -> 6600).

## Re-audit (2026-12-28)
- **Refs this round**:
  - Commons "Amphicyon-ingens reconstruction.jpg" (Uchytel, side and three-quarter, fetched directly);
  - "Amphicyon ingens White Background.jpg" (AMNH mount);
  - A. major skull (refs_amph 02);
  - brown bear, Kuterevo (body bulk).
- **r0 problems**:
  - The trunk and legs were wolf- or thylacine-slim: girth (0.20, 0.235) and leg_r ~0.087. The restoration and mount show a bear-like, deep, broad body and thick limbs.
  - The muzzle was a slender tube (a rodent look head-on).
  - The eyes were large under a black almond surround that read as cartoon brows.
  - The nose was oversized.
- **Fixes (species script only)**:
  - girth (0.26, 0.255), belly 1.0, leg_r (0.102, 0.097), tail_r 0.075 → 0.09;
  - muzzle rows deeper and broader (bottom at t 0.84: -0.172 → -0.25; half-width 0.124 → 0.158);
  - zygomatic cheeks widened (0.285/0.30/0.235 → 0.325/0.345/0.265);
  - eye_r 0.026 → 0.022, with the surround smaller and brown;
  - nose 0.038 → 0.032.
- Width/length 0.189 → 0.225 (measure.py, including the long tail). Tris 20,064. Unverified in-game.
- The face can only be inferred (no Amphicyon face exists; canid/ursid blend): it scores ~1-1.5.
