# enemy-ai Specification

## Purpose

Defines enemies as data: their stats, their intent patterns in `cycle` or `weighted` mode, how the next intent is chosen and shown to the player, and the rules a data file must meet so the engine can run any enemy without code changes.

## Requirements

### Requirement: Enemies are defined in data
The engine SHALL load enemies from a JSON file whose top level is an object with an `enemies` list. Each enemy has a non-empty `name`, an integer `max_hp` of at least 1, an optional integer `max_energy` (default 0), an optional integer `gold_drop` of at least 0 (default 0), and a `pattern`. Enemies SHALL be keyed by name, and duplicate names SHALL be rejected.

#### Scenario: Bundled enemies load
- **WHEN** the default enemy data file is loaded
- **THEN** the result contains `Slime` with max HP 30 and gold drop 10, and `Cultist` with max HP 40 and gold drop 15

#### Scenario: Duplicate enemy name is rejected
- **WHEN** an enemy file contains two enemies named `Slime`
- **THEN** loading raises an enemy data error containing `duplicate enemy name`

#### Scenario: Missing gold drop defaults to zero
- **WHEN** an enemy file contains an enemy `Dummy` with max HP 10, a valid pattern, and no `gold_drop` key
- **THEN** loading succeeds and the enemy's gold drop is 0

#### Scenario: Negative gold drop is rejected
- **WHEN** an enemy file contains an enemy `Dummy` with `gold_drop` set to -1
- **THEN** loading raises an enemy data error containing `gold_drop must be >= 0`

### Requirement: Cycle pattern repeats intents in order
In `cycle` mode the enemy SHALL choose its intents in the order listed and wrap back to the first after the last. The first intent SHALL be chosen when the battle starts.

#### Scenario: Slime alternates Tackle and Harden
- **WHEN** a battle with `Slime` starts and the player ends turns twice
- **THEN** the intent shown at the start is `Tackle`, the intent shown after the first enemy action is `Harden`, and the intent shown after the second is `Tackle`

### Requirement: Weighted pattern chooses intents from the seeded generator
In `weighted` mode the enemy SHALL choose each intent at random with probability proportional to its `weight` (default 1), using the battle's seeded generator. Intents SHALL be chosen only from the listed intents.

#### Scenario: Same seed gives the same intent sequence
- **WHEN** two battles with `Cultist` and seed `7` are run for 10 enemy actions each
- **THEN** both battles show the same sequence of 10 intent names

#### Scenario: Weights set the selection frequency
- **WHEN** 3000 intents are drawn from `Cultist` with seed `1`, where `Dark Strike` has weight 2 and the other two have weight 1 each
- **THEN** `Dark Strike` is chosen between 45 and 55 percent of the time

### Requirement: The next intent is visible before the player acts
The enemy's next intent SHALL be chosen when the battle starts and again after each enemy action, and SHALL be exposed through the battle's `enemy_intent`. A battle without an enemy AI SHALL expose no intent.

#### Scenario: Intent visible during the player's turn
- **WHEN** a battle with `Slime` starts and the player's turn begins
- **THEN** `enemy_intent` is `Tackle`, and the player has not yet acted

#### Scenario: No intent without an AI
- **WHEN** a battle is created with no enemy AI
- **THEN** `enemy_intent` is None

### Requirement: Intents use the card effect system
An enemy intent SHALL resolve its effects the same way card effects resolve, with the enemy as the acting unit. Damage SHALL reach the player unless the effect targets `self`, and the enemy's own weak status SHALL reduce its damage.

#### Scenario: Tackle damages the player
- **WHEN** the enemy performs `Tackle` (damage 4) and the player has no shield
- **THEN** the player loses 4 HP

#### Scenario: Harden applies shield status to the enemy
- **WHEN** the enemy performs `Harden` (apply shield, stacks 5, duration 2, target self)
- **THEN** the enemy has shield with 5 stacks and duration 2 at that point, and after that turn's status resolution the duration is 1

#### Scenario: Weak on the enemy reduces its attack
- **WHEN** the enemy with 2 stacks of weak performs `Tackle` (damage 4)
- **THEN** the player loses 2 HP

### Requirement: Intent data is validated
An intent SHALL have a non-empty `name`, may have an integer `weight` of at least 1 only in `weighted` mode, and SHALL NOT use a `draw` effect. A pattern SHALL have a `mode` of `cycle` or `weighted` and at least one intent.

#### Scenario: Weight in cycle mode is rejected
- **WHEN** a `cycle` pattern has an intent with `weight` set to 2
- **THEN** loading raises an enemy data error containing `'weight' is only allowed in weighted mode`

#### Scenario: Draw effect in an intent is rejected
- **WHEN** an intent contains a `draw` effect
- **THEN** loading raises an enemy data error containing `must not use a draw effect`

#### Scenario: Empty intent list is rejected
- **WHEN** a pattern has `intents` set to an empty list
- **THEN** loading raises an enemy data error containing `'intents' must be a non-empty list`

#### Scenario: Unknown pattern mode is rejected
- **WHEN** a pattern has `mode` set to `random`
- **THEN** loading raises an enemy data error containing `unknown pattern mode`

### Requirement: New enemies need only a data entry
Adding an enemy to the enemy data file SHALL make it usable in a battle without any change to engine source code.

#### Scenario: New enemy from data alone
- **WHEN** an enemy named `Rat` with max HP 12 and a cycle pattern containing one `Bite` intent (damage 3) is added to an enemy data file and loaded
- **THEN** a battle with `Rat` can start, and the player loses 3 HP when `Rat` performs `Bite`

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
