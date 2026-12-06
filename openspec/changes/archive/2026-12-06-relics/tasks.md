# Tasks

## 1. Relic data and loading

- [x] 1.1 Add `relics.py` with a `TriggerPoint` enum (`battle_start`, `turn_start`, `turn_end`), a `Trigger` dataclass, and a `Relic` dataclass; verify `uv run pytest -q tests/test_relics.py` passes after adding tests for the data types
- [x] 1.2 Add `load_relics` and `parse_relics` that reuse `parse_effect`, and reject unknown keys, unknown triggers, and duplicate names; add tests for "Relic with a turn-end trigger loads", "Unknown trigger is rejected", and "Duplicate relic name is rejected"; verify `uv run pytest -q tests/test_relics.py` passes

## 2. Battle start

- [x] 2.1 Add a `relics` parameter to `Battle.__init__`, deduplicate by name keeping the first, and fire `battle_start` triggers at the end of `__init__`; add tests for "Battle start shield goes to the player", "Duplicate relic applies once", and "New battle has no relic effects"; verify `uv run pytest -q tests/test_battle.py tests/test_relics.py` passes

## 3. Turn start

- [x] 3.1 Fire `turn_start` triggers at the end of `start_turn`, after `_draw`; add tests for "Turn start draw adds a card" and "Battle start does not refire on a new turn"; verify `uv run pytest -q tests/test_battle.py tests/test_relics.py` passes

## 4. Turn end

- [x] 4.1 Fire `turn_end` triggers in `end_turn` after the discard and before `_enemy_act`, and return early if the battle is over; add tests for "Turn end relic resolves before the enemy acts" and "Turn end draw survives into the next turn"; verify `uv run pytest -q tests/test_battle.py tests/test_relics.py` passes

## 5. Integration

- [x] 5.1 Run `openspec validate relics --strict`; verify it reports no errors
- [x] 5.2 Run the full suite; verify `uv run pytest` passes
