# Ursus maritimus (Polar bear)

## 1. Identity
Ursus maritimus Phipps, 1774; polar bear. Ursidae (game group Bear, correct). Largest living land carnivore,
a sea-ice seal hunter. Closest look-alike: brown bear (Ursus arctos), but slimmer, longer neck, smaller and
flatter head, no big shoulder hump.

## 2. Age
Diverged from brown bears ~0.6 to >1 Ma (Pleistocene; Wikipedia, genetic estimates vary). Game: firstAge
Quaternary, lastAge "" (living). Matches (living species: ages not touched anyway).

## 3. Size
Males head-body 200-250 cm (up to ~2.6 m in some sources), 300-800 kg; females 180-200 cm, 150-300 kg;
shoulder height 130-160 cm (standing on all fours often quoted ~1.0-1.6 m); tail 7.6-12.6 cm (Wikipedia).
Game sizeCm 250 = typical adult male total length: OK, unchanged.

## 4. Sexes
Males about twice the mass of females, proportionally larger heads, longer guard hair on forelegs.
Modelled: adult (male-ish heavy build).

## 5. Body plan (measured on side photo "A mother polar bear and her two cubs" and the aerial Wapusk / "Polar
Bear Strolling Along" photos; checked against the Finnish Museum skeleton and the Blainville plate)
- height (back) : total length ~0.55 (photo ~0.55; model 0.544).
- belly clearance ~0.32-0.36 of back height on walking photos (model mapHip 0.36; old model 0.41 - legs too
  long, trunk too shallow).
- trunk deep and heavy, back nearly level, rump level with or a little above the shoulders, no shoulder hump.
- long neck (~0.35 of trunk), small narrow head with straight/Roman profile, carried low, near horizontal.
- small round ears; small dark eyes set forward on the sides of the head.
- plantigrade; five toes on every foot with short, hooked black claws; front paws very broad (~30 cm).
- tail a short stub hidden in fur.
- from above: pear-shaped - narrow head and neck, shoulders narrower than belly and hips.
- front view: broad chest, legs set apart, body width roughly equal to its depth.

## 6. Surface
Dense underfur (~5 cm) and guard hairs (~15 cm): shaggy, especially legs ("trousers") and neck. Geometry:
shag displacement; normal map: fur.

## 7. Colour (known)
White to creamy/yellowish fur (yellower in summer and on the rump); black skin, black nose and lips, dark
brown eyes, dark claws; foot pads black, mostly hidden by hair.

## 8. Posture and movement
Walks with a slow, pigeon-toed amble, head low and swinging; gallops briefly; strong swimmer (forepaw
paddling). Solitary except mothers with cubs. Map: Ground, mapLegs 2, colonySize 1 - fine. mapHip set to the
new model's belly height 0.36.

## 9. Physiology and ecology
Hypercarnivore: ringed and bearded seals mostly, also walrus, whale carcasses, birds, eggs. Sea ice, coasts,
tundra in summer.

## 10. References
- side: https://commons.wikimedia.org/wiki/File:A_mother_polar_bear_and_her_two_cubs.jpg (walking, lateral; best side)
- front: https://commons.wikimedia.org/wiki/File:Polar_bear_(Ursus_maritimus)_with_its_prey.jpg (head-on, eating)
- front/high: https://commons.wikimedia.org/wiki/File:Polar_bears_near_north_pole.jpg (three bears from a submarine sail, front + oblique)
- three-quarter: https://commons.wikimedia.org/wiki/File:Polar_bear_(Ursus)_maritimus_female_with_its_cub,_Svalbard_(2).jpg
- three-quarter / leaping: https://commons.wikimedia.org/wiki/File:Polar_Bear_AdF.jpg, ...drift_ice_region_north_of_Svalbard.jpg
- top (high oblique only): https://commons.wikimedia.org/wiki/File:Wapusk_polar_bears_aerial_view.JPG,
  https://commons.wikimedia.org/wiki/File:Polar_Bear_Strolling_Along_(7705351786).jpg. No true vertical top view
  on Commons; web search finds drone shots (National Geographic aerial series, PetaPixel/Martin Gregus) that are
  not freely downloadable - used them only to confirm the pear-shaped dorsal outline.
- skeleton: Finnish Museum of Natural History mount (lateral and front), Blainville "Ostéographie" plate (lateral),
  Em - Ursus maritimus 4/5 (front, forefoot with five digits).
- text: https://en.wikipedia.org/wiki/Polar_bear

## 11. Data problems
- mapHip 0.41 -> 0.36 (model belly height after the fix).
- sizeCm 250, ages, group, description: OK (description "up to 2.6 m and 700 kg" is within sourced ranges).

## Face (2026-12-14 face rework)
Photos: front - "Churchill Wildlife Management Area polar bear10" (wild, head-on) and "Polarbaer 1 2004-11-17";
side - "Ursus maritimus, ZOO Praha 675" and "Ursus maritimus 02"; quarter - "Bear (6356713059)" (all Wikimedia
Commons, Category:Ursus maritimus heads). Landmarks: long narrow head with a near-straight, faintly Roman
profile and almost no stop; small dark almond eyes a little in front of mid-head (~0.53 of head length from
the occiput, ~70% up the head depth), set forward-out on the corners of the flat forehead; long blunt muzzle
about as wide as deep (depth at the nose ~0.55 of depth at the eye), not tapering to a point; big black nose
pad (~0.3 of face width from the front) overhanging the tip; long dark lip line back to below the eye; muzzle
tip, lips and chin washed grey (black skin through short fur); small round furred ears low on the back
corners, angled out; face widest across the cheeks below the ears.
Old model: builder ellipsoid + cone snout tapered to a point (tapir/anteater side face), tiny nose ball at
the tip, sagging throat lump, large light-brown eyes with pale lids, no lip line - face score 1.
New (tools/blender/ursus_maritimus.py): lofted head from a measured profile table (HEAD), brow/cheek/lip
offsets, cupped crisp ears, black nose pad with nostrils, dark lip line, small dark eyes rayed forward-out,
grey muzzle wash. Body unchanged. Face now 2 front and side. LOD0 19640 -> 19604 tris.

## Face re-audit (2026-12-28)
- **Refs**: iNaturalist research-grade photos (scratch inat_polar):
  - obs 179552115: head-on face, best;
  - obs 249097541: front, eyes closed;
  - obs 184480822: walking, front three-quarter;
  - obs 26057269: group, side and three-quarter.
- **r0 problems**:
  - The face was narrow, with the cheeks only ~0.45 head units wide.
  - The muzzle was a narrow tube washed dark grey along its whole front; the photos show a cream muzzle with only the lips and the nose rim dark.
  - The eyes were tiny (r 0.0165) under black lid rims that read as cartoon eyebrows.
- **Fixes**:
  - cheek half-widths 0.45/0.43/0.33 → 0.50/0.47/0.355;
  - muzzle half-widths 0.19/0.175/0.155 → 0.215/0.198/0.170;
  - the muzzle wash is cut to the lips and the nose rim;
  - eyes r 0.0165 → 0.023, with the ring and lid in grey (0.62, 0.59, 0.52) instead of the near-black skin;
  - the coat is warmer cream (0.93, 0.88, 0.74).
- Body unchanged. Tris 19,604. Unverified in-game.
