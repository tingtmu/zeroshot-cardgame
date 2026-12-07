## MODIFIED Requirements

### Requirement: Status kinds and their rules come from data
The engine SHALL know exactly four status kinds: `poison`, `weak`, `shield`, and `vulnerable`. Each kind's behavior SHALL be read from the status data file, which MUST define a rule for every kind exactly once. A status data file missing a kind SHALL be rejected at load time.

#### Scenario: Bundled rules define all kinds
- **WHEN** the default status data file is loaded
- **THEN** rules exist for `poison`, `weak`, `shield`, and `vulnerable`

#### Scenario: Missing kind is rejected
- **WHEN** a status data file has rules for `poison` and `weak` only
- **THEN** loading raises a status data error containing `no rules defined for statuses ['shield', 'vulnerable']`

## ADDED Requirements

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
