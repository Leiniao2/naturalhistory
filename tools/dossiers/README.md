# Organism dossiers

One Markdown file per animal (`animals/<species id>.md`) or plant, alga or fungus
(`plants/<plant id>.md`): everything known about how the organism looks and moves, gathered from
the web with sources. The model-iterate skill (`.claude/skills/model-iterate/SKILL.md`, step A)
writes them, and every later round reads and extends them instead of researching from scratch.
Sections: identity, age, size, sexes and life stages, body plan and proportions (measured),
surface, colour, posture and movement, physiology and ecology, references, data problems.

`ledger.json` records each organism that has been through the loop: verdict (good, improved,
needs-work, blocked), rounds, date and a one-line note. Read and write it with
`python3 -I .claude/skills/model-iterate/next.py` (`--status`, `--record`, or no flag to list
what to do next).
