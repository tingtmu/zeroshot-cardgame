# Proposal

## Why

A won battle currently gives the player nothing that persists except a card offer. Enemies have no economy, so the player
cannot shape their deck with anything they earned. This change adds gold: each enemy drops a fixed amount of gold when it is
defeated, the amount is set per enemy type in the enemy JSON, and after a win the player can spend gold to remove one card
from their deck. Gold is deterministic, so a seeded battle always yields the same gold.

## What Changes

- Enemy data gains an optional integer `gold_drop` (default 0, must be >= 0). `Slime` drops 10 and `Cultist` drops 15 in
  `src/cardgame/data/enemies.json`. `EnemyDefinition` carries `gold_drop` and passes it to `create_unit()`.
- `Unit` gains two integer fields, both default 0 and validated as non-negative ints:
  - `gold`: the gold a player holds. It persists across battles because the deck already does.
  - `gold_drop`: the gold this unit yields when it is defeated. Only enemy units set it.
- `Battle` credits the player's `gold` with the enemy's `gold_drop` at the moment the enemy's HP first reaches 0. This covers
  damage from cards, relics and poison at status resolution. The credit happens once per battle. A battle the player loses
  credits nothing.
- A new `src/cardgame/removal.py` adds the post-battle card removal:
  - `REMOVAL_COST = 25` gold.
  - `offer_card_removal(battle)` checks that the battle is over and won by the player (same rules as `offer_card_reward`),
    and returns a `CardRemoval`.
  - `CardRemoval.remove(index)` spends `REMOVAL_COST` gold and removes `player.deck[index]`, returning the removed card.
    It can be used once. Errors reuse `BattleError` (wrong state, bad index, not enough gold, second use).
- `cardgame/__init__.py` re-exports `CardRemoval`, `offer_card_removal` and `REMOVAL_COST`.
- README gains a short section on gold drops and card removal.
- No **BREAKING** changes. Existing enemy files without `gold_drop` load as before, and the existing turn flow, rewards
  and RNG consumption are unchanged. Gold never draws from `battle.rng`.

## Capabilities

### New Capabilities
- `gold-drops`: enemies drop gold on defeat, the amount comes from enemy data, the credit happens once, and a loss drops nothing.
- `card-removal`: after a player win, spending 25 gold to remove one card from the deck, once per battle.

### Modified Capabilities
- `enemy-ai`: the enemy data format gains the optional `gold_drop` key.

## Impact

- Affected code: `src/cardgame/enemies.py`, `src/cardgame/models.py`, `src/cardgame/battle.py`, a new
  `src/cardgame/removal.py`, `src/cardgame/__init__.py`, and `src/cardgame/data/enemies.json`.
- Affected specs: new `gold-drops` and `card-removal` specs; `enemy-ai` modified.
- Tests: new `tests/test_gold.py` and `tests/test_removal.py`, additions to `tests/test_enemies.py`, `tests/test_models.py`
  and `tests/test_battle_e2e.py`. Existing tests must pass unchanged.
- Out of scope: rarity-based or randomly rolled gold, gold from non-enemy sources, shops, multiple removals per battle,
  restrictions on emptying the deck, persisting gold across separate processes, starting gold for a new run, and any UI.

## Assumptions

- Gold is a fixed amount per enemy type, not a random roll. Each enemy's `gold_drop` is the whole reward, so no RNG is used
  and `battle.rng` is never advanced by gold. This is the simplest way to keep gold reproducible.
- "Based on its type" means the enemy's definition in `enemies.json`. Two enemies with the same name cannot exist, so one
  name maps to one drop.
- The removal cost is 25 gold, a constant in `removal.py`, not data. The reviewer set this price. One Slime kill (10) does
  not pay for a removal; a Slime plus a Cultist (10 + 15 = 25) pays for exactly one.
- The engine has no starting gold, so a new player holds 0 gold. The seeded full-battle removal test sets the starting
  wallet to 15 so that 15 + the Slime drop of 10 equals the 25-gold cost. This is a test setup, not a rule of the engine.
- Card removal is offered only after a player win, using the same gate as the card reward. A loss ends the run with no
  removal. "After a battle" is read as "after a won battle".
- A player may remove one card per battle. Removing the last card in the deck is allowed; the spec does not forbid it.
- Gold is held on the player `Unit` because the deck already lives there and persists across battles. No run layer is added.
- The enemy's gold is credited when its HP reaches 0, so it is available even if the battle ends in the same turn.
- The full-battle scenarios use a player with max HP 20 and a deck of 40 `Strike` cards. This was checked by running the
  engine: a seeded Slime fight is won in 2 turns with the player at 16 HP, so the player survives the Slime's Tackle.
