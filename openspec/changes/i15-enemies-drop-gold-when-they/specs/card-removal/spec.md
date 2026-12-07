# Spec Delta

## Purpose

Defines the post-battle card removal: after a battle the player has won, the player may spend a fixed amount of gold to remove one card from their deck. One removal is allowed per battle, and a removal that cannot be paid for or points at no card changes nothing.

## ADDED Requirements

### Requirement: Removal is offered only after a player win
`offer_card_removal(battle)` SHALL return a `CardRemoval` only when the battle is over and the player is the winner. It SHALL raise a `BattleError` with the message `the battle is not over` when the battle is still in progress, and a `BattleError` with the message `the player did not win this battle` when the enemy won.

#### Scenario: Battle still in progress
- **WHEN** the removal is offered for a battle where the player has 40 HP and the enemy has 30 HP
- **THEN** a `BattleError` is raised with the message `the battle is not over`

#### Scenario: Player defeated
- **WHEN** the removal is offered for a battle where the player has 0 HP and the enemy has 12 HP
- **THEN** a `BattleError` is raised with the message `the player did not win this battle`

#### Scenario: Player wins
- **WHEN** the removal is offered for a battle where the enemy has 0 HP and the player has 25 HP
- **THEN** a `CardRemoval` is returned and its `claimed` flag is False

### Requirement: Removal spends 10 gold and deletes the chosen card
`CardRemoval.remove(index)` SHALL spend `REMOVAL_COST` (10) gold from the player's `gold`, remove the card at `index` from the player's `deck`, and return that card. The deck SHALL shrink by exactly one card. `index` is a 0-based position in `player.deck`.

#### Scenario: Removing the middle card
- **WHEN** the player has 10 gold and a deck of `Strike`, `Guard`, `Strike` (in that order), and `remove(1)` is called after a win
- **THEN** `remove` returns `Guard`, the deck is `Strike`, `Strike`, and the player's gold is 0

#### Scenario: Removal costs exactly the removal cost
- **WHEN** the player has 25 gold and removes one card after a win
- **THEN** the player's gold is 15

### Requirement: Removal needs enough gold and a valid index
`CardRemoval.remove` SHALL raise a `BattleError` and change nothing when the player's gold is less than 10, when `index` is not an int, or when `index` is outside the deck.

#### Scenario: Not enough gold
- **WHEN** the player has 9 gold and calls `remove(0)` on a deck of 3 cards after a win
- **THEN** a `BattleError` is raised with the message `not enough gold: need 10, have 9`, and the deck still holds 3 cards and the gold is still 9

#### Scenario: Index past the end of the deck
- **WHEN** the player has 10 gold, a deck of 3 cards, and calls `remove(3)`
- **THEN** a `BattleError` is raised with the message `no card at deck index 3`, and the gold is still 10

#### Scenario: Non-int index
- **WHEN** the player calls `remove(True)`
- **THEN** a `BattleError` is raised with the message `deck index must be an int`

### Requirement: One removal per battle
A `CardRemoval` SHALL accept one successful removal. A second call to `remove` SHALL raise a `BattleError` with the message `removal already claimed` and SHALL change nothing.

#### Scenario: Second removal is rejected
- **WHEN** the player has 20 gold and a deck of 3 cards, calls `remove(0)` and then `remove(0)` again after a win
- **THEN** the second call raises a `BattleError` with the message `removal already claimed`, the deck holds 2 cards, and the gold is 10

### Requirement: Full battle reaches a card removal
A seeded battle played through the normal flow, won by the player, SHALL allow one removal after the drop from the defeated enemy is credited. The outcome SHALL be identical on every run with the same seed and actions.

#### Scenario: Seeded win pays for one removal
- **WHEN** a battle is played with seed `42` against the bundled `Slime`: the player's deck is 40 copies of `Strike` (cost 1, damage 6), max energy 3, and each turn the player plays `Strike` while energy allows, then ends the turn unless the battle is over, until the battle is over; then `offer_card_removal(battle)` is called and `remove(0)` is called
- **THEN** the player wins, the removed card is `Strike`, the deck holds 39 cards, the player's gold is 0, and a second run with seed `42` and the same actions gives the same deck length and gold after removal
