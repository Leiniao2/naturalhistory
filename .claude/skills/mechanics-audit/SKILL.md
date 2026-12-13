---
name: mechanics-audit
description: Read-only audit of the game's mechanics and formulas - inventory every rule calculation (combat, stats and trait bonuses, abilities, actions, food, movement and terrain stress, births, evolution, EP, territory, climate and events, ages and turns, vision, map size), write each as one plain formula card, run it through a fixed checklist (magic numbers, duplicated formulas, long multiplier chains, stacked caps, per-group special cases, values out of scale, text that disagrees with code, dead parameters) and present a ranked list of what could be simplified or improved, with the formula before and after and what it would change. Never edits code or data. Use when the user says the rules or formulas are too complicated / "不简洁" / "太复杂", asks which mechanics could be merged, simplified or optimized, wants a list or review of all the calculations, or asks for a 机制审查 / 公式审查 / 检验机制列表.
---

# Mechanics audit: list every formula, check it, suggest, change nothing

The rules of the game have grown one fix at a time, so many formulas now carry extra factors,
caps on caps, special cases and copies in other places. This skill puts all of them in one list,
checks each against the same checklist, and gives the user a ranked set of suggestions to decide on.

**It presents results only.** It never edits anything under `Assets/`, `tools/` or the data files,
never commits, and doesn't "just fix the easy ones". It may run read-only commands, the offline
simulators (with throw-away numbers) and Unity batch exports that write to the scratchpad. The
user picks which suggestions to carry out, later, as a separate request.

Repo: `/Users/bytedance/repoE/naturalhistory` (other sessions are editing it at the same time:
read the code as it is now, and write the date and `git rev-parse --short HEAD` at the top of
the report). Use your scratchpad as `$S`.

## 1. Inventory (one minute)

```sh
python3 -I .claude/skills/mechanics-audit/inventory.py . $S/inv.md --json $S/inv.json
```

For each domain it lists the methods that compute something, ranked by a rough **score** (literals
+ Mathf calls + 2×clamps + 3×special-case branches on names/groups + random draws + ½×multiplications).
It also lists every named constant, the same literal value found in 3 or more files, and the
numeric fields of the data JSON files (how many records, range, how many distinct values).
Methods that only animate or lay out (poses, jaws, colours, labels) are counted but left out of the
tables.

The score only says where to look first. Check two things before trusting it:

- **Unassigned** at the bottom: a gameplay file that no domain names. Add it to `DOMAINS` in
  `inventory.py` (this file is the skill's own, so keeping its map current is allowed) and run again.
- **Not found**: a file the map names that has moved. Fix the map.

Rules that live in data rather than code count too: `abilities.json`, `actions.json`, `ages.json`,
`bioworks.json`, `genes.json`, `trait_rules.json`, `realms.json`, `evolution.json`, `factions.json`,
the numbers in `morphology.json` / `ethology.json`, and `species.json` fields such as `colonySize`.
Two copies of rules exist outside C#: `tools/balance-sim/engine.js` (combat, stats, food, terrain
stress, niches) and `tools/ai-league/sim.js`. A copy is a finding of its own (see C6).

The AI's strategy numbers (`AiStrategy.cs`, `ai_strategy.json`) are not rules: leave them to the
`ai-league` skill. Tree task counts belong to `tree-iterate`. Model shapes and animation aren't
mechanics at all.

## 2. One card per mechanic

A **mechanic** is one quantity the player feels: damage of a strike, a unit's hp, the EP price of
an item, how far a unit moves, how many wild young are born, how much a hex hurts, how big a
colony looks. One mechanic may be spread over several methods and a data file; one method may feed
several mechanics. Read the code of each (all of it, not only the high-scoring lines) and write:

```
### <mechanic> (<domain>)
Formula:   (illustration only) damage = atk × FightScale(a,b) × (1 − 0.6·def/(def+atk)) × terrain × trait, clamp 1..hp
           (plain maths, every factor named; constants with their values; the order of caps)
Inputs:    where each comes from (species.json attack, TraitBonuses, TerrainStress…)
Range:     smallest / typical / largest value in real play (step 3)
Code:      Assets/Scripts/World/Combat.cs:309, CombatStats.cs:142 (+ engine.js:120 copy)
Player sees: AttackPreview numbers / tooltip / encyclopedia line / loading tip / nothing
Findings:  C2 ×2, C4, C7 (step 4)
```

Write the formula as it **really** runs, after every fallback and branch; when it differs by case,
give the general rule and list the exceptions under it. If you can't write a formula in one or two
lines, that is itself the main finding.

With many domains, the reading can go to parallel subagents (one per 2-3 domains), each given the
card format, the checklist below and the list of files from `inv.md`, told not to edit anything.
Spot-check what comes back against the code before it goes in the report: a subagent's formula
is a claim.

## 3. Measure the ranges

Plug in real values, not imagined ones: take the inputs from the data (the smallest, median and
largest species, the first and last period, with and without the strongest trait bonuses) and work
out each formula's output. A short Python script in `$S` that reads the JSON is enough; for combat,
the `tools/balance-sim` engine (`node`, numbers changed only in memory) gives win rates. Write down:

- the spread (largest ÷ smallest) and whether it is what the design wants;
- the factors that never change anything in practice (always 1, always capped, always the same);
- where a cap or clamp actually bites, and for how many species / periods;
- for EP and anything that scales with the period, all periods side by side.

## 4. The checklist

Each mechanic is checked against all of these. Name findings by code so the report can count them.

| # | Check | What counts as a finding |
|---|---|---|
| C1 | **Magic numbers** | a literal that sets the balance with no name and no comment saying why |
| C2 | **Same idea, two formulas** | one quantity (size, strength, period growth, distance) computed differently in two places, e.g. square root here and cube root there; or two copies of one formula that may drift apart (e.g. the real strike and its preview: compare `Combat.Strike` with `Combat.Predict`) |
| C3 | **Long chains** | more than ~4 multiplied factors, or factors that partly undo each other (a boost and then a penalty on the same input) |
| C4 | **Stacked caps** | Clamp then SoftCap then Max on the same value; a boost applied after a cap that the cap was meant to stop; caps that never bite, or bite almost always |
| C5 | **Special cases** | branches on species, group, tag or name strings that a general rule from the data could replace (the project's rule: one rule for all, no per-group special cases) |
| C6 | **Copies outside C#** | a formula also hand-written in `engine.js`, `sim.js`, a Python tool, a shader or the UI preview, which must be kept in step |
| C7 | **Scale** | outputs spanning far more (or less) than the design wants; one mechanic growing exponentially while the ones it meets grow linearly; rounding that eats a factor (an int cast that turns ×1.1 into ×1) |
| C8 | **Dead or flat parameters** | a constant or JSON field never read, read but with no effect, the same value in every record, or a factor ≡ 1 |
| C9 | **Hidden from the player** | an outcome the player can't predict from anything on screen: no preview, no tooltip, hidden random draws, or a preview that leaves out a factor |
| C10 | **Text disagrees** | a loading tip, encyclopedia line, card text, `docs/*.md` or one of the 10 translations stating a number or rule the code doesn't do |
| C11 | **Order and timing** | a result that depends on the order units act or the order bonuses are added in, or on when in the turn it is computed |
| C12 | **Cost** | a formula recomputed per frame or per hex that could be cached or computed once per turn (only when it shows up) |

Not every busy formula is a bad one. A finding needs a reason the player or the maintainer would
be better off; "it has many numbers" isn't one.

## 5. Suggestions

For each finding, one suggestion of one of these kinds:

- **合并 merge**: two formulas or copies become one (state which one survives);
- **删减 cut**: drop a factor, cap, branch or field that doesn't change play (show by step 3 that it doesn't);
- **统一 unify**: one rule replaces special cases or two different curves;
- **命名 name**: a magic number becomes a named, commented constant or a data field;
- **显示 show**: the preview or tooltip gains the factor it leaves out; the text is corrected;
- **保留 keep**: it looks complicated but every part earns its place: say why, so the next audit doesn't raise it again.

Each suggestion carries:

- **Before / after**: the formula as it is and as proposed, both in plain maths.
- **Effect on play**: who changes and by how much, from the step 3 numbers ("Cambrian predators
  lose ~8% damage; nothing else moves"). A suggestion that would shift balance says so plainly; one
  that changes nothing the player sees is pure tidying.
- **Work and risk**: files touched (including copies, translations, tips); whether saves or the
  simulators are affected; size S / M / L.
- **Priority**: P1 a real problem for players (wrong text, hidden factor, a broken cap, copies
  that already disagree); P2 a clear simplification at low risk; P3 tidying.

Rank by priority, then by how much simpler the rules become for the work. Don't invent
suggestions to fill the list: a domain with nothing worth changing says so.

## 6. Present

Write the report in Chinese (the formulas and code names stay as they are) to
`~/Desktop/机制审查_<YYYY-MM-DD>.md`:

1. **概览**: date, commit, how many mechanics, findings per checklist item, and the 10 suggestions
   most worth doing, one line each with priority and size.
2. **机制清单**: one table of every mechanic: domain, one-line formula, factors, caps, special
   cases, where the player sees it, finding codes.
3. **逐个机制**: the cards of step 2, each followed by its findings and suggestions.
4. **建议汇总**: all suggestions in one table (ID like `S-COMBAT-3`, kind, before → after, effect,
   size, priority), so the user can answer "do S-COMBAT-3, S-EP-1".
5. **保留项**: what was checked and kept, with the reason.
6. **附录**: the inventory (`$S/inv.md`) and the range tables.

If the report is long, also publish it as a private artifact page (call the artifacts `guide`
first) so the tables are readable, and give the link.

In the reply, say where the report is, give the top suggestions in a few lines, and stop: no
code changes, no "shall I start on these" pile-up of follow-ups beyond one line asking which IDs
to carry out. When the user later picks IDs, that is a normal coding request (and then, if a
rule a loading tip states changes, the tips and their 9 translations change with it).

## Repeating the audit

Keep the previous report. On a new run, compare: which suggestions were carried out, which were
kept on purpose (don't raise them again unless the code changed), and what is new since. The
overview then opens with that difference.
