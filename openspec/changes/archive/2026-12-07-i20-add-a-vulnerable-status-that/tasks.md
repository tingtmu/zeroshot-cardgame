# Tasks

## 1. Vulnerable status data

- [x] 1.1 Add `VULNERABLE = "vulnerable"` to `StatusKind` in `src/cardgame/models.py` after `SHIELD`; add `incoming_damage_increase_percent` (integer, >= 0, default 0) to `StatusRules` and `_RULE_KEYS` in `src/cardgame/statuses.py`, validated like `outgoing_damage_reduction_per_stack`; add the entry `{"kind": "vulnerable", "incoming_damage_increase_percent": 50}` to `src/cardgame/data/statuses.json`. Add `test_bundled_rules_define_vulnerable_at_50_percent` and `test_negative_incoming_increase_is_rejected` in `tests/test_statuses.py`, and update the existing missing-kind test there to expect `no rules defined for statuses ['shield', 'vulnerable']`

## 2. Applying vulnerable in battle

- [x] 2.1 In `src/cardgame/battle.py`, add `_incoming_damage(target, amount)` that returns `amount * (100 + total) // 100`, where `total` is the sum of `incoming_damage_increase_percent` over the target's statuses, each counted once; call it in the `DAMAGE` branch of `_resolve_effect` and in the placeholder attack of `_enemy_act`, and not in `_tick_status`. Add `test_vulnerable_adds_half_of_a_strike` (enemy vulnerable 1 stack, Strike 6, enemy loses 9), `test_vulnerable_rounds_down` (damage 3 becomes 4), and `test_vulnerable_does_not_amplify_poison` (poison 2 stacks and vulnerable, turn ends, enemy loses 2) in `tests/test_battle_statuses.py`
- [x] 2.2 Add `test_vulnerable_does_not_scale_with_stacks` (3 stacks, Strike deals 9) and `test_weak_applies_before_vulnerable` (player weak 2, enemy vulnerable 1, Strike of 6 becomes 3 after weak and 4 after vulnerable, so the enemy loses 4 HP) in `tests/test_battle_statuses.py`
- [x] 2.3 Add `test_vulnerable_applies_before_shield` (enemy vulnerable 1 and shield 5, Strike of 6 becomes 9, the shield absorbs 5, so the enemy loses 4 HP and the shield is removed) and `test_vulnerable_expires_after_its_duration` (vulnerable with duration 1, turn ends, the status is gone, and a later Strike deals 6) in `tests/test_battle_statuses.py`
- [x] 2.4 Add `test_vulnerable_increases_slam_on_player` in `tests/test_battle_enemy_ai.py`: player with vulnerable 1 and duration 2, enemy performs a damage-5 intent, player loses 7

## 3. Bash card and Brute enemy

- [x] 3.1 Add the card `Bash` (cost 1, effects `damage` 4 and `apply_status` vulnerable, stacks 1, duration 2) to `src/cardgame/data/cards.json`; update `test_default_data_file_has_three_example_cards` in `tests/test_default_cards.py` to expect `["Strike", "Guard", "Venom Dart", "Bash"]`, and add `test_bash_damages_and_applies_vulnerable` asserting the effects and cost in the same file
- [x] 3.2 Add the enemy `Brute` (max HP 30, gold drop 12, cycle `Slam` damage 5 then `Bellow` apply vulnerable stacks 1 duration 2, targeting the opponent by default) to `src/cardgame/data/enemies.json`; update `test_bundled_file_exists_and_loads_two_enemies` in `tests/test_enemies.py` to expect `{"Slime", "Cultist", "Brute"}`, and add `test_bundled_brute_loads_as_slam_then_bellow` and `test_bundled_brute_has_max_hp_30_and_drop_12` in the same file
- [x] 3.3 Add `test_bellow_gives_player_vulnerable` in `tests/test_battle_enemy_ai.py`: a battle with `Brute` performs `Bellow` against a player with no statuses, and the player has vulnerable with 1 stack and duration 2 afterwards

## 4. Full seeded battle

- [x] 4.1 Add `test_seeded_brute_battle_uses_vulnerable` in `tests/test_battle_e2e.py`: seed 42, max HP 40, max energy 3, a deck of 20 `Bash` and 20 `Strike`, the `Brute` with its AI, played through `start_turn`, `play_card`, and `end_turn` until the battle is over; assert the player wins, at least one hit on `Brute` while it had vulnerable dealt 9, at least one `Slam` on the player while vulnerable dealt 7, `gold` and `gold_dropped` are both 12, and a second run with the same seed and play sequence gives the same log and HP after each turn

## 5. Documentation

- [x] 5.1 Update `README.md`: list `vulnerable` with `poison`, `weak`, and `shield` as a status kind, document `incoming_damage_increase_percent` in the status rule table and say it does not affect poison, and add `Bash` and `Brute` to the bundled examples with their values (no test; documentation only)

## 6. Verification

- [x] 6.1 uv run pytest passes
