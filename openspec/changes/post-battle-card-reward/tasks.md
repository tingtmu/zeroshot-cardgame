# Tasks

## 1. Offer

- [ ] 1.1 Add `src/cardgame/rewards.py` with `CardReward` (fields `choices` and a claimed flag) and `offer_card_reward(battle, pool, seed=None)`: check the battle is over and won by the player, validate the pool (at least 3 distinct names), and draw 3 with `random.Random(seed)` using the battle seed when `seed` is None; add tests "Seed 42 offers a fixed three cards", "Seed 7 offers a different fixed three cards", "Omitted seed uses the battle seed", "Pool with two cards is rejected", and "Duplicate name in pool is rejected" in `tests/test_rewards.py`; `uv run pytest passes`
- [ ] 1.2 Add tests "Battle still in progress", "Player defeated", and "Player wins" in `tests/test_rewards.py` and make the win checks in `offer_card_reward` pass them; `uv run pytest passes`

## 2. Pick

- [ ] 2.1 Implement `CardReward.pick(index)` to append the chosen card to `battle.player.deck`, return it, and raise `BattleError` for an out-of-range index or a second pick; add tests "Picking the second choice", "Index out of range", and "Second pick is rejected" in `tests/test_rewards.py`; `uv run pytest passes`

## 3. Isolation

- [ ] 3.1 Confirm `offer_card_reward` uses only its own generator and never touches `battle.rng`, the draw pile, the hand, or the discard pile; add test "Battle RNG state is unchanged by an offer" in `tests/test_rewards.py`; `uv run pytest passes`

## 4. Exports and validation

- [ ] 4.1 Re-export `CardReward`, `offer_card_reward` from `src/cardgame/__init__.py` and add `__all__` entries; add test "cardgame exports resolve" in `tests/test_rewards.py` that imports both names from `cardgame` and asserts each resolves to the object in `cardgame.rewards`; the existing test files in `tests/` are not edited, and the full run confirms they pass unchanged; `uv run pytest passes`
