# Design

## Context

Enemies are data: `enemies.py` parses `enemies.json` into `EnemyDefinition`s, `create_ai()` returns an `EnemyAI` that owns the
intent pattern and cycle position, and `Battle` asks the AI for an intent at start and after each enemy action (`battle.py`,
`_enemy_act`). Today `EnemyAI.choose(rng)` sees only the RNG, so it cannot react to the enemy's HP. The boss needs that
input, and the switch must stay deterministic and must not change the sequence of any existing enemy.

## Goals / Non-Goals

**Goals**
- A boss's second intent pattern and its HP threshold are defined in `enemies.json` only.
- Enemies without `second_phase` keep the exact current behaviour, including RNG draws and cycle positions.
- The phase is a pure function of the enemy's current HP at the moment an intent is chosen.

**Non-Goals**
- Mid-turn intent swapping, multiple phases, healing-aware phase rules, or any UI.

## Decisions

1. **Data shape.** An optional `second_phase` object on the enemy: `{"hp_percent": 50, "pattern": {...}}`. `enemies._parse_enemy`
   adds `second_phase` to `_ENEMY_KEYS`. A new `_parse_second_phase` rejects unknown keys, requires `hp_percent` to be an `int`
   (not `bool`) in 1..99, and parses `pattern` with the existing `_parse_pattern`. Errors are `EnemyDataError`.

2. **Model.** `SecondPhase` is a frozen dataclass (`hp_percent: int`, `pattern: IntentPattern`), defined next to `IntentPattern`.
   `EnemyDefinition` gains `second_phase: SecondPhase | None = None`; `create_ai()` passes it to `EnemyAI`. `create_unit()` is unchanged.

3. **Phase selection lives in `EnemyAI`.** `EnemyAI.__init__(pattern, second_phase=None)` keeps the existing constructor working.
   `choose(rng, unit=None)`: when `second_phase` is set, `unit` is required (`TypeError` otherwise), and the active pattern is
   `second_phase.pattern` when `unit.hp * 100 <= unit.max_hp * second_phase.hp_percent`, else `pattern`. When the active pattern
   changes from the normal one to the second one, the cycle position resets to 0. Without `second_phase`, `unit` is ignored, so
   `choose(rng)` in existing code and tests is unchanged. Weighted mode draws from the same `rng` exactly as before.

4. **Battle passes the enemy.** `Battle.__init__` and `_enemy_act` call `self._enemy_ai.choose(self.rng, self.enemy)`. The
   intent that is already stored in `_enemy_intent` is not recomputed when HP changes, so the intent the player saw is the one
   that resolves. The new phase shows from the following choice.

5. **Bundled boss.** `Overlord` is appended to `enemies.json` with a cycle normal pattern and a cycle second pattern, so its
   intents are fixed and the RNG is not drawn for it. Its second pattern uses only existing effect kinds (`damage`,
   `apply_status`) and the bundled `vulnerable` status.

## Risks

- A test that calls `EnemyAI.choose` without a unit on a boss would fail loudly with `TypeError`; that is intended.
- The full-battle test depends on the player winning; the numbers are chosen so the boss cannot survive four player turns of
  three 6-damage Strikes, which keeps the outcome independent of hand draws.
