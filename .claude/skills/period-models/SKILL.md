---
name: period-models
description: Render a fresh batch of the main species' 3D models for every geological period, as the game draws them, into one labelled contact sheet per period (English + Chinese names, scientific name, why picked) - the tree's key species of each period topped up with its largest newcomers. Use when the user asks for model pictures / renders / a model overview of the main species by period or era (主要物种各时代的3D建模图), or wants to review many models at once after model changes.
---

# Period models: the main species of every period, rendered

Output: `~/Downloads/period_models_<YYYY-MM-DD>/` with `sheets/<NN>_<Period>.png` (13 sheets,
Ediacaran .. Quaternary) and `renders/<id>_{quarter,side,top}.png` (every picked species, 768 px).

Repo: `~/Personal/naturalhistory` (shared with other sessions; this skill writes nothing in the
repo except Temp/ files). Needs the Unity editor open on the project. Use your scratchpad as `$S`.

## 1. Who: the main species of each period

```sh
cd ~/Personal/naturalhistory
rm -f Temp/nh_keyspecies.tsv; touch Temp/nh_keyspecies.request          # editor: KeySpeciesListOnRequest
until [ -f Temp/nh_keyspecies.tsv ]; do sleep 1; done
python3 -I .claude/skills/period-models/pick.py Temp/nh_keyspecies.tsv $S/picked.tsv 8
```

`Temp/nh_keyspecies.tsv` is the game's own list (EvolutionData.KeySpecies: the first species of
each major group, the period landmarks, the first of each tree tile), so it follows the tree as it
changes. `pick.py` takes the key species that first appear in each period and tops each period up
to 8 (the number is the last argument) with its biggest newcomers, one per group; a period with
more key species than that keeps them all. Read `$S/picked.tsv` before rendering; if the user
named species or periods, edit the list (columns: period, id, model, name, scientific name, why,
Chinese name; `why` = the key species' clade, `landmark`, or `largest`).

If the tsv starts with ERROR or never appears, the editor isn't compiling (another session's
half-done work: wait and retry; `touch Temp/nh_refresh.request` makes it reimport).

## 2. Render

```sh
.claude/skills/period-models/render.sh $S/picked.tsv $OUT     # OUT=~/Downloads/period_models_$(date +%F)
```

One species at a time through `SpeciesShotOnRequest` (the map's shader, sun and sky, with fur,
normal maps and so on as the game draws them), taking the shared `Temp/nh_species.lock` so other
sessions' shots don't collide. About 3 s per species; prints `ok` / `FAIL` per species and resumes
where it stopped if re-run (delete `$OUT/renders` for a fully fresh batch). Run it in the
background for a full batch (~100 species).

## 3. Sheets

```sh
swift .claude/skills/period-models/compose.swift $S/picked.tsv $OUT/renders $OUT/sheets [quarter|side|top]
```

4 per row, a gold frame and "★ key species" for the key species, grey "largest of its group" for
the top-ups. Default view: three-quarter (`quarter`); `side` reads proportions better, `top` is
how the map shows them.

## 4. Check and report

Look at every sheet (Read the PNGs). Note models that render badly: missing ("no render"), empty
or tiny, upside down, wrong colours, broken parts. Tell the user where the sheets are, how many
species per period, and the problems seen, by species. Fixing a model is a separate job
(`model-iterate` skill), only when the user asks.
