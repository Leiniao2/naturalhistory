# Homo heidelbergensis (Heidelberg Man), model HomoHeidelbergensis

1. **Identity**: Hominidae, Homo heidelbergensis (Mauer 1 type; Kabwe 1, Petralona, Arago, Boxgrove often included); Middle Pleistocene archaic human, possible common ancestor of Neanderthals and sapiens. Look-alike: H. neanderthalensis (earlier, less specialised).
2. **Age**: ~700-300 ka (Mauer ~609 ka; Kabwe ~299 ka, Grün et al. 2020). Game Quaternary OK.
3. **Size**: males ~170-180 cm, 60-90 kg (Boxgrove tibia ~180 cm, Carretero et al. 2012 for Sima ~163-170). sizeCm 175 OK.
4. **Sexes / stages**: moderate dimorphism; model = adult male with beard.
5. **Body plan** (Wikipedia "Homo heidelbergensis"; Kabwe 1 and Petralona skull descriptions; Kennis/Daynes restorations, from memory of published photos - no image downloaded): tall, broad, heavily muscled; braincase ~1100-1300 cc, higher than erectus but still long and low-ish, broadest in mid-vault; massive double-arched supraorbital torus (Kabwe); large projecting midface, big broad nose, heavy mandible, barely any chin; occipital torus.
6. **Surface / 7. Colour**: skin and hair, inferred (medium-dark skin, dark hair, full beard in most restorations).
8. **Posture/movement**: fully upright striding walker. mapHip 0.47 OK (model 0.47).
9. **Ecology**: big-game hunter (Schoningen spears, Boxgrove butchery), Acheulean tools; mainDiet Carnivore acceptable.
10. **References** (Commons, refs_hhe, late download, checked after the build): 02 Sima de los Huesos Cranium 5 (front: huge orbits under a massive double-arched brow, very wide nasal aperture, big midface), 06 Saldanha, 07 Kabwe/rhodesiensis (front), 03 Mauer 1 mandible cast (side: massive chinless jaw), 01/04 Atapuerca reproductions. No life restoration downloaded. Missing: side/top body views (inferred).
11. **Data**: none wrong.

## Model review 2026-12-28 (b06), 3 rounds
- r0: builder face (heavy brow but mask-like, bob hair, beady eyes), box shoulders; 22018 tris; face 1, silhouette 1.
- New: homo_erectus.hominin_head with params vault 1.16, length 1.06, breadth 1.06, brow 1.6, prog 0.8, nose 1.3, jaw 1.15, chin 0.15, full short beard 0.85, short hair; torso rounding with a sloping trapezius tube from neck to acromion (shared via homo_erectus.shape_torso).
- r3: 20760 tris. Scores: proportions 2, silhouette 2, anatomy 2, face 2 (heavy brow, big nose, deep eyes, bearded heavy jaw, no chin), posture 2, surface 1, colour 2. Skull refs agree with the brow, nose and jaw; real orbits are larger than the model's eyes suggest. Unverified in-game.
