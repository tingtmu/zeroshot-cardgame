## ADDED Requirements

### Requirement: Bash applies vulnerable to the opponent
The bundled card data SHALL include `Bash` with cost 1, a `damage` effect of 4, and an `apply_status` effect with status `vulnerable`, stacks 1, and duration 2. The `apply_status` effect targets the opponent by default.

#### Scenario: Bash deals damage and applies vulnerable
- **WHEN** the default card data file is loaded
- **THEN** `Bash` has cost 1, its first effect is `damage` with amount 4, and its second effect is `apply_status` with status `vulnerable`, stacks 1, and duration 2

#### Scenario: Bash vulnerable lands on the enemy
- **WHEN** the player plays `Bash` against an enemy with no statuses
- **THEN** the enemy loses 4 HP and has vulnerable with 1 stack and duration 2
