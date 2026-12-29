# Merychippus insignis

## 1. Identity
- Merychippus insignis Leidy 1857 (type species); Equidae, Equinae (Merychippini). A pony-sized,
  three-toed early grazing horse of the Middle Miocene North American plains.
- Living look-alike: Przewalski's horse / wild ass (a small wild equid).

## 2. Age
- Merychippus ~16-5.3 Ma (Wikipedia: 15.97-5.33 Ma); PBDB genus first appearance 23.0-16.3 Ma,
  last 11.6-2.6 Ma. M. insignis Barstovian (~16-12 Ma). Game Neogene-Neogene: matches.

## 3. Size
- About 1.0 m at the shoulder (Wikipedia; Merychippus size bar "1.0m" in Commons "Merychippus.png");
  71-101 kg. Head-body length for a ~1 m equid ~1.4-1.6 m. Game sizeCm 150: plausible, unchanged.

## 4. Sexes and life stages
- No measurable dimorphism known (equid stallions slightly larger, bigger canines). Modelled: adult.

## 5. Body plan and proportions (measured on the Tokyo NSM mount side photo, the Commons skeletal
   reconstruction mount, and the Commons life restoration)
- Chest-bottom height / withers: mount 0.63, restoration 0.56 -> model 0.68/1.15 = 0.59.
- Body length (point of shoulder to buttock) / withers: mount ~1.05, restoration ~1.1 -> model ~1.1.
- Skull length / withers: mount ~0.42, restoration ~0.41 -> model head 0.48/1.15 = 0.42.
- Chest depth ~0.40 of withers. Neck wedge-shaped, ~40 deg; head long, deep jaw (hypsodont teeth),
  eye far back. Raised withers, rounded croup a little lower.
- Unguligrade, three toes per foot; central hoof bears weight, side toes small and held off the
  ground (mount foot photos in Commons "Merychippus 01.JPG").
- Front view (Przewalski's horse proxy): barrel ~0.45-0.5 of withers wide, oval; legs straight
  under the body. Model barrel width ~0.42 of withers (Merychippus slimmer than Przewalski).
- No top-view photo found (Commons searches "horse from above", "Przewalski horse from above";
  web search returned only stock sites). Top silhouette inferred from front photos and the rib cage
  of the mounts: egg-shaped trunk widest at the ribs, narrow neck, long head.

## 6. Surface
- Short sleek coat; short upright mane. Geometry: mane crest, tail hair, side toes, hooves.
  Normal map: fine skin.

## 7. Colour (inferred)
- Dun with dark dorsal stripe, dark mane/tail, darker lower legs, pale belly and muzzle, faint
  leg barring (wild-equid primitive pattern). Restorations vary (one shows spots); unknown in the fossil.

## 8. Posture and movement
- Cursorial grazer; walk/trot/gallop; herds. Game mapStyle Ground, mapGait Run, colonySize 3: fine.
  mapHip 0.52 -> 0.44 (new model belly clearance / height 0.44, same convention as Hipparion).

## 9. Physiology and ecology
- High-crowned cement-covered cheek teeth for grit-laden grass; larger brain than earlier horses.
  Herbivore of open grassland: matches.

## 10. References
- Commons "Merychippus insignis life restoration.jpg" - side, life restoration (best side).
- Commons "Merychippus insignis.png" - side, second restoration (walking).
- Commons "Merychippus.jpg" (Tokyo National Science Museum mount) - skeleton, side.
- Commons "Merychippus skeletal reconstruction.png" / "Merychippus 01.JPG" - mount, three-quarter;
  skull and three-toed feet.
- Commons "Merychippus.png" - size bar 1.0 m, toes, tooth.
- Commons "Merychippus herd. John Day Fossil Beds National Monument.jpg" - mural, three-quarter/front.
- iNaturalist Przewalski's horse (proxy): front
  https://inaturalist-open-data.s3.amazonaws.com/photos/340770377/medium.jpg ; three-quarter
  https://static.inaturalist.org/photos/317430833/medium.jpg
- https://en.wikipedia.org/wiki/Merychippus ; https://paleobiodb.org/data1.2/taxa/single.json?name=Merychippus&show=app
- Top view: none found (see 5).

## 11. Data problems
- mapHip 0.52 -> 0.44 (fixed, matches rebuilt model).
- sizeCm 150, ages, description ("about 1 m tall at the shoulder", three toes, high-crowned teeth): consistent.

## Face
- Face photos: Przewalski's horse front face and profile (iNaturalist/Commons, living proxy) and two
  Merychippus life restorations (Commons "Merychippus insignis" restorations, profile). Merychippus
  skull: long face, orbit behind the tooth row, deep hypsodont jaw.
- Old head (builder tube): straight tube muzzle, no jowl or forehead, no nostrils, spike ears (face 1).
- Rework (2026-12-14): head lofted from measured cross-sections (after hipparion_mediterraneum.py):
  poll-to-muzzle 0.48 m (~0.42 withers), deep round jowls (depth ~0.48 L) with masseters, broad flat
  forehead widest at the orbits (~0.42 L across), narrow nasal bridge, deeper soft muzzle with flared
  nostril wings, dark flat comma nostrils set wide, chin and upper lip, mouth line; pale mealy muzzle with
  dark grey nose; cupped pointed upright ears; short mane brush between the ears (no forelock).
  Head pitch 60 -> 58 deg. Front and side face now read as a wild equid (face 2).

## Re-audit 2026-12-28 (legs, body, face)
- Refs: Commons "Merychippus skeletal reconstruction.png" (side), "Merychippus 01.JPG" (skull, mount, feet);
  iNaturalist Przewalski's horse face side (obs 196654643) and front (obs 193938581) as living proxy.
- Before: builder blob legs (lumpy forearm/gaskin), thin neck, narrow jowl, square mane end; proportions 1,
  silhouette 1, face 1.
- Fixes: uses the lofted horse legs and build of hipparion_mediterraneum.py (knee/hock/fetlock landmarks, point of
  hock, sloping pastern, flared hoof, side toes behind each fetlock); chest depth girth z 0.23->0.25 with leg_f
  0.68->0.66 (skeleton: deep rib cage); neck 0.18/0.11 -> 0.21/0.135; jowl 0.21->0.235 wide, 0.27->0.295 deep,
  masseters out; wider nostril wings; mane tapered at both ends, rounder poll tuft.
- mapHip 0.44 -> 0.42 (belly 0.645 / height 1.525). Longest side = body length (2.05 vs 1.53).
