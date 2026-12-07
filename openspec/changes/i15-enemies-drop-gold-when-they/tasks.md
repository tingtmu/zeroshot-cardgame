# Tasks

## 1. Gold on units and enemy data

- [ ] 1.1 Add `gold` (default 0) and `gold_drop` (default 0) fields to `Unit` in `src/cardgame/models.py`, validated with `_require_int` (min 0), added as the last fields; add `test_unit_gold_defaults_to_zero` and `test_unit_gold_rejects_negative_values` in `tests/test_models.py`
- [ ] 1.2 In `src/cardgame/enemies.py`, add `gold_drop` to `_ENEMY_KEYS`, parse it (default 0), store it on `EnemyDefinition.gold_drop` validated with `_require_int`, and have `create_unit()` pass it to `Unit.gold_drop`; add `test_missing_gold_drop_defaults_to_zero` and `test_negative_gold_drop_is_rejected` in `tests/test_enemies.py`
- [ ] 1.3 Set `gold_drop` to 10 for `Slime` and 15 for `Cultist` in `src/cardgame/data/enemies.json`; extend `test_bundled_file_exists_and_loads_two_enemies` in `tests/test_enemies.py` to assert those drops; add `test_bundled_slime_carries_its_drop` and `test_bundled_cultist_carries_its_drop` in `tests/test_gold.py`

## 2. Crediting gold on defeat

- [ ] 2.1 In `Battle.__init__` set `gold_dropped = 0`; in `Battle._deal_damage` in `src/cardgame/battle.py`, record `was_alive = target.hp > 0` before the hit and, when `target is self.enemy`, `was_alive` holds and `target.hp == 0` after it, add `enemy.gold_drop` to `player.gold` and set `gold_dropped` to that amount; add `test_card_damage_defeat_credits_drop`, `test_gold_is_credited_only_once`, and `test_enemy_without_drop_credits_nothing` in `tests/test_gold.py`
- [ ] 2.2 Add `test_poison_defeat_credits_drop_at_status_resolution` and `test_lost_battle_drops_no_gold` in `tests/test_gold.py`; both must pass with the credit logic from 2.1, with no extra code path

## 3. Full seeded battle drops gold

- [ ] 3.1 Add `test_seeded_slime_battle_drops_gold` in `tests/test_battle_e2e.py`: seed 42, max HP 20, max energy 3, 40 `Strike` cards, the Slime with its AI, played through `start_turn`, `play_card`, and `end_turn`; assert the winner is the player, gold is exactly 10, `gold_dropped` is 10, and a second run gives the same gold and player HP after each turn

## 4. Card removal

- [ ] 4.1 Create `src/cardgame/removal.py` with `REMOVAL_COST = 25`, the `CardRemoval` claim-once dataclass (`battle`, `claimed`), and `offer_card_removal(battle)` with the same win gate and messages as `offer_card_reward`; add `test_removal_offer_rejects_battle_in_progress`, `test_removal_offer_rejects_enemy_win`, and `test_removal_offer_returned_after_player_win` in `tests/test_removal.py`
- [ ] 4.2 Implement `CardRemoval.remove(index)` to spend `REMOVAL_COST` gold, delete `player.deck[index]` with `del`, set `claimed`, and return the removed card; add `test_removal_deletes_middle_card` (25 gold, deck `Strike`, `Guard`, `Strike`, `remove(1)` returns `Guard` and leaves gold 0) and `test_removal_costs_exactly_the_removal_cost` (40 gold leaves 15) in `tests/test_removal.py`
- [ ] 4.3 In `remove`, raise `BattleError` before any change for insufficient gold (`not enough gold: need 25, have N`), a non-int or bool index (`deck index must be an int`), or an index outside the deck (`no card at deck index N`); add `test_removal_needs_enough_gold`, `test_removal_index_past_end_is_rejected`, and `test_removal_index_must_be_int` in `tests/test_removal.py`
- [ ] 4.4 Make a second call to `remove` raise `BattleError` with `removal already claimed` and change nothing; add `test_second_removal_is_rejected` (50 gold, 3 cards, two `remove(0)` calls leave 2 cards and 25 gold) in `tests/test_removal.py`
- [ ] 4.5 Add `test_seeded_win_pays_for_one_removal` in `tests/test_battle_e2e.py`: seed 42 Slime battle with max HP 20, max energy 3, starting gold 15 and 40 `Strike` cards, played through `start_turn`, `play_card`, and `end_turn`, then `offer_card_removal(battle).remove(0)`; assert gold is 25 before `remove`, the removed card is `Strike`, the deck holds 39 cards, gold is 0, and a second run matches
- [ ] 4.6 Re-export `CardRemoval`, `offer_card_removal`, and `REMOVAL_COST` from `src/cardgame/__init__.py` and add them to `__all__`; add `test_cardgame_exports_resolve` in `tests/test_removal.py`, which imports each name from `cardgame` and asserts it is the same object as in `cardgame.removal`

## 5. Documentation

- [ ] 5.1 Update `README.md`: document the optional `gold_drop` key in the Enemies section (bundled values Slime 10, Cultist 15), and add a short "Gold and card removal" section showing a won battle, `offer_card_removal(battle).remove(index)`, and the 25-gold cost (no test; documentation only)

## 6. Verification

- [ ] 6.1 uv run pytest passes
