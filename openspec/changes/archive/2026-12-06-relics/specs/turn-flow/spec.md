# Spec Delta

## MODIFIED Requirements

### Requirement: Turn order
A turn SHALL proceed as: start the turn, draw cards, the player plays cards, the hand is discarded except for cards with the `retain` keyword, relic `turn_end` triggers resolve, the enemy acts, then statuses resolve. Relic `turn_start` triggers resolve immediately after the draw in the start-turn step. The turn counter SHALL increase by 1 each time a turn starts. A battle with no relics SHALL follow the same order with the relic steps empty.

#### Scenario: First turn starts
- **WHEN** a new battle is created and `start_turn()` is called
- **THEN** the turn counter is 1 and the battle is in the player phase

#### Scenario: Hand is discarded at end of turn
- **WHEN** the player ends a turn while holding 3 cards in hand, none of them with the `retain` keyword
- **THEN** the hand is empty and those 3 cards are in the discard pile

#### Scenario: Turn end relic resolves before the enemy acts
- **WHEN** the player holds a relic with a `turn_end` trigger that deals 2 damage to the enemy, and the player ends the turn
- **THEN** the enemy has lost 2 HP before its intent is carried out
