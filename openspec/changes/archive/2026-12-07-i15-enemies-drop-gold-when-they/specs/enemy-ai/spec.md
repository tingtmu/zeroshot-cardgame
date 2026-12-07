# Spec Delta

## MODIFIED Requirements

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
