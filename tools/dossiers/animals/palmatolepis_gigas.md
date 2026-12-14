# Palmatolepis gigas (palmatolepis_gigas)

Model-iterate 2026-12-13 (Devonian batch). Script `tools/blender/palmatolepis_gigas.py` (species copy of nh_ord_agnathan.build_conodont, as iowagnathus_grandis.py / panderodus_gracilis.py; builder untouched). Model `Palmatolepis`, detail `skin`.

## 1. Identity
- *Palmatolepis gigas* Miller & Youngquist 1947; Conodonta, Ozarkodinida, Palmatolepidae. Game group "Conodont": correct.
- Known only from its phosphatic feeding elements (P1 "palm-shaped" platform elements are the index fossils; S/M elements ramiform combs). The body follows the conodonts with soft parts (*Clydagnathus*, *Promissum*, *Panderodus*).
- Look-alike: a small lamprey larva / lancelet-like eel (form only).

## 2. Age
- *P. gigas*: late Frasnian (Late Devonian, ~375-372 Ma; the "gigas" zones). Genus Frasnian-Famennian, disappearing near the end of the Devonian. Game Devonian-Devonian: OK.

## 3. Size
- Body unknown. *Clydagnathus* 40-55 mm, *Panderodus* 40-55 mm; *Promissum* ~40 cm (Wikipedia Conodont, size-comparison figure). Elements of *Palmatolepis* are ~0.5-1.5 mm. sizeCm 4: OK (inferred).

## 4. Sexes and life stages
- Unknown.

## 5. Body plan and proportions
- Eel-like trunk, L/D ~15-20 (Clydagnathus specimens), chevron myomeres, notochord, head short with large eyes (sclerotic cartilages and extrinsic eye muscles preserved in Clydagnathus/Promissum) set in the head, a rayed caudal fin round the last ~25-30% of the body (Clydagnathus), no paired fins.
- Apparatus (ozarkodinid plan, 15 elements): S and M ramiform elements at the front forming a grasping basket, paired P2 and P1 (palmate platforms) behind for slicing/crushing.
- Model r1: L/D 1.7/0.10 = 17, width/length 0.064, eye r 0.030 (was 0.042 goggles wider than the head), fins over last 26% of length, mouth opening with 6 small comb elements and 2 platform elements.

## 6. Surface
- Naked skin; myomere chevrons as colour; normal map skin.

## 7. Colour
- Unknown; translucent blue-grey with darker back (inferred), kept.

## 8. Posture and movement
- Anguilliform swimmer, nektonic; mapStyle Swim + mapUndulate: OK. Swarming (colonySize 5) plausible.

## 9. Physiology and ecology
- Predator/scavenger with tooth-like elements (diet Carnivore, attack Bite OK). Open-marine.

## 10. References
- refs/Panderodus.jpg (Commons restoration of *Panderodus unicostatus*): side, best profile of a conodont animal.
- refs/Promissum_NT_small.jpg (Commons, N. Tamura restoration of *Promissum*): three-quarter.
- refs/Conodont_species_size_comparison.png (Commons): side silhouettes of Clydagnathus/Panderodus/Promissum (proportions; used for the top-view column, no true dorsal view found).
- refs/Manticolepis_subrecta.jpg (Commons, museum model of a palmatolepid apparatus, *Manticolepis subrecta* = former *Palmatolepis subrecta*): element shapes.
- No front view or top view of a conodont animal found; inferred from the Clydagnathus body fossils (dorsoventral width ~0.6 of depth).
- https://en.wikipedia.org/wiki/Conodont

## 11. Data problems
- None clear (size inferred, ages, group, description consistent).

## Model log
- r0 (3128 tris): goggle eyes (r 0.042, eyes wider than the head), fins over the last 36%, no mouth/elements. 2/1/1/2/1/1/1/2.
- r1 (3364 tris): Iowagnathus-style head with eyes set in (r 0.030), trunk depth 0.062->0.050 (L/D ~17), fins 0.6x over the last 0.45, mouth + S/M combs + P1 platforms. 2/2/2/2/1/1/2/2. Tangent 0.
