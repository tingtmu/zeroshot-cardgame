## ADDED Requirements

### Requirement: Brute applies vulnerable to the player through its intents
The bundled enemy data SHALL include `Brute` with max HP 30, gold drop 12, and a `cycle` pattern of two intents in this order: `Slam` (damage 5) and `Bellow` (an `apply_status` effect with status `vulnerable`, stacks 1, duration 2, targeting the opponent by default). `Brute` SHALL be usable in a battle through the normal battle flow.

#### Scenario: Bundled Brute loads with its cycle
- **WHEN** the default enemy data file is loaded
- **THEN** `Brute` has max HP 30, gold drop 12, and a cycle pattern whose intents are `Slam` (damage 5) and `Bellow` (apply vulnerable, stacks 1, duration 2)

#### Scenario: Bellow gives the player vulnerable
- **WHEN** `Brute` performs `Bellow` against a player with no statuses
- **THEN** the player has vulnerable with 1 stack and duration 2 after that enemy action

#### Scenario: Slam hits harder while the player is vulnerable
- **WHEN** the player has vulnerable with 1 stack and duration 2 and `Brute` performs `Slam` (damage 5)
- **THEN** the player loses 7 HP
