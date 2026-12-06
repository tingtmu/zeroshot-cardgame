# Spec Delta

## MODIFIED Requirements

### Requirement: Turn order
A turn SHALL proceed as: start the turn, draw cards, the player plays cards, the hand is discarded except for cards with the `retain` keyword, the enemy acts, then statuses resolve. The turn counter SHALL increase by 1 each time a turn starts.

#### Scenario: First turn starts
- **WHEN** a new battle is created and `start_turn()` is called
- **THEN** the turn counter is 1 and the battle is in the player phase

#### Scenario: Hand is discarded at end of turn
- **WHEN** the player ends a turn while holding 3 cards in hand, none of them with the `retain` keyword
- **THEN** the hand is empty and those 3 cards are in the discard pile

## ADDED Requirements

### Requirement: Exhaust removes a card for the rest of the battle
When the player plays a card with the `exhaust` keyword, the card SHALL move to the exhaust pile instead of the discard pile. Cards in the exhaust pile SHALL NOT be drawn or reshuffled for the rest of the battle.

#### Scenario: Exhausted card goes to the exhaust pile
- **WHEN** the player plays `Burn Out` (damage 3, keyword `exhaust`) from the hand
- **THEN** `Burn Out` is in the exhaust pile and not in the discard pile

#### Scenario: Exhausted card never returns
- **WHEN** a battle with `cards_per_turn` 3 and a 3-card deck `A` (exhaust), `B`, `C` has `A` played on turn 1 and the turn ended, and turn 2 starts
- **THEN** after turn 2 draws, the hand holds exactly `B` and `C`, the draw pile is empty, the discard pile is empty, and `A` is in the exhaust pile

### Requirement: Retain keeps a card in hand across turns
When a turn ends, a card with the `retain` keyword that is still in hand SHALL stay in hand and SHALL NOT be discarded. The next turn SHALL draw `cards_per_turn` cards in addition to the retained cards, so the hand can hold more than `cards_per_turn` cards.

#### Scenario: Retained card stays in hand at end of turn
- **WHEN** the player ends a turn holding `Retained X` (keyword `retain`) and 2 other cards that were not played
- **THEN** the hand holds only `Retained X`, and the 2 other cards are in the discard pile

#### Scenario: Next turn draws on top of the retained card
- **WHEN** a battle with `cards_per_turn` 3 ends a turn with `Retained X` in hand and turn 2 starts
- **THEN** the hand holds 4 cards: `Retained X` and 3 drawn cards
