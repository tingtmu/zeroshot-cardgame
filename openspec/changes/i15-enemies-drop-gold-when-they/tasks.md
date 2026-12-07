# Tasks

## 1. Gold on units and enemy data

- [ ] 1.1 Add `gold` (default 0) and `gold_drop` (default 0) fields to `Unit` in `src/cardgame/models.py`, validated as non-negative ints, added as the last fields; add tests "Unit gold defaults to zero" and "Unit gold rejects negative values" in `tests/test_models.py`
- [ ] 1.2 Parse an optional `gold_drop` (int >= 0, default 0) in `src/cardgame/enemies.py`, store it on `EnemyDefinition.gold_drop`, and have `create_unit()` pass it to `Unit.gold_drop`; add tests "Missing gold drop defaults to zero" and "Negative gold drop is rejected" in `tests/test_enemies.py`
- [ ] 1.3 Set `gold_drop` to 10 for `Slime` and 15 for `Cultist` in `src/cardgame/data/enemies.json`; extend "Bundled enemies load" in `tests/test_enemies.py` to assert those drops; add tests "Bundled Slime carries its drop" and "Bundled Cultist carries its drop" in `tests/test_gold.py`

## 2. Crediting gold on defeat

- [ ] 2.1 In `Battle._deal_damage` in `src/cardgame/battle.py`, when the enemy's HP reaches 0, add its `gold_drop` to `player.gold` once and record the amount on a `gold_dropped` attribute; add tests "Card damage defeats the enemy", "Gold is credited only once", and "Enemy with no gold drop credits nothing" in `tests/test_gold.py`
- [ ] 2.2 Add tests "Poison defeats the enemy at status resolution" and "Player defeated by enemy attack" in `tests/test_gold.py`, and make them pass with the credit logic from 2.1 (a lost battle must leave `gold` at 0)

## 3. Full seeded battle drops gold

- [ ] 3.1 Add test "Full seeded battle against Slime drops gold" in `tests/test_battle_e2e.py`, asserting gold is exactly 10 and that a second run with seed 42 gives the same gold and player HP after each turn

## 4. Card removal

- [ ] 4.1 Create `src/cardgame/removal.py` with `REMOVAL_COST = 10`, the `CardRemoval` claim-once object, and `offer_card_removal(battle)` with the win gate; add tests "Battle still in progress", "Player defeated", and "Player wins" in `tests/test_removal.py`
- [ ] 4.2 Implement `CardRemoval.remove(index)` to spend `REMOVAL_COST` gold and delete and return `player.deck[index]`; add tests "Removing the middle card" and "Removal costs exactly the removal cost" in `tests/test_removal.py`
- [ ] 4.3 Make `remove` raise `BattleError` before any change for insufficient gold, a non-int index, or an index outside the deck; add tests "Not enough gold", "Index past the end of the deck", and "Non-int index" in `tests/test_removal.py`
- [ ] 4.4 Make a second call to `remove` raise `BattleError` with `removal already claimed`; add test "Second removal is rejected" in `tests/test_removal.py`
- [ ] 4.5 Add test "Seeded win pays for one removal" in `tests/test_battle_e2e.py`, playing the seed-42 Slime battle through `start_turn`, `play_card`, and `end_turn`, then offering and using a removal
- [ ] 4.6 Re-export `CardRemoval`, `offer_card_removal`, and `REMOVAL_COST` from `src/cardgame/__init__.py` with `__all__` entries; add test "cardgame exports resolve" in `tests/test_removal.py` that imports each name from `cardgame` and asserts it is the object in `cardgame.removal`

## 5. Documentation

- [ ] 5.1 Update `README.md`: document the optional `gold_drop` key in the Enemies section and add a short "Gold and card removal" section showing `offer_card_removal(battle).remove(index)` after a won battle with the 10-gold cost (no test; documentation only)

## 6. Verification

- [ ] 6.1 uv run pytest passes
