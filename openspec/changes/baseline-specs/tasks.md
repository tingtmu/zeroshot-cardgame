# Tasks

## 1. Scenario audit

- [ ] 1.1 For every `#### Scenario` in `specs/*/spec.md`, find the test under `tests/` that asserts it, or mark it MISSING; verify the audit lists every scenario with a test name or MISSING

## 2. Cards

- [ ] 2.1 Add a unit test for each MISSING `cards` scenario (bundled cards, duplicate name, unknown key, unknown effect type, amount validation, boolean amount, apply_status fields, default targets, draw with target, new card from data); verify `uv run pytest -q tests/test_loader.py tests/test_effect_target.py` passes

## 3. Turn flow

- [ ] 3.1 Add a unit test for each MISSING `turn-flow` scenario (turn start, discard at end of turn, energy refill, card too expensive, reshuffle, small deck, same-seed reproducibility, battle end, invalid actions, placeholder attack); verify `uv run pytest -q tests/test_battle.py tests/test_battle_e2e.py` passes

## 4. Statuses

- [ ] 4.1 Add a unit test for each MISSING `statuses` scenario (bundled rules, missing kind, stacking merge, poison ticks, weak reduction and rounding, shield absorption, poison absorbed, guard expiry, status resolution order, status applied during a turn); verify `uv run pytest -q tests/test_statuses.py tests/test_battle_statuses.py` passes

## 5. Enemy AI

- [ ] 5.1 Add a unit test for each MISSING `enemy-ai` scenario (bundled enemies, duplicate name, cycle order, seeded weighted sequence, weight frequency, visible intent, no intent without AI, intent effects, intent validation, new enemy from data); verify `uv run pytest -q tests/test_enemies.py tests/test_battle_enemy_ai.py` passes

## 6. Integration

- [ ] 6.1 Run one seeded battle twice from the same seed and action list, and compare the per-turn outcomes; verify the two outputs are identical
- [ ] 6.2 Run `openspec validate baseline-specs --strict`; verify it reports no errors
- [ ] 6.3 Run the full suite; verify `uv run pytest` passes
