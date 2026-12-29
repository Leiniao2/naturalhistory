# Megaloceros giganteus (Irish elk, giant deer)

## 1. Identity
- Megaloceros giganteus (Blumenbach 1799); Cervidae, Cervinae, closest living relatives the fallow
  deer (Dama). Game group Deer: correct. Look-alike: a fallow deer scaled up to moose size, with
  palmate antlers far larger than a moose's.

## 2. Age
- ~450 ka (earliest secure 424-374 ka) to ~7,700 years ago in western Siberia / the Urals
  (Stuart et al. 2004). Game Quaternary-Quaternary: OK.

## 3. Size (Wikipedia; NHM London; van der Made 2006)
- Shoulder height ~2.0-2.1 m; head-body ~2.5-3.1 m; mass 450-600 kg (to 700). Stags avg 575 kg,
  hinds ~80% (460 kg) -> hind ~0.93x linear.
- Antlers to 3.65 m span (Wikipedia also cites a 4.26 m claim), to 40 kg. Typical big stag ~2.7-3 m.
- Game sizeCm 300 = total length: OK, unchanged.

## 4. Sexes
- Stags: antlers, heavier neck, bigger hump. Hinds: no antlers, smaller, fainter markings (cave art).
  Model: stag (MegalocerosGiganteus), hind as femaleModel (MegalocerosGiganteusFemale).

## 5. Body plan (lateral mounts: Cleveland/Dublin skeleton (Commons 1544393), Leeds hind, Munich
   mount; front: Taylor 1904 skull-and-antler plate, Paris MNHN mount head-on)
- Trunk (point of shoulder to buttock) ~= withers height (both mounts). Model: 1.40 vs withers 1.48 (0.95).
- Chest bottom ~0.5-0.55 of withers height (mounts). Model 0.80 / 1.48 = 0.54.
- Neck thick, held ~45-55 deg up, skull above the withers; head ~0.27 of withers height.
- Unguligrade, long slim cannons, two hooves; short tail.
- Antlers: burr on the skull top behind the eyes; short round beam nearly horizontal out (~1/8 of
  span each side, Taylor plate); forward brow tine (often forked/palmate); the palm widens out and
  back, broadest past the middle, with long upcurved snags on the rear/upper rim and a couple of
  drop tines below the tip; from the front the pair spreads wide and low (Taylor, wall mounts).
- Top view: no top photo found (Wikimedia Commons searches + web search "antlers from above");
  inferred from the mounts: palms seen broad from above, swept back from the beam.

## 6. Surface
- Short summer coat; geometry only the hump and muscle masses. Normal map: skin/fur detail.

## 7. Colour (inferred from cave art, Cougnac / Chauvet; Naish 2018, tetzoo.com)
- Pale fawn; dark collar band round the neck base and throat; dark hump on the withers; dark
  diagonal stripe from behind the shoulder to the groin; antlers brown at the burr, pale at the tines.

## 8. Posture and movement
- Cursorial open-country deer, trot/gallop; small herds. mapStyle Ground, mapLegs 2, colonySize 2: OK.
- mapHip re-measured on the new mesh: stag 0.38 -> 0.35 (belly/height incl. antlers), hind 0.53 -> 0.49.

## 9. Ecology
- Grazer/browser of steppe-tundra and open woodland; game habitats Steppe/Plain/Tundra OK.

## 10. References
- refs_skel/04 Megaloceros_giganteus_Irish_elk_skeleton_Pleistocene_1544393 (side, best lateral)
- refs_plate/taylor1904 (front, skull + antlers, etc.usf.edu ClipArt ETC)
- refs_main/03 Munich 2017 mount (three-quarter), refs_main/02 Paris MNHN (head-on/quarter)
- refs_skel/02 Skeleton of giant Irish deer (three-quarter elevated, white background)
- refs_skel/05 Leeds hind skeleton (side), refs_skel/03 Paris (low quarter), refs_skel/06 Dublin antler close-up
- https://en.wikipedia.org/wiki/Irish_elk ; https://tetzoo.com/blog/2018/9/9/the-life-appearance-of-the-giant-deer-megaloceros
- Top view: missing (see 5).

## 11. Data problems
- mapHip / femaleMapHip updated to the new mesh (above). model_visibility.json body share for
  MegalocerosGiganteus recomputed with the editor's Body() algorithm: 0.771 -> 0.821 (share left;
  the editor tool will refresh it on its next run). Description text: OK (3.6 m max span is the
  commonly cited figure).

## Face (2026-12-14 face rework)
- Photos: fallow deer buck (closest living relative) head-on (iNaturalist obs 321279672) and profile
  (iNaturalist obs 188903924, 28505661); Megaloceros skull from the Cleveland/Dublin lateral mount
  (refs_skel/04) and the 1856 Salle plate (skull three-quarter front). Wikimedia was rate-limited (no
  extra skull photos).
- Landmarks: a wedge-shaped head, broadest across the orbits (about 2.2x the muzzle width); large eyes
  on the sides in the upper third of the head depth, about 0.35 of the head length behind the poll, eye
  about 0.12 head lengths across; a low brow rim; a straight nasal line; a deep, blunt muzzle with a
  bulging dark nose pad and comma nostrils; the mouth line low on the muzzle, a pale chin; a deep lower
  jaw with a rounded angle; a dark preorbital gland slit in front of the eye; big leaf ears set out
  sideways just under the antler burrs (stag), up and out on hinds.
- Old model: face 0. A thin tube snout like an anteater's, no nose pad, mouth or chin, small bead eyes,
  and ears hidden behind the burrs.
- New model: a custom lofted deer head in the species script (12 egg-shaped rings, brow rims, masseter,
  nose pad, chin), crisp nostrils, mouth line and preorbital slits, a dark inner ear, and face colours
  (dark nose pad, pale lips, chin and eye ring). Stag ears go out and back under the beams, hind ears up
  and out. Eye r 0.021 -> 0.028 (hind 0.024). Face scores 2 from the front and the side. LOD0 22600 ->
  19904 (antler fuse 2400 -> 1500 per side, body max_tris 6400 -> 5800); hind 17798 -> 16900.

## Model history
- 2026-12-13 model-iterate (10 rounds): trunk 0.80 -> 1.08 (was ~35% short), chest/legs rebalanced,
  thicker upper limbs, neck raised 40 -> 55 deg, deer ears angled out (custom), throat bell removed
  (it read as a moose), new antlers in the species script (short beam, broad cupped palm tilted
  forward-up, long upcurved rear snags, drop tines, forked brow tine), cave-art coat pattern.
  LOD0 34960 -> 22600 tris (stag), 29760 -> 17798 (hind).

## Antler rework 2026-12-28 (model-iterate)
Refs (Commons thumbnails): "Megaloceros.jpg" (life restoration, three-quarter), "WLANL - Urville Djasim - Iers
reuzenhert - Irish elk (2)" (mount, side-three-quarter), "Irish Elk front" (mount, head-on), "Megaloceros cougnac"
(cave art: hump, collar, flank stripe - already in cave_coat). Red deer iNaturalist photos for the face.
The palms lay almost flat (plane normal 0.84 up), radiating tines all round, so from the front and above the
antlers read as a moose's. Now: palm axis raised ~20 deg and swept back ~20 deg, palm face turned forward-up
(normal up 0.78, forward 0.55), so from the front the palms rise out and up in a broad U as on the mount; the two
drop tines on the front rim removed (smooth front edge, tines on the rear/upper rim). Body and face unchanged.
mapHip 0.35 -> 0.33 (model belly 0.79 / height 2.38 with the higher antlers). LOD0 ~19.9k (hero). Left: body a
little gracile versus the restoration's massive shoulders.
