# gold-drops Specification

## Purpose

Defines gold from enemies: each enemy drops a fixed amount of gold, set per enemy type in the enemy data, when it is defeated. The gold is credited once to the player's gold total, is never rolled, and is never awarded for a battle the player loses. Because no randomness is used, the same seed and actions always give the same gold.

## Requirements

### Requirement: Defeating an enemy credits its gold drop once
When an enemy's HP goes from above 0 to 0 during a battle, for any reason (card damage, relic damage, or poison at status resolution), the battle SHALL add that enemy's `gold_drop` to the player's `gold` exactly once and record the amount in `gold_dropped`. An enemy already at 0 HP SHALL NOT be credited again. The battle SHALL NOT use its generator to decide the amount.

#### Scenario: Card damage defeats the enemy
- **WHEN** a player with max HP 20 and max energy 3, holding 0 gold and a deck of five `Strike` cards, starts a turn, and fights a Slime unit whose HP is set to 6 and whose `gold_drop` is 10, and then calls `play_card(0)` to play `Strike` (damage 6)
- **THEN** the enemy has 0 HP, the player's gold is 10, `gold_dropped` is 10, and the battle is over with the player as winner

#### Scenario: Poison defeats the enemy at status resolution
- **WHEN** a player with max HP 20 and 0 gold fights a Cultist unit whose HP is set to 2, whose `gold_drop` is 15, and which has poison with 2 stacks and duration 2, in a battle with no enemy AI, and the player calls `start_turn()` then `end_turn()` without playing a card
- **THEN** the enemy has 0 HP at status resolution, the player's gold is 15, `gold_dropped` is 15, and the battle is over with the player as winner

#### Scenario: Gold is credited only once
- **WHEN** a Slime unit with HP 6 and `gold_drop` 10 is defeated by `play_card` of `Strike` (damage 6), and then `play_card` is called again
- **THEN** the player's gold is 10, and the second call raises a `BattleError` with the message `the battle is over`

#### Scenario: Enemy with no gold drop credits nothing
- **WHEN** a player with 0 gold defeats a unit created with `Unit(name="Dummy", max_hp=6, max_energy=0)` (so its `gold_drop` is 0) by playing `Strike` (damage 6)
- **THEN** the player's gold is 0 and `gold_dropped` is 0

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
- **WHEN** a player with 4 HP and 0 gold fights a Slime unit with `gold_drop` 10 in a battle with no enemy AI, and the player calls `start_turn()` then `end_turn()` without playing a card (the enemy's placeholder attack deals 4)
- **THEN** the player is defeated, the winner is the enemy, and the player's gold is 0

### Requirement: Gold drops are reproducible in a full battle
A seeded battle played through the normal flow (`start_turn`, `play_card`, `end_turn`, until the battle is over) against the bundled `Slime` SHALL credit the gold drop on every run with the same seed and the same actions, and the drop SHALL be credited at least once.

#### Scenario: Full seeded battle against Slime drops gold
- **WHEN** a battle is played with seed `42`: the player is a unit with max HP 20, max energy 3, 0 gold, and a deck of 40 copies of `Strike` (cost 1, damage 6); the enemy is `load_default_enemies()["Slime"].create_unit()` with `create_ai()`; and each turn the player calls `start_turn()`, plays `Strike` while energy allows and the battle is not over, and calls `end_turn()` unless the battle is over, until the battle is over
- **THEN** the battle ends with the player as winner, the player's gold is exactly 10, `gold_dropped` is 10, and a second run with seed `42` and the same actions ends with gold 10 and the same player HP after each turn
