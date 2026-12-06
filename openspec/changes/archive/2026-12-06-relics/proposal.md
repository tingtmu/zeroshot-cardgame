# Proposal

## Why

Cards and enemies are data-driven, but nothing changes the rules of a battle for the player except the cards in hand.
Passive items (relics) add a second kind of rule: effects that fire at fixed points in a battle without being played.
This is the first change that touches the turn loop itself rather than one card or one status, so it is the main test
of whether the baseline turn-flow spec can be extended with new trigger points without breaking existing scenarios.

## What Changes

- Add relics as data in a new `relics.json`. Each relic has a name and one or more triggers. A trigger names a point
  in the battle (`battle_start`, `turn_start`, or `turn_end`) and a list of ordinary effects, using the same effect
  format as cards.
- The player may hold a list of relics for a battle. Each relic applies at most once per battle, even if listed twice.
- `battle_start` fires once, when the battle is created, before the first turn starts.
- `turn_start` fires at the start of each turn, after the draw.
- `turn_end` fires after the hand is discarded, before the enemy acts.
- Relic effects resolve through the same effect code as cards, so the same targeting defaults apply.
- Relics do not persist between battles. There is no run or meta-progression.
- No **BREAKING** changes. A battle with no relics behaves exactly as before.

## Capabilities

### New Capabilities
- `relics`: relic definitions loaded from data; the trigger points; how a relic's effects resolve; how a battle holds
  its relics.

### Modified Capabilities
- `turn-flow`: "Turn order" gains three trigger points, and a battle with no relics keeps the existing order.

## Impact

- Affected code: `src/cardgame/loader.py` (relic parsing, reusing `parse_effect`), a new `src/cardgame/relics.py`,
  `src/cardgame/battle.py` (accept relics; fire triggers in `__init__`, `start_turn`, `end_turn`).
- Affected specs: the new `relics` spec, and a delta to `turn-flow`.
- Tests: unit tests for each relic scenario. Existing tests must still pass unchanged.
- Assumptions to confirm:
  - Relics are player-only; enemies have none.
  - A `turn_end` relic that deals damage can kill the enemy before the enemy acts, so the battle ends there.
  - Relics are passed to `Battle` by the caller; no default relic list is loaded.
