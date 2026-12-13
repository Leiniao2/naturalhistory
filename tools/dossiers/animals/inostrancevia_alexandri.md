# Inostrancevia alexandri

## 1. Identity
- Inostrancevia alexandri Amalitzky 1922; Therapsida, Gorgonopsia, Inostranceviinae. The type
  species of the giant sabre-toothed gorgonopsian. Look-alikes: I. latifrons (larger, broader,
  lower snout), I. africana, Rubidgea. No living equivalent (a short-tailed, long-legged
  varanid/big-cat mix).

## 2. Age
- Salarevo Formation, Sokolki locality, Northern Dvina, Russia; Late Permian (Wuchiapingian,
  ~254 Ma). PBDB genus 264.3-254.1 Ma. Game Permian-Permian: OK.

## 3. Size
- Skull > 50 cm (PIN 2005/1578, PIN 1758); total length ~3 m (Wikipedia "Inostrancevia");
  popular sources give 3-3.5 m. I. latifrons: skull 60 cm, 3.5 m, ~300 kg. I. africana skulls
  44-48 cm, ~210 kg.
- Game sizeCm was 350 (the I. latifrons figure) -> **changed to 300** so the type species sits
  below I. latifrons, as all sources agree it does.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions
(Inostrancevia_reconstruction.jpg (side, with human); PIN 2005/1578 mount casts: Arizona Museum
(front three-quarter), Inostrancevia_alexandri.jpg (head-on mount), skeletal_mount (front
three-quarter); A6 digital restoration (side); Bogdanov DB restoration (elevated three-quarter);
skull photo Inostrancevia_alexandri_(edited).png (side).)
- Height : total length ~0.36-0.40 (side restorations; head top about level with the shoulders).
- Tail ~0.28-0.30 of total length (restorations, mounts); a little longer than I. latifrons (~0.25).
- Skull ~0.17-0.22 of length; deep: upper skull ~0.33 of skull length deep at the canine,
  ~0.45 at the back; lower jaw deep at the chin (~0.2), snout front blunt, near vertical.
  Narrower than I. latifrons (narrow occiput; Wikipedia).
- Sabres 12-15 cm, hanging outside the closed lower jaw to about the chin.
- Hind limbs nearly erect, forelimbs semi-erect with elbows a little out; five digits, short
  claws. Belly clearance ~0.43-0.45 of height.
- Top view: **no top view found**; inferred from the head-on and three-quarter mounts
  (shoulders and hips about equal width, trunk an egg in section, narrowish skull).

## 6. Surface
- Unknown; restorations show smooth to finely wrinkled skin, no scales. Normal map: skin.

## 7. Colour
- Unknown (inferred). Model: tawny ochre with dark transverse stripes over back and tail, dark
  face mask, cream belly (one restoration uses stripes); I. latifrons is painted greyer/darker.

## 8. Posture and movement
- Active predator, semi-erect walk. Game mapStyle Ground, mapLegs 2, mapHip 0.46: OK.

## 9. Physiology and ecology
- Apex predator of pareiasaurs (Scutosaurus) and dicynodonts on the Late Permian floodplains.

## 10. References
- https://commons.wikimedia.org/wiki/File:Inostrancevia_reconstruction.jpg (side, with human) - best side profile
- https://commons.wikimedia.org/wiki/File:Inostrancevia_alexandri.jpg (mount, head-on)
- https://commons.wikimedia.org/wiki/File:Inostrancevia_skeletal_mount.jpg (mount, front three-quarter)
- https://commons.wikimedia.org/wiki/File:Inostranscevia_alexandri,_Arizona_Museum_of_Natural_History.jpg (mount, three-quarter)
- https://commons.wikimedia.org/wiki/File:Inostrancevia_DB.jpg (Bogdanov restoration, elevated three-quarter; stands in for the missing top view)
- https://commons.wikimedia.org/wiki/File:Inostrancevia_A6_digital.jpg (restoration, side)
- https://commons.wikimedia.org/wiki/File:Inostrancevia_alexandri_(edited).png (skull, side)
- https://en.wikipedia.org/wiki/Inostrancevia ; PBDB taxa/single.json?name=Inostrancevia

## 11. Data problems
- sizeCm 350 -> 300 (Wikipedia ~3 m; I. latifrons 3.5 m is the larger species). Fixed.
- Description said "The largest gorgonopsian, about 3.5 metres" (I. latifrons is larger) and
  that 2023 South African fossils showed "it" reached the Karoo (they were named a separate
  species, I. africana, Kammerer et al. 2023); "long, low skull" contradicted I. latifrons'
  "comparatively lower" snout. Fixed in species.json and the 9 translations.

## Model log
- 2026-12-13: tail shortened (0.37 -> 0.28 of L), chest deeper with a slight shoulder rise,
  skull deepened with a blunt tall snout and deep chin, jaw closed (11 deg -> 2 deg gape) with the
  lips meeting, thigh/shoulder muscle masses slimmed. h/L 0.31 -> 0.36. Changes live in
  `_alexandri_shape()` in the script, applied only when it runs itself (latifrons and
  anteosaurus import its shared tables).
