# statuses Specification

## Purpose

Defines the status effects a unit can carry (poison, weak, shield), how they stack and expire, and how each status's behavior is set by data so that the engine's generic rules apply to any status that reuses them.

## Requirements

### Requirement: Status kinds and their rules come from data
The engine SHALL know exactly four status kinds: `poison`, `weak`, `shield`, and `vulnerable`. Each kind's behavior SHALL be read from the status data file, which MUST define a rule for every kind exactly once. A status data file missing a kind SHALL be rejected at load time.

#### Scenario: Bundled rules define all kinds
- **WHEN** the default status data file is loaded
- **THEN** rules exist for `poison`, `weak`, `shield`, and `vulnerable`

#### Scenario: Missing kind is rejected
- **WHEN** a status data file has rules for `poison` and `weak` only
- **THEN** loading raises a status data error containing `no rules defined for statuses ['shield', 'vulnerable']`

### Requirement: Applying a status stacks it and refreshes duration
Applying a status to a unit that already has that status SHALL add the new stacks to the existing stacks and set the duration to the longer of the remaining and the new duration.

#### Scenario: Poison stacks merge
- **WHEN** a unit has poison with 2 stacks and duration 3, and poison with 1 stack and duration 2 is applied
- **THEN** the unit has poison with 3 stacks and duration 3

#### Scenario: Shorter reapplication keeps the longer duration
- **WHEN** a unit has poison with 1 stack and duration 4, and poison with 1 stack and duration 1 is applied
- **THEN** the unit has poison with 2 stacks and duration 4

### Requirement: Poison deals damage at end of turn
A unit with poison SHALL take damage equal to its stacks at status resolution. Each turn after that damage, poison SHALL lose 1 stack. Poison SHALL be removed when its stacks or duration reach 0.

#### Scenario: Poison ticks down over turns
- **WHEN** the enemy has poison with 2 stacks and duration 3 and a turn ends
- **THEN** the enemy loses 2 HP, and the poison has 1 stack and duration 2

#### Scenario: Poison runs out
- **WHEN** the enemy has poison with 1 stack and duration 2 and a turn ends
- **THEN** the enemy loses 1 HP, and the poison is removed

### Requirement: Weak reduces damage dealt by its holder
Each stack of weak SHALL reduce damage dealt by the holder by 25 percent. The total reduction SHALL be capped at 100 percent, and the reduced damage SHALL be rounded down.

#### Scenario: Two stacks halve damage
- **WHEN** an enemy with 2 stacks of weak deals a `Strike` (damage 6) to the player
- **THEN** the player loses 3 HP

#### Scenario: Reduction is capped at 100 percent
- **WHEN** an enemy with 5 stacks of weak deals 6 damage
- **THEN** the player loses 0 HP

#### Scenario: Rounding down
- **WHEN** an enemy with 1 stack of weak deals 6 damage
- **THEN** the player loses 4 HP

### Requirement: Shield absorbs damage before HP
A unit with shield SHALL have damage absorbed by its shield stacks before its HP is reduced. Shield stacks SHALL be consumed by the damage, and the shield SHALL be removed when its stacks reach 0. Damage from any source, including poison, SHALL be absorbed.

#### Scenario: Shield absorbs part of an attack
- **WHEN** the enemy has 5 shield stacks and takes 6 damage
- **THEN** the shield is removed and the enemy loses 1 HP

#### Scenario: Shield absorbs poison
- **WHEN** a unit has 5 shield stacks and takes 2 poison damage
- **THEN** the unit keeps its HP and the shield has 3 stacks

### Requirement: Shield granted by a card lasts one turn
A `shield` effect SHALL grant shield with duration 1. The shield SHALL expire at status resolution at the end of the turn in which it was granted, after the enemy has acted.

#### Scenario: Guard covers the enemy's attack and then expires
- **WHEN** the player plays `Guard` (shield 5) and the enemy without an AI attacks for 4
- **THEN** the player keeps its HP and has 1 shield stack after the enemy's attack, and after the turn ends the shield is removed

### Requirement: Status resolution order
At status resolution, the player SHALL be resolved before the enemy, and each unit's statuses SHALL be resolved in the order they were applied. For each status, the engine SHALL apply its damage, then lose its per-turn stacks, then lose 1 turn of duration. Resolution SHALL stop once the battle is over.

#### Scenario: Player statuses resolve before enemy statuses
- **WHEN** the player has 1 HP and poison with 1 stack and duration 2, the enemy has poison with 1 stack and duration 2, and a turn ends
- **THEN** the player dies from poison and the enemy's poison does not tick, so the enemy keeps its HP

#### Scenario: Status applied during a turn resolves in that turn
- **WHEN** the player plays `Venom Dart` on a turn with no existing statuses on the enemy, then the turn ends
- **THEN** the enemy has poison with 1 stack and duration 2 after resolution

### Requirement: Vulnerable increases damage taken from attacks
A unit with vulnerable SHALL take attack damage increased by the status rule's `incoming_damage_increase_percent` (50 in the bundled data), rounded down. The increase applies once while the status is present, regardless of its stacks. Attacks are `damage` effects from cards, relics, and enemy intents, and the placeholder enemy attack. Poison and other status damage SHALL NOT be increased.

#### Scenario: Vulnerable adds half of a Strike
- **WHEN** the enemy has vulnerable with 1 stack and duration 2, and the player plays `Strike` (damage 6)
- **THEN** the enemy loses 9 HP

#### Scenario: Increased damage rounds down
- **WHEN** the enemy has vulnerable with 1 stack and duration 2, and the player plays `Venom Dart`'s damage effect (damage 3)
- **THEN** the enemy loses 4 HP

#### Scenario: Vulnerable does not amplify poison
- **WHEN** the enemy has vulnerable with 1 stack and duration 2 and poison with 2 stacks and duration 3, and a turn ends
- **THEN** the enemy loses 2 HP from poison

#### Scenario: Vulnerable does not scale with stacks
- **WHEN** the enemy has vulnerable with 3 stacks and duration 2, and the player plays `Strike` (damage 6)
- **THEN** the enemy loses 9 HP

### Requirement: Vulnerable is applied between weak and shield
The attacker's weak SHALL reduce attack damage first, then the target's vulnerable SHALL increase it, then the target's shield SHALL absorb it.

#### Scenario: Weak applies before vulnerable
- **WHEN** the player has weak with 2 stacks and duration 2, the enemy has vulnerable with 1 stack and duration 2, and the player plays `Strike` (damage 6)
- **THEN** the damage is 3 after weak and 4 after vulnerable, so the enemy loses 4 HP

#### Scenario: Vulnerable applies before shield
- **WHEN** the enemy has vulnerable with 1 stack and duration 2 and shield with 5 stacks and duration 1, and the player plays `Strike` (damage 6)
- **THEN** 9 damage is absorbed by the shield up to 5, the shield is removed, and the enemy loses 4 HP

#### Scenario: Vulnerable expires after its duration
- **WHEN** the enemy has vulnerable with 1 stack and duration 1 and a turn ends
- **THEN** the vulnerable status is removed, and a later `Strike` (damage 6) deals 6 damage to the enemy

#### Scenario: Vulnerable rule must be a non-negative integer
- **WHEN** a status data file sets `incoming_damage_increase_percent` to `-10` for vulnerable
- **THEN** loading raises a status data error containing `incoming_damage_increase_percent must be >= 0`

#### Scenario: Full seeded battle shows vulnerable being used
- **WHEN** a battle starts with seed 42, the player's max HP 40, max energy 3, and a deck of 20 `Bash` and 20 `Strike` cards, against the bundled `Brute` with its AI, and the player plays cards with `play_card` and ends each turn with `end_turn` until the battle is over
- **THEN** the battle ends with a winner, at least one hit on `Brute` while it has vulnerable deals the increased amount (9 for a `Strike`), at least one `Slam` lands on the player while the player has vulnerable and deals 7 damage, `Brute` drops 12 gold on defeat, and a second run with seed 42 and the same play sequence produces the same log and the same HP after every turn
