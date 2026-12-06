# turn-flow Specification

## Purpose

Defines the turn order of a single battle between a player and an enemy: drawing, playing cards, the enemy's action, status resolution, the seeded shuffle, and when a battle ends.

## Requirements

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

### Requirement: Energy refills at the start of each turn
Calling `start_turn()` SHALL set the player's energy to its maximum. Playing a card SHALL spend energy equal to its cost, and a card whose cost exceeds the remaining energy SHALL NOT be played.

#### Scenario: Energy refills
- **WHEN** a player with max energy 3 and 0 energy left starts a new turn
- **THEN** the player's energy is 3

#### Scenario: Card too expensive
- **WHEN** the player has 1 energy left and tries to play a card costing 2
- **THEN** a battle error is raised with the message `costs 2 energy, only 1 left`

### Requirement: Draw pile and reshuffle
Each turn SHALL draw `cards_per_turn` cards (default 5) from the top of the draw pile. When the draw pile is empty, the discard pile SHALL be shuffled into the draw pile with the battle's seeded generator, and drawing SHALL continue. Drawing SHALL stop early only when both piles are empty.

#### Scenario: Discard pile is reshuffled into the draw pile
- **WHEN** a battle starts with a 7-card deck, turn 1 draws 5, the player plays 2 cards and ends the turn, and turn 2 starts
- **THEN** after turn 2 draws, the hand holds 5 cards, the draw pile holds 2 cards, and the discard pile is empty

#### Scenario: Small deck draws what exists
- **WHEN** a battle starts with a 3-card deck and `cards_per_turn` is 5
- **THEN** the hand holds 3 cards and the draw pile is empty

### Requirement: Seeded battles are reproducible
All randomness in a battle SHALL come from a generator seeded with the battle's seed. Two battles created with the same seed and given the same sequence of actions SHALL produce the same hands, HP, and energy at every step.

#### Scenario: Same seed and actions give the same battle
- **WHEN** two battles with seed `42` and the same deck and enemy are each given the same actions for 3 turns
- **THEN** the hand contents, player HP, and enemy HP are identical at the end of each turn in both battles

### Requirement: Battle ends when a unit reaches 0 HP
A battle SHALL be over when the player or the enemy has 0 HP. The winner SHALL be the surviving unit. Calling any turn action after the battle is over SHALL raise a battle error.

#### Scenario: Enemy defeated
- **WHEN** the enemy has 6 HP and the player plays `Strike` (damage 6)
- **THEN** the battle is over, the winner is the player, and calling `start_turn()` raises a battle error with the message `the battle is over`

#### Scenario: Player defeated during enemy action
- **WHEN** the player has 4 HP and the enemy without an AI attacks
- **THEN** the battle is over and the winner is the enemy

### Requirement: Invalid actions raise battle errors
The engine SHALL raise a battle error when `start_turn()` is called while a turn is in progress, when `play_card()` is called outside the player phase, and when the hand index is out of range.

#### Scenario: Starting a turn twice
- **WHEN** `start_turn()` is called twice without ending the turn
- **THEN** the second call raises a battle error with the message `a turn is already in progress`

#### Scenario: Playing outside the player phase
- **WHEN** `play_card(0)` is called before any turn has started
- **THEN** a battle error is raised with the message `no player turn is in progress`

#### Scenario: Hand index out of range
- **WHEN** the hand holds 2 cards and `play_card(2)` is called
- **THEN** a battle error is raised with the message `no card at hand index 2`

### Requirement: Placeholder enemy attack without an AI
When a battle has no enemy AI, the enemy SHALL attack the player for 4 damage at the end of the player's turn, after its outgoing-damage modifiers are applied.

#### Scenario: Default placeholder attack
- **WHEN** a battle with no enemy AI ends the player's turn and the enemy has no statuses
- **THEN** the player loses 4 HP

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
