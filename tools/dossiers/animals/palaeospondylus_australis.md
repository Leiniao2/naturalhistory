# Palaeospondylus australis (palaeospondylus_australis)

Model-iterate 2026-12-13 (Devonian batch). Script `tools/blender/palaeospondylus_australis.py` (imports palaeospondylus_gunni.py; gunni script NOT edited, only its opt-in params ring_depth/ring_tint set in australis's own P). Model `PalaeospondylusAustralis`, detail default (skin). See also `palaeospondylus_gunni.md`.

## 1. Identity
- *Palaeospondylus australis* Burrow et al. / Lu et al. 2025 (National Science Review, doi:10.1093/nsr/nwae444; cover article May 2025). Second species of the genus. Game group "Palaeospondylid": neutral, fine.
- The 2025 study (3D braincase, no intracranial joint) places *Palaeospondylus* as sister to Chondrichthyes (or a stem gnathostome), against the 2022 tetrapodomorph reading of *P. gunni*. Affinity still disputed; group not changed.
- Look-alike: a small eel/ammocoete-like fish (form only).

## 2. Age
- Cravens Peak Beds, Georgina Basin, western Queensland: late Emsian, Early Devonian, ~400 Ma (sci.news, ANU, CAS news). ~10 Myr older than *P. gunni*. Game Devonian-Devonian: OK.

## 3. Size
- Only a braincase (a few mm) and ~200 isolated elements; "smallest fossil vertebrate yet described from Queensland" (scimex/ANU). Body size unknown; *P. gunni* 2-6 cm. sizeCm 4 (slightly below gunni's 5): plausible, kept.

## 4. Sexes and life stages
- Unknown.

## 5. Body plan and proportions
- Known: braincase with paired nasal and otic capsules, dorsal fontanelle with a narrow pointed posterior border (vs transverse in *P. gunni*), longer pre-otic region; jaw and gill-arch pieces; ring-like vertebral centra, neural and haemal arches.
- Body reconstructed after *P. gunni*: eel-like, head ~1/5 of length, rostral ring of cirri, caudal fin fold on forked radials. Model: head lengthened (snout tip to skull y -1.00..-0.62), fontanelle taper 0.85.

## 6. Surface
- Naked skin inferred. Centra internal: faint banding only (was deep external grooves in r0, reading as a ringed worm).

## 7. Colour
- Unknown; greyer sandy marine tone (inferred), distinct from gunni's olive.

## 8. Posture and movement
- Anguilliform swimmer (inferred). mapStyle Swim OK.

## 9. Physiology and ecology
- Shallow marine limestone (habitat SaltWater OK, unlike gunni's lake). Diet unknown (game Filter feeder speculative).

## 10. References
- refs/braincase.jpg: Burrow et al. 2025 braincase figure via sci.news (dorsal/ventral/lateral views of the braincase; top view of the head).
- ../palaeospondylus_gunni/refs/Palaeospondylus.jpg (Commons restoration, side view of *P. gunni*).
- ../palaeospondylus_gunni/refs/Palaeospondylus_CMC.jpg (Commons, *P. gunni* fossil, dorsal view).
- https://www.sci.news/paleontology/palaeospondylus-australis-13500.html ; https://research.anu.edu.au/research-innovation-news/a-380-million-year-old-fossil-fish-from-scotland-has-been-discovered-in ; https://english.cas.cn/newsroom/cas_media/202505/t20250512_1042971.shtml
- No front or three-quarter view of any body exists (body unknown); inferred from *P. gunni*.

## 11. Data problems
- None clear. Description correct (2025, Early Devonian Queensland, 3D braincase, body reconstructed after the Scottish species).

## Model log
- r0 (4912 tris): deep centra grooves along the whole trunk (gunni defaults: ring_depth 0.004, tint 0.65), reads as a ringed worm. 2/2/2/2/0/1/2/2.
- r1 (4912 tris): ring_depth 0.0012, ring_tint 0.26 (opt-in params). 2/2/2/2/1/1/2/2. Tangent check 0 degenerate.
