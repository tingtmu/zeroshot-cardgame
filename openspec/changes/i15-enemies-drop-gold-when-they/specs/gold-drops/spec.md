# Spec Delta

## Purpose

Defines gold from enemies: each enemy drops a fixed amount of gold, set per enemy type in the enemy data, when it is defeated. The gold is credited once to the player's gold total, is never rolled, and is never awarded for a battle the player loses. Because no randomness is used, the same seed and actions always give the same gold.

## ADDED Requirements

### Requirement: Defeating an enemy credits its gold drop once
When an enemy's HP reaches 0 during a battle, for any reason (card damage, relic damage, or poison at status resolution), the battle SHALL add that enemy's `gold_drop` to the player's `gold` exactly once. The battle SHALL NOT use its generator to decide the amount.

#### Scenario: Card damage defeats the enemy
- **WHEN** the player has 0 gold and fights a `Slime` unit with HP 6 and `gold_drop` 10, and plays `Strike` (damage 6) against it
- **THEN** the enemy has 0 HP, the player's gold is 10, and the battle is over with the player as winner

#### Scenario: Poison defeats the enemy at status resolution
- **WHEN** the player has 0 gold and fights a `Cultist` unit with HP 2 and `gold_drop` 15 that has 2 stacks of poison (duration 2), and the player ends the turn with no cards played against a battle with no enemy AI
- **THEN** the enemy has 0 HP at status resolution, the player's gold is 15, and the battle is over with the player as winner

#### Scenario: Gold is credited only once
- **WHEN** a `Slime` unit with HP 6 and `gold_drop` 10 is defeated by `Strike`, and the battle is then asked for another action
- **THEN** the player's gold is 10, and the next action raises a battle error with the message `the battle is over`

#### Scenario: Enemy with no gold drop credits nothing
- **WHEN** the player with 0 gold defeats a unit created with no `gold_drop` (so its drop is 0) by playing `Strike`
- **THEN** the player's gold is 0

### Requirement: The enemy's drop comes from its data definition
A unit created from an `EnemyDefinition` SHALL carry that definition's `gold_drop`, so a battle built with `create_unit()` credits the bundled amount with no other setup.

#### Scenario: Bundled Slime carries its drop
- **WHEN** `load_default_enemies()["Slime"].create_unit()` is called
- **THEN** the unit's `gold_drop` is 10 and its `gold` is 0

#### Scenario: Bundled Cultist carries its drop
- **WHEN** `load_default_enemies()["Cultist"].create_unit()` is called
- **THEN** the unit's `gold_drop` is 15

### Requirement: A lost battle drops no gold
A battle the enemy wins SHALL NOT credit the player any gold, even when the enemy has a non-zero `gold_drop`.

#### Scenario: Player defeated by enemy attack
- **WHEN** the player has 4 HP, 0 gold, and fights a `Slime` unit with `gold_drop` 10 that has no AI, and the player ends the turn with no cards played (the enemy's placeholder attack deals 4)
- **THEN** the player is defeated, the winner is the enemy, and the player's gold is 0

### Requirement: Gold drops are reproducible in a full battle
A seeded battle played through the normal flow (`start_turn`, `play_card`, `end_turn`, until the battle is over) against the bundled `Slime` SHALL credit the gold drop in the same way on every run with the same seed and the same actions.

#### Scenario: Full seeded battle against Slime drops gold
- **WHEN** a battle is played with seed `42`: the player's deck is 40 copies of `Strike` (cost 1, damage 6), max energy 3, the enemy is `load_default_enemies()["Slime"]` with its AI, and each turn the player plays `Strike` while energy allows, then ends the turn unless the battle is over, until the battle is over
- **THEN** the battle ends with the player as winner, the player's gold is exactly 10, and a second run with seed `42` and the same actions ends with gold 10 and the same player HP after each turn
