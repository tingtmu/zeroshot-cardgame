# Design

## Context

The engine keeps persistent player state on `Unit` (the deck), and a `Battle` takes the player and enemy `Unit`s. Enemies
are built from `EnemyDefinition.create_unit()`. Card rewards already use a "claim once" object (`CardReward`) that checks the
battle is won by the player. Gold touches enemy data, the battle's damage path, and a new post-battle step, so this design
decides where each piece lives.

## Goals / Non-Goals

**Goals**
- Gold comes from enemy data and is credited exactly once when the enemy is defeated.
- Gold is deterministic: no RNG is drawn for gold, so `battle.rng` and the battle's hands are unaffected.
- Card removal follows the same shape as `CardReward`, so the two post-battle steps read alike.

**Non-Goals**
- Random gold rolls, shops, multiple removals, or any UI.

## Decisions

1. **Gold amount lives on the enemy definition.** `gold_drop` is an optional key in `enemies.json`, parsed in
   `enemies._parse_enemy` into `EnemyDefinition.gold_drop` (validated as an int >= 0 by `_require_int`). `create_unit()`
   copies it onto the unit as `Unit.gold_drop`. Keeping the value on the unit means `Battle` needs no extra constructor
   argument, so a battle built the normal way (`definition.create_unit()`) gets gold automatically.

2. **Gold is credited in `Battle._deal_damage`.** Every HP loss goes through `_deal_damage`, including poison at status
   resolution, so one hook covers card damage, relic damage and poison. After `target.hp` is reduced, if the target is
   `self.enemy` and is no longer alive, `player.gold += enemy.gold_drop` runs once. A `gold_dropped` attribute on `Battle`
   records the amount credited and guards against a second credit. Battle is over once the enemy dies, so no later damage
   reaches this path, but the guard keeps the rule explicit.

3. **`Unit` gains `gold` and `gold_drop`.** Both are non-negative ints defaulting to 0, added as the last fields so existing
   positional and keyword construction still works. `gold` is the player's wallet and persists with the deck.

4. **Removal is a claim-once object in `removal.py`.** `offer_card_removal(battle)` applies the same win gate as
   `offer_card_reward` (raises `BattleError` before the battle ends or after a loss). `CardRemoval.remove(index)` checks, in
   order: not already claimed, `index` is an int in range for `player.deck`, `player.gold >= REMOVAL_COST`. Only then does it
   deduct gold and delete the card. Checks run before any mutation, so a failed call changes nothing.

5. **Errors.** `BattleError` for state and index problems, as in `rewards.py`. No new exception type.

## Risks / Trade-offs

- A `Unit` now carries `gold_drop` even for the player (always 0). Accepted: a single `Unit` type is what the engine uses,
  and a separate enemy-unit type would be a larger change than this feature needs.
- Crediting on HP reaching 0 inside `_deal_damage` depends on `_deal_damage` being the only HP writer. Verified by reading
  `battle.py`: HP changes only there.
