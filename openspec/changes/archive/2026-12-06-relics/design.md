# Design

## Context

`Battle` drives the turn loop in `battle.py`: `__init__` sets up piles and the first enemy intent, `start_turn` draws,
and `end_turn` discards, enemy acts, then statuses resolve. Card and enemy effects all go through
`Battle._resolve_effect`. Data is parsed by `loader.py` (`parse_effect`) and `enemies.py`. See proposal.md for the
behaviour, and the delta specs in this change folder for the requirements.

## Goals / Non-Goals

**Goals:**
- Relic triggers reuse `parse_effect` and `_resolve_effect`, so relic effects cannot drift from card effects.
- A battle with no relics runs exactly the same code path as before, apart from empty loops.

**Non-Goals:**
- No relic persistence, rarity, or reward flow. These belong to a later run/meta change.
- No enemy relics and no relic-driven card changes such as cost reduction.

## Decisions

**Triggers are a code-defined enum (`TriggerPoint`), relics are data.** The same reasoning as keywords in
`card-keywords`: the engine decides when a trigger can fire, and data decides what it does. Alternative considered:
a free-form `when` string matched against a registry. Rejected, because a typo would load silently and never fire.

**Relics are passed to `Battle(relics=...)` and deduplicated by name in `__init__`, keeping the first.** This keeps
"each relic applies at most once per battle" in one place instead of in each trigger point. Alternative considered:
dedupe in the loader. Rejected, because the same relic list could be passed to the battle by different callers.

**`battle_start` fires at the end of `Battle.__init__`.** This is after the piles and the first enemy intent are set,
so it sees a complete battle and runs before the first `start_turn`. It is the only trigger that never repeats.

**`turn_start` fires at the end of `start_turn`, after `_draw`.** Its effects run on the same hand that the draw
produced, which the turn-start scenario checks.

**`turn_end` fires in `end_turn` after the hand is discarded and before `_enemy_act`.** If a relic kills the enemy,
`end_turn` returns before the enemy acts, which matches the existing `is_over` checks.

## Risks / Trade-offs

- [A `turn_end` relic with a `draw` effect puts cards into hand after the discard, and the next `start_turn` draws on
  top of them] → Decided by the user: allowed. Pinned by the "Turn end draw survives into the next turn" scenario in
  the relics delta.
- [Relic effects that raise `BattleError`, such as draws on an empty battle] → Relic effects use the same resolution
  as cards, so there is no new error path.
