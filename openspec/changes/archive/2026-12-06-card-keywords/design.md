# Design

## Context

Cards are immutable `Card(name, cost, effects)` values, parsed by `loader.py` and played by `Battle` in `battle.py`.
`Battle` keeps `draw_pile`, `hand`, and `discard_pile` lists, and `_draw` reshuffles the discard pile into the draw
pile when the draw pile is empty. See proposal.md for why. The specs this change modifies are
`specs/cards/spec.md` and `specs/turn-flow/spec.md` in this change folder.

## Goals / Non-Goals

**Goals:**
- Keywords are declared in card data and checked at load time, like effect types.
- Exhaust and retain behave as the delta specs say, and nothing else changes.

**Non-Goals:**
- No new bundled card uses a keyword. Tests use fixture cards.
- No keyword other than `exhaust` and `retain`. Adding one needs a code change, the same as adding an effect kind.

## Decisions

**Keywords are a code-defined enum, not free strings.** `Keyword(str, Enum)` in `models.py`, with values matching
the JSON. The loader rejects anything else, the same way it handles `EffectKind`. Alternative considered: free-form
strings with behavior looked up in data. Rejected, because behavior would then live in data files with no way to
check it, and the baseline's "engine uses only kinds defined in code" rule would stop holding.

**`Card.keywords` is a `frozenset[Keyword]`, default empty.** `Card` is frozen and hashable, so a set keeps it
immutable and makes repeats impossible at the model level. The loader still checks for repeats in the JSON list, so it
can report a clear error.

**Exhausted cards go to a new `exhaust_pile` list on `Battle`.** It is never read by `_draw` or by the reshuffle,
which only use `discard_pile`. This is the simplest way to meet "never returns" without any extra checks in `_draw`.
Alternative considered: keep exhausted cards in `discard_pile` and skip them during reshuffle. Rejected, because the
discard pile would then hold cards that can never be drawn, and the existing reshuffle scenario would need a new
condition.

**Retain is applied in `end_turn`.** The hand is split: cards with `retain` stay in `hand`, the rest go to
`discard_pile`. `start_turn` is unchanged, so it still draws `cards_per_turn` on top of what is in hand. This is what
the turn-flow delta specifies. Alternative considered: draw only up to `cards_per_turn` total. Rejected, because it
would also change the baseline draw scenarios; the proposal flags this as the decision to confirm.

## Risks / Trade-offs

- [Hand size grows beyond `cards_per_turn` with retained cards] → The scenario in `turn-flow` pins it down, so a later
  change can reverse it with a MODIFIED delta. Tests must cover a retained card in an otherwise full hand.
- [`Battle` gains a third pile that state-dependent tests must account for] → Existing tests only read hand and
  discard, so they are not affected. New tests check `exhaust_pile` explicitly.
