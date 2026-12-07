# Tasks

## 1. Second phase data

- [ ] 1.1 In `src/cardgame/enemies.py`, add a frozen `SecondPhase` dataclass (`hp_percent: int`, `pattern: IntentPattern`) and an optional `second_phase: SecondPhase | None = None` field on `EnemyDefinition`; add `"second_phase"` to `_ENEMY_KEYS`, and add `_parse_second_phase` that rejects unknown keys with `second_phase has unknown keys [...]`, requires `hp_percent` to be an int (not bool) from 1 to 99 with the message `'hp_percent' must be an integer from 1 to 99`, and parses `pattern` with `_parse_pattern`. Add `test_second_phase_defaults_to_none_for_existing_enemies`, `test_second_phase_hp_percent_zero_is_rejected`, `test_second_phase_hp_percent_100_is_rejected`, `test_second_phase_unknown_key_is_rejected`, and `test_second_phase_pattern_is_validated` in `tests/test_enemies.py`
- [ ] 1.2 Add the enemy `Overlord` to `src/cardgame/data/enemies.json`: max HP 50, gold drop 20, normal cycle `Slam` (damage 6) then `Fortify` (apply shield, stacks 5, duration 2, target self), and `second_phase` with `hp_percent` 50 and a cycle of `Rampage` (damage 9) then `Crush` (damage 6, then apply vulnerable, stacks 1, duration 2). Update `test_bundled_file_exists_and_loads_two_enemies` in `tests/test_enemies.py` to expect `{"Slime", "Cultist", "Brute", "Overlord"}`, and add `test_bundled_overlord_has_max_hp_50_drop_20_and_second_phase_at_50` and `test_bundled_slime_has_no_second_phase` in the same file

## 2. Phase choice in the AI and battle

- [ ] 2.1 In `src/cardgame/enemies.py`, give `EnemyAI.__init__` an optional `second_phase`, pass it from `EnemyDefinition.create_ai()`, and change `EnemyAI.choose` to `choose(rng, unit=None)`: when a second phase exists and `unit` is None, raise `TypeError`; otherwise use the second pattern while `unit.hp * 100 <= unit.max_hp * hp_percent`, resetting the cycle position to 0 when the active pattern changes. Add `test_choose_at_half_hp_uses_second_pattern` (Overlord unit HP 25 of 50 gives `Rampage`), `test_choose_above_half_hp_uses_normal_pattern` (HP 26 gives `Slam`), `test_second_pattern_starts_at_first_intent` (three choices at HP 26 give `Slam`, `Fortify`, `Slam`, then HP 25 gives `Rampage`, and the next gives `Crush`), `test_choose_without_unit_rejected_for_second_phase`, and `test_enemy_without_second_phase_ignores_hp` (Slime at HP 1 chooses `Harden` after `Tackle`) in `tests/test_enemies.py`
- [ ] 2.2 In `src/cardgame/battle.py`, call `self._enemy_ai.choose(self.rng, self.enemy)` in `__init__` and in `_enemy_act`, leaving the stored `_enemy_intent` unchanged between enemy actions. Add `test_overlord_opens_with_slam` (`enemy_intent` is `Slam` at start with the enemy at 50 HP), `test_threshold_crossed_on_player_turn_keeps_shown_intent` (player at 40 HP, enemy HP set to 25 after `start_turn()`, `end_turn()` leaves the player at 34 and `enemy_intent` as `Rampage`), and `test_rampage_deals_nine_on_next_action` (continuing from 34 HP, a further `start_turn()` and `end_turn()` leaves the player at 25) in `tests/test_battle_enemy_ai.py`

## 3. Full seeded battle

- [ ] 3.1 Add `test_seeded_overlord_battle_switches_to_rampage` in `tests/test_battle_e2e.py`: seed 42, player max HP 60, max energy 3, 0 gold, a deck of 40 `Strike`, the `Overlord` with its AI, played through `start_turn`, `play_card`, and `end_turn` until the battle is over; assert the player wins, `Rampage` was performed at least once, gold and `gold_dropped` are both 20, and add `test_seeded_overlord_battle_is_reproducible` in the same file asserting a second run with seed 42 and the same actions gives the same player HP after each turn

## 4. Documentation

- [ ] 4.1 Update `README.md`: in the Enemies section document the optional `second_phase` key (`hp_percent` from 1 to 99 and its `pattern`), the rule that the second pattern is used at or below `hp_percent` percent of max HP and starts at its first intent, that the phase is decided when an intent is chosen so the shown intent still resolves, and add `Overlord` (max HP 50, gold drop 20, second phase at 50 percent) to the bundled examples (no test; documentation only)

## 5. Verification

- [ ] 5.1 uv run pytest passes
