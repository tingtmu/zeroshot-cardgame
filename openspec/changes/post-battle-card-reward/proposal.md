# Proposal

## Why

A battle ends with a win or a loss and nothing else. The player has no way to grow their deck between battles, so every
battle is played with the same cards. A post-battle card reward gives the player a choice after a win: three cards are
offered and the player takes one into their deck. The offer must be seeded so that the same seed and pool always give
the same three cards, matching the engine's rule that all randomness is reproducible.

## What Changes

- Add a new `card-rewards` module (`src/cardgame/rewards.py`) with three parts:
  - `offer_card_reward(battle, pool, seed=None)` checks that the battle is over and won by the player, then draws
    exactly 3 distinct cards from `pool` with a fresh `random.Random(seed)`. When `seed` is omitted, the battle's own
    seed is used. The result is a `CardReward` holding the three offered cards in draw order.
  - `CardReward.pick(index)` adds the card at `index` (0, 1, or 2) to the winning player's deck and returns it. A reward
    can be picked once; a second pick is an error.
  - Rule violations reuse existing exception types: `BattleError` for a wrong battle state or a bad pick, and
    `ValueError` for a bad pool. No new exception class is added.
- The offer does not touch the battle's RNG, so a battle's hands, HP, and energy stay exactly as they were before the
  reward was offered.
- No card data, battle rules, or existing turn-flow behaviour change. A battle with no reward offered behaves exactly as
  before.
- No **BREAKING** changes.

## Capabilities

### New Capabilities
- `card-rewards`: the seeded 3-card offer after a player win, the pick that adds a card to the player's deck, and the
  rules that reject offers after a loss or before the battle ends.

### Modified Capabilities
- None. `Battle` and `turn-flow` are used read-only.

## Impact

- Affected code: a new `src/cardgame/rewards.py`, and re-exports in `src/cardgame/__init__.py`.
- Affected specs: a new `card-rewards` spec only.
- Tests: a new `tests/test_rewards.py`. Existing tests must still pass unchanged.
- Out of scope: rarity weights, excluding cards the player already owns, skipping the reward, persisting the deck across
  runs, and any UI.

## Assumptions

- The caller supplies the pool of eligible cards (for example, all cards from `load_default_cards()`). The engine does not
  decide eligibility, so the pool's order is part of the seeded result: the same pool in the same order gives the same offer.
- The picked card is appended to `player.deck`. The deck list on the `Unit` is the only persistent player state today, so the
  caller carries that `Unit` into the next battle. No run layer is added here.
- The reward uses its own generator, `random.Random(seed)`, and does not advance `battle.rng`.
- Offers are always exactly 3 cards, and the three must have distinct names. A pool with fewer than 3 distinct names, or with
  a repeated name, is rejected.
- Only the player receives a reward. A battle that the enemy wins, or that is still in progress, gives no offer.
- Strict OpenSpec validation is not a separate task. The graph's `openspec validate --all --strict` step runs it before merge (see `openspec/config.yaml`), so `tasks.md` carries no validation task.
