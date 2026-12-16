---
name: ai-league
description: Make the computer players smarter by self-play - simulate thousands of theoretical games (no Unity, no UI) between AI strategies, study what the losing side did wrong, write a challenger that fixes it (numbers or new behaviour), and promote it only when it beats the champion and every past champion with confidence; repeat, GAN-style, each champion becoming the next opponent. Use when the AI is "too dumb"/"太傻", plays badly or predictably, wastes EP, never attacks or always suicides, or the user asks to improve, tune or train the AI's strategy.
---

# AI league: simulate, learn from the loser, challenge, promote

The computer players (`Assets/Scripts/Players/AiPlayers.cs`) play by a **strategy**: every number
and choice in their play that isn't a rule of the game. The strategy lives in
`Assets/Scripts/Players/AiStrategy.cs`, and the shipped one is `Assets/Resources/Data/ai_strategy.json`.
This skill improves it with a loop like a GAN or a self-play league:

- **Champion.** The current best strategy. It is the opponent each challenger must beat.
- **Challengers.** New strategies made to beat it. Either Claude writes one from the losers'
  mistakes, or the automatic search makes small numeric mutations.
- **Judge.** Thousands of mirrored theoretical games. A challenger is promoted only if it beats the
  champion with 95% confidence and doesn't clearly lose to any earlier champion (the hall), so the
  league can't go round in circles (rock-paper-scissors).

Then the new champion is the opponent, and the loop goes round again.

Repo: `/Users/bytedance/repoE/naturalhistory`. Other sessions edit it in parallel: never stash,
reset or checkout, edit only what you change, and don't commit unless asked. Use the session
scratchpad as `$S` for dumps and logs. Keep a round log in `$S/league_log.md`. For each round
record the loser profile, your hypothesis, the change, the gauntlet numbers and the verdict.

## The pieces

- `tools/ai-league/sim.js`: the theoretical game, about 60 ms for a 30-turn 4-player game.
  - It reuses the balance simulator's port of the combat, moving, food and terrain rules
    (`tools/balance-sim/engine.js`, data from `tools/balance-sim/export_data.py`).
  - It adds the strategic layer with the game's numbers: EP, habitat centers and their landform
    income, reproduction, evolution links, founding, raiding, kill rewards and wild animals.
  - One game is one period; the league plays every period.
  - Its header lists what is left out: tree items, bioworks, realm abilities, fog, the sky layer,
    disasters and period changes.
  - Score: half the seat's share of animal power, half its share of habitat centers; an
    eliminated seat scores 0. The winner is the top score.
- `tools/ai-league/league.js`: `duel`, `gauntlet`, `promote`, `evolve`, `replay` (see its header).
- `tools/ai-league/strategies/`:
  - `champion.json`;
  - `hall/` (past champions);
  - `candidates/` (challengers);
  - `*.json` of any name.
- **The seat AI in sim.js (`playSeat` and its helpers) mirrors `AiPlayers.PlayTurn`.** They
  must stay the same play. A behaviour exists in both or in neither, under the same strategy field.

## 0. Check the setup

```sh
python3 tools/balance-sim/export_data.py        # if species/abilities data changed since data.js
node tools/ai-league/league.js duel tools/ai-league/strategies/champion.json tools/ai-league/strategies/champion.json --games 200
```

Self against self must come out at exactly 50% (the mirrored seats cancel all luck). If not,
something in sim.js depends on the seat order: fix that first.

## 1. Play and profile the loser

```sh
node tools/ai-league/league.js duel <challenger-or-champion>.json tools/ai-league/strategies/champion.json --games 800 --dump $S/games.jsonl
```

The output gives:

- A's win share with its 95% interval, and the same per period;
- a **per seat, per game** table, A vs B and **winners vs losers**.

Read the winners/losers columns as a diagnosis. Each line below is a symptom, what it means, and a
typical fix:

- **`ep` high at the end, `epSpent` low.** The loser hoarded EP. Fix: spend earlier
  (reproduce or evolve chances, found sooner).
- **`idle` high.** Groups do nothing for many turns. Fix: give them a useful default
  (gather near centers, guard, scout for landforms).
- **`centersLost` high.** Its centers are taken by walk-ins. Fix: guard centers and retake them.
- **`lostToPlayer` / `lostToWild` high, or `diedAttacking` > 0.** Bad fights. Fix: risk weights
  and target choice.
- **`attrition` high.** It starves or stands on ground it can't live on. Fix: food-aware moves
  and births.
- **`found` low, `centers` low.** Slow expansion, low income. Fix: the found thresholds.
- **`evolve` low.** It stays primitive. Fix: evolve chance and cost awareness.

Also check the per-period line. A strategy that wins overall but loses badly in one period
usually has a rule that is wrong for that period's animals (for example sea vs land, or hunters
vs grazers).

To see *how* a loss happened, pick a pair from the dump where A lost
(`jq -c 'select(.seats[.winner].label=="B") | [.seed,.age]' $S/games.jsonl | head`) and replay it:

```sh
node tools/ai-league/league.js replay A.json B.json --seed <seed> --age <age> [--flip 1]
```

It shows each seat turn by turn: groups/centers/ep/income/species/power. Find the turn where the
loser fell behind and what it was doing (or not doing) then.

## 2. Write a challenger

Copy the champion into `tools/ai-league/strategies/<name>.json`, giving it a new `"name"`, and
change it. There are two kinds of change:

- **Numbers.** Edit the fields directly. To search them automatically, run
  `league.js evolve --pop 16 --gens 8 --games 160`, which mutates numbers and the action `order`
  against the champion and writes `candidates/evo-N.json`. It is cheap, so run it after every new
  behaviour to tune that behaviour's numbers.
- **Behaviour** (the real "smarter"). This needs code. Do it in this order:
  1. Add a field to `AiStrategy.cs` (C#) and to `DEFAULT_STRATEGY` in `sim.js`. Its default must
     keep the old play, such as a flag set to `false` or a weight of `0`. The champion then still
     plays exactly as before.
  2. Implement it in `sim.js` (the seat AI) and test it in the league.
  3. Only once it has been promoted, implement the same behaviour in `AiPlayers.cs`, using the
     game's real APIs. The C# must compile.
  4. If it is a new action, also add a name to `order` (`"guard"`, `"retake"`...). Add it in both
     places.

Ideas the profile often leads to:

- Guarding its own centers: keep a group on or next to each center, and retake a lost one.
- Spending EP down to a reserve instead of rolling dice: if EP > X, reproduce.
- Founding where the most landforms are in range.
- Massing groups before attacking a player.
- Hunting wild animals for EP early on.
- Avoiding foes stronger than itself.
- Fleeing when hurt, then resting to heal.

Keep each challenger to **one idea**, so its result says whether that idea is good.

## 3. The gauntlet

```sh
node tools/ai-league/league.js gauntlet tools/ai-league/strategies/<name>.json --games 800
```

It uses fresh seeds that the challenger was never tuned on. It passes when:

- the challenger beats the champion with the whole 95% interval above 50%;
- and against each hall member, the challenger's interval doesn't fall entirely below 45%.

If the result is close, raise `--games` to 1600 rather than re-rolling seeds until it passes. A
challenger tuned on seeds and judged on the same seeds proves nothing: the gauntlet's seeds start
at 100001, far from those `duel` and `evolve` use.

If it fails, write down why in the log, then go back to 1 with the new profile. A failure that
shows the idea hurts is also a result: don't retry it with a bigger dose.

## 4. Promote

```sh
node tools/ai-league/league.js promote tools/ai-league/strategies/<name>.json
```

The old champion goes to `hall/`. The challenger becomes `champion.json` and
`Assets/Resources/Data/ai_strategy.json`, which the game reads, so the shipped AI plays it. If
the challenger brought new behaviour, port it to `AiPlayers.cs` now (step 2.3) and check it
compiles: batch-compile, or let the open editor recompile.

Then go back to 1 with the new champion as the opponent. Stop when:

- two rounds in a row find nothing that passes;
- or the user's goal is met;
- or after about 6 rounds.

Then report:

- the champions in order, with the win share of each over the one before;
- what each round changed and why (from the loser profile);
- what the sim leaves out, which might make the real game differ.

## Rules

- **The sim is a model.** When a rule of the game changes (combat, EP, centers, reproduction), update
  sim.js to match before trusting the league. Re-export `data.js` after data changes.
- **Strategy, not cheating.** The AI plays by the human's rules: no extra EP, no seeing through fog.
  Difficulty is a separate thing (`GameOptions`), not the strategy.
- **Personality stays.** Faction personalities (`factions.json`) say what a realm likes doing, and
  the strategy says how well it does it. Don't flatten every faction into one style: the
  `*Shift` fields are for small corrections, not for overriding.
- **Fun.** An AI that only turtles or only rushes may win in the sim and still be no fun to play
  against. If the winning strategy becomes extreme (for example it never attacks the human, or it
  rushes on turn 2), tell the user before promoting.
