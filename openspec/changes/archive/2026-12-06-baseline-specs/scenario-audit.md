# Scenario audit: baseline-specs

Every `#### Scenario` in `specs/*/spec.md` (54 in total) mapped to the unit test
that asserts its THEN clauses. Paths are relative to the repository root.

"Existing" means a test already in `tests/` asserted the THEN clauses with the
scenario's own values. "Added" means no existing test did that, so a test was
added for it. Where an existing test covered the same rule with different
numbers, the scenario's own values were added as a new test.

## cards (12)

| Scenario | Test | Status |
| --- | --- | --- |
| Bundled cards load | `tests/test_default_cards.py::test_default_data_file_has_three_example_cards` | Existing |
| Duplicate card name is rejected | `tests/test_loader.py::TestParseCards::test_rejects_malformed_data` (case `duplicate card name 'Dup'`) | Existing |
| Unknown card key is rejected | `tests/test_loader.py::TestBaselineCardScenarios::test_unknown_card_key_is_named_in_the_error` | Added (existing case did not check the key name) |
| Unknown effect type is rejected | `tests/test_loader.py::TestParseCards::test_rejects_malformed_data` (case `unknown effect type`) | Existing |
| Amount must be a positive integer | `tests/test_loader.py::TestParseCards::test_rejects_malformed_data` (case `must be >= 1`) | Existing |
| Booleans are not integers | `tests/test_loader.py::TestBaselineCardScenarios::test_boolean_damage_amount_is_rejected_with_integer_message` | Added (only the model-level bool check existed) |
| Venom Dart applies poison | `tests/test_default_cards.py::test_venom_dart_damages_and_poisons` | Existing |
| Missing status is rejected | `tests/test_loader.py::TestParseCards::test_rejects_malformed_data` (case `missing 'status'`) | Existing |
| Damage defaults to the opponent | `tests/test_effect_target.py::TestBaselineTargetScenarios::test_damage_without_target_costs_the_enemy_its_amount` | Added |
| Shield defaults to the performer | `tests/test_battle.py::TestPlayingCards::test_shield_effect_grants_shield_status_to_player` | Existing |
| Draw with a target is rejected | `tests/test_effect_target.py::TestBaselineTargetScenarios::test_draw_with_target_error_says_draw_must_not_set_target` | Added (exact message) |
| New card is usable from data alone | `tests/test_battle.py::TestBaselineDataOnlyCard::test_new_damage_card_of_amount_nine_deals_nine` | Added (existing test used amount 10) |

## turn-flow (13)

| Scenario | Test | Status |
| --- | --- | --- |
| First turn starts | `tests/test_battle.py::TestTurnStart::test_turn_counter_increments_each_turn`; `::test_start_turn_draws_cards_and_refills_energy` | Existing |
| Hand is discarded at end of turn | `tests/test_battle.py::TestBaselineTurnFlowScenarios::test_three_card_hand_is_discarded_at_end_of_turn` | Added (existing test had 4 cards in hand) |
| Energy refills | `tests/test_battle.py::TestTurnStart::test_start_turn_draws_cards_and_refills_energy` | Existing |
| Card too expensive | `tests/test_battle.py::TestBaselineTurnFlowScenarios::test_card_too_expensive_message_is_exact` | Added (existing test matched only `costs 4 energy`) |
| Discard pile is reshuffled into the draw pile | `tests/test_battle.py::TestBaselineTurnFlowScenarios::test_seven_card_deck_reshuffles_discard_on_second_turn` | Added (existing test used a 3-card deck) |
| Small deck draws what exists | `tests/test_battle.py::TestBaselineTurnFlowScenarios::test_three_card_deck_with_five_per_turn_draws_all_three` | Added |
| Same seed and actions give the same battle | `tests/test_battle_e2e.py::test_same_seed_and_actions_give_identical_hands_and_hp_each_turn` | Added (task 6.1; existing tests did not compare hands and HP per turn) |
| Enemy defeated | `tests/test_battle.py::TestBattleEnd::test_battle_is_over_when_enemy_dies`; `TestBaselineTurnFlowScenarios::test_starting_a_turn_after_enemy_defeat_says_the_battle_is_over` | Existing + Added (exact message) |
| Player defeated during enemy action | `tests/test_battle.py::TestBattleEnd::test_winner_is_enemy_when_player_dies_to_enemy_attack`; `TestBaselineTurnFlowScenarios::test_player_defeated_during_enemy_action_at_four_hp` | Existing + Added (4 HP case) |
| Starting a turn twice | `tests/test_battle.py::TestBaselineTurnFlowScenarios::test_starting_a_turn_twice_message_is_exact` | Added (existing test matched only `already in progress`) |
| Playing outside the player phase | `tests/test_battle.py::TestBaselineTurnFlowScenarios::test_playing_before_any_turn_message_is_exact` | Added (existing test matched only `start_turn`) |
| Hand index out of range | `tests/test_battle.py::TestBaselineTurnFlowScenarios::test_hand_index_out_of_range_message_is_exact` | Added (existing test did not check the message) |
| Placeholder enemy attack | `tests/test_battle.py::TestBaselineTurnFlowScenarios::test_placeholder_attack_without_ai_is_four_damage` | Added (existing test used 7) |

## statuses (14)

| Scenario | Test | Status |
| --- | --- | --- |
| Bundled rules define all kinds | `tests/test_statuses.py::TestDefaultData::test_default_file_defines_poison_weak_and_shield` | Existing |
| Missing kind is rejected | `tests/test_statuses.py::TestParseStatusRules::test_every_status_kind_must_have_rules` | Existing |
| Poison stacks merge | `tests/test_models.py::test_unit_poison_merge_adds_stacks_and_takes_longer_duration` | Added (existing merge tests used other numbers) |
| Shorter reapplication keeps the longer duration | `tests/test_models.py::test_unit_shorter_reapplication_keeps_longer_duration` | Added |
| Poison ticks down over turns | `tests/test_battle_statuses.py::TestPoison::test_poison_from_venom_dart_ticks_at_end_of_turn` | Existing |
| Poison runs out | `tests/test_battle_statuses.py::TestBaselineStatusScenarios::test_poison_with_one_stack_and_two_duration_is_removed_after_one_tick` | Added |
| Two stacks halve damage | `tests/test_battle_statuses.py::TestBaselineStatusScenarios::test_two_weak_stacks_halve_an_attack_of_six` | Added (existing `test_weak_on_enemy_reduces_enemy_attack` used 8 damage) |
| Reduction is capped at 100 percent | `tests/test_battle_statuses.py::TestBaselineStatusScenarios::test_five_weak_stacks_cap_reduction_at_full_so_six_deals_nothing` | Added (existing test used 10 stacks, 8 damage) |
| Rounding down | `tests/test_battle_statuses.py::TestBaselineStatusScenarios::test_one_weak_stack_rounds_reduced_six_down_to_four` | Added (existing test was on the player side) |
| Shield absorbs part of an attack | `tests/test_battle_statuses.py::TestBaselineStatusScenarios::test_five_shield_absorbs_five_of_six_damage_and_is_removed` | Added (existing test used 4 shield, 6 damage) |
| Shield absorbs poison | `tests/test_battle_statuses.py::TestBaselineStatusScenarios::test_five_shield_absorbs_two_poison_and_keeps_hp` | Added (existing test used 4 poison) |
| Guard covers the enemy's attack and then expires | `tests/test_battle_statuses.py::TestBaselineStatusScenarios::test_guard_absorbs_enemy_attack_leaving_one_stack_then_expires` | Added (checks the 1 stack left before resolution) |
| Player statuses resolve before enemy statuses | `tests/test_battle_statuses.py::TestBaselineStatusScenarios::test_player_at_one_hp_dies_to_poison_before_enemy_poison_ticks` | Added (existing order test used weak and poison) |
| Status applied during a turn resolves in that turn | `tests/test_battle_statuses.py::TestPoison::test_poison_from_venom_dart_ticks_at_end_of_turn` | Existing |

## enemy-ai (15)

| Scenario | Test | Status |
| --- | --- | --- |
| Bundled enemies load | `tests/test_enemies.py::TestDefaultEnemies::test_bundled_file_exists_and_loads_two_enemies`; `TestBaselineEnemyScenarios::test_bundled_slime_has_max_hp_30_and_cultist_has_40` | Existing + Added (max HP) |
| Duplicate enemy name is rejected | `tests/test_enemies.py::TestBaselineEnemyScenarios::test_duplicate_enemy_name_message_is_exact` | Added (existing test matched only `duplicate`) |
| Slime alternates Tackle and Harden | `tests/test_battle_enemy_ai.py::TestEnemyIntentVisibility::test_cycle_intent_advances_after_each_enemy_action` | Existing |
| Same seed gives the same intent sequence | `tests/test_battle_enemy_ai.py::TestBaselineEnemyAIScenarios::test_cultist_seed_seven_gives_same_ten_intents_twice` | Added (existing test used 6 actions) |
| Weights set the selection frequency | `tests/test_enemies.py::TestBaselineEnemyScenarios::test_cultist_dark_strike_share_is_between_45_and_55_percent` | Added (existing test used 2000 draws, 9:1 weights) |
| Intent visible during the player's turn | `tests/test_battle_enemy_ai.py::TestBaselineEnemyAIScenarios::test_slime_intent_is_tackle_at_turn_start_before_player_acts` | Added |
| No intent without an AI | `tests/test_battle_enemy_ai.py::TestEnemyIntentVisibility::test_no_ai_means_no_intent_and_placeholder_attack` | Existing |
| Tackle damages the player | `tests/test_battle_enemy_ai.py::TestEnemyIntentEffects::test_attack_intent_damages_player` | Existing |
| Harden applies shield status to the enemy | `tests/test_battle_enemy_ai.py::TestBaselineEnemyAIScenarios::test_harden_gives_enemy_five_shield_with_duration_two_before_resolution` | Added (checks duration 2 before resolution) |
| Weak on the enemy reduces its attack | `tests/test_battle_enemy_ai.py::TestBaselineEnemyAIScenarios::test_enemy_with_two_weak_stacks_deals_tackle_of_four_as_two` | Added (existing test used 1 stack, 8 damage) |
| Weight in cycle mode is rejected | `tests/test_enemies.py::TestBaselineEnemyScenarios::test_weight_in_cycle_mode_message_is_exact` | Added (exact message) |
| Draw effect in an intent is rejected | `tests/test_enemies.py::TestBaselineEnemyScenarios::test_draw_effect_in_intent_message_is_exact` | Added (exact message) |
| Empty intent list is rejected | `tests/test_enemies.py::TestBaselineEnemyScenarios::test_empty_intent_list_message_is_exact` | Added (exact message) |
| Unknown pattern mode is rejected | `tests/test_enemies.py::TestBaselineEnemyScenarios::test_unknown_pattern_mode_message_is_exact` | Added (exact message) |
| New enemy from data alone | `tests/test_battle_enemy_ai.py::TestBaselineEnemyAIScenarios::test_rat_defined_only_in_data_bites_for_three` | Added (existing test used a 9-damage enemy) |

## Spec gaps

No spec contradicts itself or the code, so no test needed a gap comment.
