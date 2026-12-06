# relics Specification

## Purpose

Defines relics: passive items that the player holds for one battle and that apply effects at fixed trigger points (battle start, turn start, turn end), so that the battle's rules can change without playing a card.

## Requirements

### Requirement: Relics are defined by data
The engine SHALL load relics from a JSON file whose top level is an object with a `relics` list. Each relic has a non-empty `name` and a `triggers` list. Each trigger has a `when` value of `battle_start`, `turn_start`, or `turn_end`, and an `effects` list that uses the same effect format as cards. Unknown keys, unknown `when` values, and duplicate relic names SHALL be rejected at load time.

#### Scenario: Relic with a turn-end trigger loads
- **WHEN** a relic file contains `{"name": "Iron Ring", "triggers": [{"when": "turn_end", "effects": [{"type": "shield", "amount": 2}]}]}`
- **THEN** loading succeeds and the relic has one trigger whose `when` is `turn_end`

#### Scenario: Unknown trigger is rejected
- **WHEN** a relic trigger has `when` set to `on_death`
- **THEN** loading raises a relic data error containing `unknown trigger`

#### Scenario: Duplicate relic name is rejected
- **WHEN** a relic file contains two relics named `Iron Ring`
- **THEN** loading raises a relic data error containing `duplicate relic name`

### Requirement: Relic effects resolve through the card effect system
A relic trigger's effects SHALL resolve through the same code path as card effects, with the player as the acting unit. Damage defaults to the enemy, and shield defaults to the player.

#### Scenario: Battle start shield goes to the player
- **WHEN** a battle is created with a relic whose `battle_start` trigger applies `shield` of 3
- **THEN** the player has 3 shield stacks before the first turn starts

### Requirement: Battle start triggers fire once, at creation
A relic's `battle_start` trigger SHALL resolve once when the battle is created, before the first turn starts. Each relic SHALL apply at most once per battle, even if the same relic is listed twice when the battle is created.

#### Scenario: Duplicate relic applies once
- **WHEN** a battle is created with `Iron Ring` listed twice, and its `battle_start` trigger applies shield of 3
- **THEN** the player has 3 shield stacks, not 6

#### Scenario: Battle start does not refire on a new turn
- **WHEN** a battle's `battle_start` trigger applies `apply_status` shield with stacks 3 and duration 5, the first turn ends, and the second turn starts
- **THEN** the player has shield with 3 stacks and duration 4, not 6 stacks

### Requirement: Turn start triggers fire after the draw
A relic's `turn_start` trigger SHALL resolve after cards are drawn at the start of each turn, so the hand includes the drawn cards when the trigger runs.

#### Scenario: Turn start draw adds a card
- **WHEN** a battle with `cards_per_turn` 2 and a 5-card deck holds a relic whose `turn_start` trigger draws 1 card, and the first turn starts
- **THEN** the hand holds 3 cards

### Requirement: Relics belong to one battle
Relics SHALL be held by the battle they are passed to, and SHALL NOT carry over to later battles. A battle created without relics SHALL have no relic effects.

#### Scenario: New battle has no relic effects
- **WHEN** a battle is created with no relics and its first turn starts
- **THEN** the player has no shield and the hand holds only drawn cards

### Requirement: Turn end triggers fire after the discard
A relic's `turn_end` trigger SHALL resolve after the hand is discarded and before the enemy acts. A `draw` effect in a `turn_end` trigger SHALL put cards into the hand after the discard, and the next turn's draw SHALL add to them.

#### Scenario: Turn end draw survives into the next turn
- **WHEN** a battle with `cards_per_turn` 2 holds a relic whose `turn_end` trigger draws 1 card, the player ends the turn with 2 cards in hand, and turn 2 starts
- **THEN** the hand holds 3 cards after turn 2 draws: the card drawn at `turn_end` and 2 drawn at `turn_start`
