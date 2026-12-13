# Megalochelys atlas (Atlas Tortoise) - dossier

## 1. Identity
- *Megalochelys atlas* (Falconer & Cautley 1844; syn. *Colossochelys atlas*, *Geochelone atlas*; PBDB treats it as an
  objective synonym of *M. sivalensis*). Testudinidae, giant land tortoise. Game group: Tortoise.
- The largest land tortoise known. Closest living look-alike: Aldabra giant tortoise (*Aldabrachelys gigantea*) - Naish
  (2024) compares its deep, short-snouted skull to Aldabra's; Galapagos tortoises for body and gait.

## 2. Age
- PBDB (Megalochelys atlas -> sivalensis): Tortonian, 11.6 Ma, to the Pleistocene (Late Pleistocene for Timor material).
  Wikipedia: M. atlas Late Miocene - Early Pleistocene; genus to Middle/Late Pleistocene (Timor 0.8-0.12 Ma).
- Game: firstAge Neogene, lastAge Quaternary -> matches.
- Occurrences (PBDB): Siwaliks of Pakistan and India, Gujarat, Thailand (Nakhon Ratchasima), Java, Sulawesi, Timor -> the
  description's "Pakistan and India to Southeast Asia" is fine.

## 3. Size
- Carapace up to ~2 m (Naish 2024, Wikipedia). Skull > 30 cm (Naish). Mass ~1000 kg (Brown 1931 volumetric); older
  estimates to 4 t are too high.
- Model: shell length 1.30 units, total length (head out) 1.82 -> shell = 0.71 x sizeCm. sizeCm 250 -> shell 1.78 m,
  close to the ~2 m maximum. Kept sizeCm 250 (could be 270-280 if the 2 m shell is taken as typical; not clear-cut).

## 4. Sexes and life stages
- Unknown for the fossil; in living giant tortoises males are larger with a concave plastron and longer tail. Modelled a
  generic large adult.

## 5. Body plan and proportions (Aldabra photos + AMNH / Naturalis mounts)
- Shell: high dome, "prominently domed, proportionally wide, with large openings for the limbs" (Naish). Shell height
  (rim to apex) / shell length ~0.5 (Aldabra side photo 0.51; AMNH mount ~0.55, mounted high). Width/length ~0.80
  (Aldabra top view ~0.8). Model: 0.50 and 0.82.
- Front rim arched high over the neck (nuchal opening), bridge rim lowest at mid-length, marginals flared at front and
  rear. Apex near mid-length, slightly behind.
- Clearance: walking Aldabra carries the plastron ~15-20% of total height above ground; model 0.13 (lowest mid point) /
  plastron ~0.2 of shell height.
- Head ~0.15-0.18 of shell length, deep short snout, eyes mid-side, horny beak. Neck long, thick, wrinkled, carried
  forward and up (S-curve) when walking.
- Forelimbs: out of the front openings, elbows out, broad forearms faced with large overlapping scales, stumpy round feet,
  5 blunt claws. Hind limbs: elephantine columns, 4 claws. Short thick tail under the rear rim.

## 6. Surface
- Horny scutes: 5 vertebrals, 4 costals per side, ~11 marginals per side + nuchal + supracaudal; each scute with a
  raised areola and concentric growth rings (geometry: sunken seams, domed scutes; colour: rings). Seams 7-15 mm visible.
- Skin: large scales on forearms (geometry), small scales / wrinkles on neck and legs (normal map "scales").

## 7. Colour (inferred from living giant tortoises)
- Shell dark grey-brown with paler areolae; skin grey; claws and beak dark horn.

## 8. Posture and movement
- Slow walk, diagonal-sequence quadrupedal gait; withdraws head and limbs under the shell when threatened.
- mapStyle Ground, mapLegs 2 (pairs), mapHip 0.3, colonySize 1, mapDefense Hide -> all consistent.

## 9. Physiology and ecology
- Herbivore (low browse, grass); savanna/woodland of the Siwaliks and SE Asia. Large limb openings and thin shell for size.

## 10. References
- Side (best): iNaturalist Aldabra photo 109366397 (walking, lateral) [living analog]; Commons
  File:Colossochelys_AMNH.jpg (Megalochelys mount, Naturalis, lateral).
- Front: iNaturalist Aldabra photo 318140262 (head-on, forelegs splayed); Commons File:Testudo_atlas1.JPG (AMNH mount,
  front-quarter).
- Three-quarter: iNaturalist Aldabra 114452823; Commons File:Megalochelys_AMNH.jpg and File:Colossochelys_atlas.jpg
  (AMNH mount, front-quarter).
- Top: iNaturalist Aldabra 356583135 (dorsal-oblique, scute layout) and 43013919 (juvenile dorsal-oblique). No true top
  view of a Megalochelys fossil found (Wikimedia + iNaturalist searched); top inferred from Aldabra.
- Skeleton second angle: AMNH mount front-quarter (above); Falconer 1868 plate (epiplastra / nuchal arch).
- Head: iNaturalist Aldabra close-up (lateral).
- Text: https://en.wikipedia.org/wiki/Megalochelys (Naish 2024; Brown 1931; Rhodin et al. 2015);
  https://paleobiodb.org/data1.2/taxa/single.json?name=Megalochelys%20atlas&show=app
- Artwork: B. W. Hawkins, Pleistocene Fauna of Asia (old, not followed).

## 11. Data problems
- None clear-cut. sizeCm 250 may be slightly low if total length with a 2 m shell is wanted (~280); left as is.
- Model note: the old build() is kept in the script because chelonoidis_niger.py reuses it; the game model now comes
  from build_atlas().
