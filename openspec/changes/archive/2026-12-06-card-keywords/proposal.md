# Proposal

## Why

The baseline specs describe cards as a cost and a list of effects, with no way to change what happens to a card
after it is played or at the end of a turn. Card design needs two such rules: a card that leaves the battle once it
is played (`exhaust`), and a card that stays in hand across turns (`retain`). This is the first change written as a
delta against the baseline, so it also tests whether the baseline's requirements can be modified cleanly.

The reshuffle from the discard pile into the draw pile is already specified in `turn-flow` ("Draw pile and reshuffle")
and implemented in `battle.py`. This change does not add it again. It only states how exhausted cards are kept out
of the reshuffle.

## What Changes

- Cards may declare an optional `keywords` list in the card data. The engine knows two keywords: `exhaust` and
  `retain`. An unknown keyword is rejected at load time.
- An `exhaust` card, when played, goes to an exhaust pile for the rest of the battle instead of the discard pile.
  Exhausted cards never return to the draw pile.
- A `retain` card that is still in hand at end of turn stays in hand instead of being discarded. The next turn still
  draws `cards_per_turn` cards on top of it.
- No bundled card uses a keyword yet. Tests use fixture data.
- No **BREAKING** changes. A card without `keywords` behaves exactly as before.

## Capabilities

### New Capabilities
- None.

### Modified Capabilities
- `cards`: the card data format gains the optional `keywords` key. Its "unknown key" rule and its definition
  requirement change to match.
- `turn-flow`: end-of-turn discard keeps retained cards in hand, and played exhaust cards go to an exhaust pile that
  is excluded from the draw and reshuffle cycle.

## Impact

- Affected code: `src/cardgame/loader.py` (keyword parsing), `src/cardgame/models.py` (`Card` gains keywords),
  `src/cardgame/battle.py` (play, end-of-turn, and exhaust pile handling).
- Affected specs: `openspec/specs/cards/spec.md`, `openspec/specs/turn-flow/spec.md`, via this change's delta specs only.
- Tests: new unit tests for each scenario. Existing tests must still pass unchanged.
- No dependency, API, or data file changes.
- Assumption to confirm: retained cards count toward the hand size, so the hand can exceed `cards_per_turn`.
