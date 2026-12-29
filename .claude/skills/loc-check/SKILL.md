---
name: loc-check
description: Check the game's translations (10 languages, Resources/Localization/<lang>.json) and fill the gaps - static scan of every shown data field and Loc.T/Loc.F literal for missing translations, translations left as the English, and Chinese/Japanese/Korean text still holding English phrases; then the in-play audit (Core/LocAudit.cs) for text built at run time or never passed through Loc; translate what is missing and re-check until clean. Use when the user sees English/Latin text in a non-English game, after adding species/taxa/UI text, or before a release. 翻译检验 / 翻译检查 / 漏翻 / 界面出现英文.
---

# Loc check: find untranslated text and translate it

The game looks every on-screen text up by its English (`Assets/Scripts/Core/Loc.cs`: `Loc.T("End Turn")`,
`Loc.F("Turn {0}", n)`, `Loc.T(def.commonName)`). A text missing from
`Assets/Resources/Localization/<lang>.json` is shown in English. Languages: zh ja ko fr it es pt ru de
(en is the key).

Repo: `/Users/bytedance/repoE/naturalhistory` (shared with other sessions: never stash/reset; other
sessions often edit the same Localization files at the same time, so add entries, never rewrite or
reorder theirs; don't commit unless asked, and then only your own entries). Use your scratchpad as `$S`.

## 1. Static scan

```
python3 tools/loc/check.py --lang zh --show 40            # one language
python3 tools/loc/check.py --lang ja --show 0 --json $S/ja.json   # counts + full list as JSON
```

It reports four lists (exit code 1 if any is non-empty):

| list | what | fix |
|---|---|---|
| `data` | a shown field of `Resources/Data/*.json` (names, descriptions, groups, taxa, abilities, climate notes...) with no entry | translate |
| `code` | a string literal in `Loc.T("…")` / `Loc.F("…")` with no entry | translate (keep `{0}` placeholders and their format) |
| `same` | an entry whose translation is the English | translate, unless it is a proper name (place, genus) |
| `latin` | (zh/ja/ko) a translation still holding an English phrase | rewrite that part; scientific names in brackets are fine |

Allowed as they are, and already skipped by the script: in fr/de/es/it/pt a taxon's Latin name and a
one-word genus or place name; `realms.json` (loaded, never shown). If a new data file or field is shown
in the UI (grep `Loc.T(x.field)`), add the field to `FIELDS` in `tools/loc/check.py`; if one is never
shown, add the file to `HIDDEN`.

The scan can be slow when the disk is busy (about 30 s a language); run all languages in one command
with a long timeout or in the background.

## 2. Translate

Add entries `{"k": <English exactly as the key>, "v": <translation>}` to the end of `entries`:

```python
import json
p = 'Assets/Resources/Localization/zh.json'
d = json.load(open(p, encoding='utf-8'))
have = {e['k'] for e in d['entries']}
for k, v in add.items():
    if k not in have: d['entries'].append({'k': k, 'v': v})
open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))  # the file's own format: indent 1, no trailing newline
```

Read the file just before writing (another session may have added entries since). Conventions:

- **Taxa** (`taxonomy.json`): use the standard name of the rank (门/纲/目/科, 綱/目/科, 강/목/과,
  тип/класс/отряд/семейство). For an obscure fossil group with no standard name, build it from its
  member species' translated name, so the tree reads consistently (Telonemia → 泰罗虫门, from the
  species 泰罗虫). Say which names you coined when you report.
- **Scientific names** stay in Latin, in brackets after the translated name: `巴氏石松（Baragwanathia longifolia）`.
- **Units**: zh 米/厘米/毫米; other languages keep m/cm/mm unless the file already does otherwise.
- **Placeholders** `{0}`, `{0:0.#}`: keep every one, same format; order may change.
- **Length**: tree cards and buttons are small. After translating tree items (morphology/ethology),
  run the `tree-iterate` skill's text-fit step.
- **Loading tips**: if a translated text is a rule the loading screen states, keep the tip and its 9
  translations in step (`Assets/Scripts/UI/LoadingScreen.cs`).

Re-run step 1 until the language is clean.

## 3. In-play audit (what the static scan can't see)

Text built at run time (`"Spring-fed pool with " + plants`), enum names, and text set without
`Loc` don't show up in step 1. `Core/LocAudit.cs` catches them while the game runs, in the editor and
development builds only (nothing in release):

- `misses`: every `Loc.T`/`Loc.F` lookup the current language has no text for, with the caller;
- `seen` (zh/ja/ko): every visible UI Toolkit label, tooltip or world `TextMesh` that still holds an
  English word, with its place in the UI; species/plant scientific names are left out.

Ask the user to play in the language (or play it yourself in the editor), opening the panels in
question, then:

```
python3 tools/loc/check.py --lang zh --audit
```

(reads `~/Library/Application Support/DefaultCompany/Natural History/loc-audit-zh.txt`). For each line:
a missing entry → translate (step 2); text that never went through `Loc` → wrap it in `Loc.T`/`Loc.F`
at the place shown, building the sentence from a whole translatable format string rather than
concatenating English pieces; then compile (Unity batch mode) and re-check.

## 3b. Names shown only in Latin

The audit skips scientific names (they are meant to be shown), so a place that shows *only* the
scientific name, without the translated name, slips through both checks. Grep for it:

```
grep -rn "scientificName" --include=*.cs Assets/Scripts/UI Assets/Scripts/World Assets/Scripts/Progression
```

Every display of a `scientificName` should sit next to `Loc.T(commonName)` (or be the encyclopedia's
own scientific-name line). Example fixed on 2026-12-28: `PlantCatalog.Label` dropped the name when the
English name was just the genus ("Riccardiothallus" / "Riccardiothallus devonicus"), so 438 plants and
fungi showed only in Latin in the tile panel in every language.

## 4. Report

Per language: counts before and after for each list, what was translated, coined names, anything left
on purpose (with the reason), and code changed. Don't commit unless asked.
