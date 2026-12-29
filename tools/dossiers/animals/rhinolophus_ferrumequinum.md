# Rhinolophus ferrumequinum — greater horseshoe bat

## 1. Identity
- *Rhinolophus ferrumequinum* (Schreber, 1774), greater horseshoe bat; Chiroptera, Rhinolophidae. Group "Bat".
- A medium-small cave/attic-roosting insectivorous bat with a complex horseshoe noseleaf; it calls through its nostrils.
- Look-alikes: other *Rhinolophus* (lesser horseshoe bat is much smaller).

## 2. Age
- PBDB (taxa/single, show=app): first appearance 5.33–1.8 Ma (Pliocene–Pleistocene), last 0 (living); 25 occurrences.
- Game: firstAge Quaternary, lastAge "" (living). The PBDB earliest records reach into the Pliocene (Neogene). Not changed: early records may be cf./aff. identifications and changing firstAge needs the evolution links regenerated — **left for the user**.

## 3. Size
- Head-body 57–71 mm, tail 35–43 mm, wingspan 350–400 mm, mass 17–30 g (up to 34 g) (en.wikipedia "Greater horseshoe bat"; de.wikipedia "Große Hufeisennase": KRL max ~7 cm, span to 40 cm, 17–30(34) g).
- Game sizeCm 10 ≈ head-body + tail (~10 cm). OK for a flying Swarm bat (the mesh is normalised on its longest side, the wingspan, so the map draws the span ~ sizeCm… kept as is, as for the other bats).

## 4. Sexes and life stages
- Females are slightly larger than males (en.wikipedia); same colour and shape — no separate femaleModel needed. Juveniles are greyer (ash-grey); not modelled.

## 5. Body plan and proportions (model units: span 1.9 = 37 cm, 1 unit ≈ 19.5 cm)
- Span : head-body ≈ 370/64 ≈ 5.8; model 1.90/0.34 ≈ 5.6.
- Tail ≈ 0.6 × head-body, fully enclosed in the tail membrane (uropatagium); model tail tip at 0.335, tail ~0.20 units (≈ 39 mm).
- Wings broad with rounded tips (slow, fluttering, low flight; low aspect ratio); digits III–V support the membrane, the plagiopatagium attaches at the ankle; thumb short with claw.
- Head: round, furry; muzzle short and entirely covered by the noseleaf:
  - horseshoe: broad U-shaped flat leaf round the nostrils, open below over the upper lip (~8–9 mm wide ≈ 0.045 units);
  - sella: upright, narrow-waisted plate in the centre;
  - lancet: pointed triangle rising behind/above it between the eyes;
  - (de.wikipedia: Hufeisen, Sattel, Lanzette).
- Eyes tiny, deep in the fur beside the lancet base.
- Ears large (~20–26 mm), broad-based, leaf-shaped with a sharp tip turned outward, no tragus, a rounded antitragus lobe at the outer base, transverse folds on the back.

## 6. Surface
- Soft dense fur on body and head (fur normal map); naked membranes, ears and noseleaf. Noseleaf ridges and ear rims are geometry.

## 7. Colour (known)
- Back grey-brown with a reddish tinge; belly grey-white; hair bases light grey (en/de.wikipedia).
- Membranes and ears light grey-brown (en.wikipedia); photos show them darker brown-grey in cave light.
- Noseleaf naked, pinkish-brown flesh. Eyes black.

## 8. Posture and movement
- Slow, fluttering flight with short glides, 0.3–6 m above ground; hunts large insects (moths, beetles), also from perches. Hangs free, wrapped in its wings at rest. Model: spread-wing flight pose for mapStyle Swarm, colonySize 8, wingBeat 7: fine.

## 9. Physiology/ecology
- Insectivore (moths, beetles, flies), echolocation at ~80–83 kHz through the nostrils; caves, mines and attics; hibernates.

## 10. References
- Front face (roosting, wrapped): Commons `Greater horseshoe bat (Rhinolophus ferrumequinum) Hrdovicka` (refs_bat/01) — best face photo; noseleaf, ears, eyes.
- Three-quarter on the ground: Commons `Greater Horseshoe Bat (Rhinolophus ferrumequinum) Gloucestershire` (refs_bat/04).
- Flight from below/behind among a colony: Commons `Große Hufeisennase (Rhinolophus ferrumequinum) 1` (refs_bat/08) and `…4` (07).
- Skull dorsal/ventral: Commons `Rhinolophus ferrumequinum MHNT.ZOO.2010.11.236.17` (02).
- Colony hanging (front faces, many): Commons `Rhinolophus ferrumequinum 110412929` (05).
- Haeckel "Chiroptera" plate (noseleaf drawings): Commons `Haeckel_Chiroptera.jpg`.
- Text: https://en.wikipedia.org/wiki/Greater_horseshoe_bat ; https://de.wikipedia.org/wiki/Gro%C3%9Fe_Hufeisennase ; PBDB.
- No true top view of a flying individual found; top inferred from the flight photos and the general rhinolophid wing plan.

## 11. Data problems
- firstAge: PBDB says Pliocene (Neogene) first appearance; game says Quaternary. Uncertain, for the user (needs links rerun).
- Rest of the entry (diet, habitats, Swarm, sizeCm) consistent.

## Model history
- 2026-12-28 (model-iterate, 3 rounds): replaced the shared nh_pal_bat early-bat body with the species' own build: noseleaf (horseshoe + sella + lancet), tiny eyes in the fur (old pentagonal bead eyes removed — the old FACE "drop" missed them), leaf ears with outward-turned tip, antitragus and back ridges; broad round-tipped cambered membranes on thin arm/finger bones (were thick rods); full tail membrane with the tail inside; legs and toes at the trailing edge. 10.6k → 11.9k tris. Unverified in-game.
