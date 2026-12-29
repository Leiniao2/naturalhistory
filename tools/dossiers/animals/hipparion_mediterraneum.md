# Hipparion mediterraneum

## 1. Identity
- Hipparion mediterraneum (Roth & Wagner 1855); Equidae, Hipparionini. A slender, medium-sized
  three-toed horse of the Late Miocene (Turolian) of Greece and Turkey (Pikermi, Samos, Dytiko).
  Several authors (Bernor and co-workers) place it in *Cremohipparion* (the Paris MNHN mount is
  labelled "Cremohipparion mediterraneum"); Koufos and the Greek school keep *Hipparion*. Genus
  assignment is disputed; game name kept.
- Living look-alike: Przewalski's horse / wild ass (a gracile pony-sized wild equid).

## 2. Age
- Hipparion s.s. Late Miocene, ~9.9-5.3 Ma (Wikipedia); H. mediterraneum Turolian MN11-13, ~8-7 Ma
  at Pikermi/Samos. PBDB genus range 23.0-0.01 Ma reflects the old wide genus concept.
  Game Neogene-Neogene: matches.

## 3. Size
- Hipparion: ~1.4 m at the shoulder, 135-200 kg depending on species (Wikipedia). H. mediterraneum
  is a medium, slender-limbed form (slender metapodials; Koufos 1987, Dytiko/Pikermi comparisons).
  Head-body length for a ~1.25-1.4 m-tall equid is ~1.8-2.1 m. Game sizeCm 170 is at the low
  end but plausible for this gracile species; not changed (no species-specific length found).

## 4. Sexes and life stages
- No measurable dimorphism known from the fossils (equids: stallions slightly larger, bigger
  canines). Modelled: adult, sex-neutral.

## 5. Body plan and proportions (skeleton mounts NNHM / MNHN Paris; Przewalski's horse photos)
- Withers height ~ body length (point of shoulder to buttock), as in horses; model: withers
  ~1.28, trunk ~1.35 (model units).
- Chest depth ~0.42-0.45 of withers height; legs ~0.55-0.58 (slender mounts). Model: chest bottom
  0.70 / withers 1.28 = 0.55 leg, chest depth 0.45.
- Head long and heavy: skull ~0.45 of withers height (both mounts); eye set far back, just in front
  of the ears; deep preorbital (facial) fossa (normal-map scale). Model head 0.56 / 1.28 = 0.44.
- Neck deep at the base, wedge-shaped, held ~45 deg; raised withers; rounded croup slightly lower
  than withers.
- Unguligrade, three toes per foot: central hoof bears weight, two small lateral toes held off the
  ground behind the fetlock (Wikipedia; mounts).
- Ears medium, pointed. Tail: long hair (inferred from equids).
- Front view: oval chest, legs straight under the body; top view: oval trunk widest at the ribs,
  narrower neck, long head. No top-view photo found (Wikimedia rate-limited; stock sites not
  usable); top silhouette inferred from horse anatomy and the skeleton mounts.

## 6. Surface
- Short sleek coat; upright mane (wild equids). Geometry: mane crest, forelock, tail hair, side toes.
  Normal map: fine skin.

## 7. Colour (inferred)
- Dun/yellow-brown with a dark dorsal stripe, dark upright mane and tail, darker lower legs, paler
  belly and muzzle, faint leg barring (primitive dun pattern of wild equids). Unknown in the fossil.

## 8. Posture and movement
- Cursorial grazer/mixed feeder of open woodland-savanna; walk/trot/gallop; small herds.
  Game: mapStyle Ground, mapGait Run, colonySize 3: fine. mapHip 0.5 -> 0.42 (new model belly
  height 0.68 / height 1.64).

## 9. Physiology and ecology
- Hypsodont cheek teeth (~60 mm crown), isolated protocone; grazer to mixed feeder. Herbivore: matches.

## 10. References
- https://en.wikipedia.org/wiki/Hipparion - size, age, toes, facial fossa.
- https://paleobiodb.org/data1.2/taxa/single.json?name=Hipparion&show=app - age range.
- Koufos papers (Pikermi hipparions; Nikiti 2; Lower Axios) via ResearchGate search - slender
  metapodials, taxonomy.
- Commons "Hipparion NNHM.jpg" - mounted skeleton, side/three-quarter (head size, leg length).
- Commons "Hipparion brachypus skeleton and Cremohipparion mediterraneum" (MNHN Paris) - mount,
  second angle.
- iNaturalist Przewalski's horse photos (living proxy): side
  https://inaturalist-open-data.s3.amazonaws.com/photos/532873739/medium.jpg ; front
  https://inaturalist-open-data.s3.amazonaws.com/photos/340770377/medium.jpg ; three-quarter
  https://static.inaturalist.org/photos/317430833/medium.jpg
- Top view: none found (see 5).

## 11. Data problems
- mapHip 0.5 -> 0.42 (matches rebuilt model).
- Genus Hipparion vs Cremohipparion: disputed, left as is (open question).
- sizeCm 170: plausible, unchanged.

## Face (2026-12-14 face rework)
- Refs: Przewalski's horse (closest living look-alike) head-on face (iNaturalist photo 340770377, marleosch), side
  profile head (iNat 708161516, tomfeild), three-quarter face (iNat 577971964); Hipparion mounts (NNHM, MNHN Paris)
  for skull length. No Hipparion skull close-up or face restoration found on Commons (searches returned nothing).
- Landmarks (head length L, poll to muzzle): jowl depth ~0.48 L with a round masseter; forehead broad and flat, the
  orbits its widest point (~0.40 L across), eyes high and far back (~0.27 L from the poll, ~0.1 L below the profile),
  set at the face edges so both show from the front; straight nasal line; muzzle a little deeper than mid-face, with
  flared nostrils, a pale "mealy" band and a dark grey nose/lips; short mouth line; chin small; ears short (~0.25 L),
  pointed, upright on the poll; no forelock, the upright mane runs to between the ears.
- Old model: tube snout from builder ellipsoids, no jowl, stick ears, cranium knob; face 0.
- New: head lofted from 40 cross-sections (HEAD_PROFILE in the script) with forehead plate, masseters, nostril
  wings, chin and lip; cupped pointed ears; nostril slits; muzzle/nose/mouth-line paint; head pitch 62 -> 54 deg
  (photos ~40-55 deg). The builder's own head is shrunk inside the loft. Face front 2, side 2. LOD0 12.2k -> 13.0k.

## Re-audit 2026-12-28 (legs and body)
- Refs re-fetched: iNaturalist research-grade Przewalski's horse (obs 120929851 side pair, 319316024 three-quarter,
  196654643 side head, 193938581 front face); Commons Hipparion NNHM mount, MNHN Paris mount (side), Hipparion sp. slab.
- Scores before: proportions 1 (trunk shallow: chest depth ~0.33 of withers vs ~0.43 on the mounts/photos), silhouette 1
  (builder legs = ellipsoid muscle blobs on sticks, lumpy forearm and gaskin), anatomy 2, face 1 (narrow jowl, square
  mane slab at the poll).
- Fixes: own lofted horse legs in the script (elliptic sections): elbow at chest floor, knee 0.57 zt, hock 0.68 zt
  behind the hoof with point of hock, stifle at the flank fold, fetlock 0.20 zt with knob, sloping pastern, flared hoof,
  side toes hung behind each fetlock; deep thigh/buttock mass; trunk girth (0.21,0.26)->(0.24,0.29) with leg_f 0.70->0.66
  (withers height unchanged); neck radius 0.20/0.12 -> 0.23/0.145, fuller mane tapering at both ends; jowl half-width
  0.21->0.235 and depth 0.27->0.295, masseters moved out; wider nostril wings, bigger nostrils, darker nose only at tip.
- mapHip 0.42 -> 0.39 (belly 0.643 / height 1.656). Longest side = body length (2.18 vs height 1.66).
- Left: eyes still read slightly bead-like under a lid ridge; faint crease where the thigh meets the flank.
