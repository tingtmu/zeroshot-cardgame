# cards Specification

## Purpose

Defines what a card is, which effects it can have, and how card definitions are loaded from data files so that new cards need only a data edit.

## Requirements

### Requirement: Cards are defined by data
The engine SHALL load cards from a JSON file whose top level is an object with a `cards` list. Each card has a non-empty `name`, an integer `cost` of at least 0, an `effects` list, and an optional `keywords` list that defaults to empty. Cards SHALL be keyed by name.

#### Scenario: Bundled cards load
- **WHEN** the default card data file is loaded
- **THEN** the result contains the cards `Strike` (cost 1), `Guard` (cost 1), and `Venom Dart` (cost 1)

#### Scenario: Duplicate card name is rejected
- **WHEN** a card file contains two cards named `Strike`
- **THEN** loading raises a card data error containing `duplicate card name`

#### Scenario: Unknown card key is rejected
- **WHEN** a card object contains a key other than `name`, `cost`, `effects`, or `keywords`
- **THEN** loading raises a card data error that names the unknown key

### Requirement: Effect kinds are fixed by the engine
The engine SHALL support exactly four effect types: `damage`, `shield`, `draw`, and `apply_status`. An effect with any other `type` SHALL be rejected at load time.

#### Scenario: Unknown effect type is rejected
- **WHEN** a card effect has `type` set to `heal`
- **THEN** loading raises a card data error containing `unknown effect type`

#### Scenario: Amount must be a positive integer
- **WHEN** a `damage` effect has `amount` set to `0`
- **THEN** loading raises a card data error

#### Scenario: Booleans are not integers
- **WHEN** a `damage` effect has `amount` set to `true`
- **THEN** loading raises a card data error stating that `amount` must be an integer

### Requirement: Apply-status effects name a status, stacks, and duration
An `apply_status` effect SHALL include `status`, `stacks` (integer at least 1), and `duration` (integer at least 1). It SHALL NOT include `amount`.

#### Scenario: Venom Dart applies poison
- **WHEN** the card `Venom Dart` is loaded
- **THEN** its second effect is `apply_status` with status `poison`, stacks `2`, and duration `3`

#### Scenario: Missing status is rejected
- **WHEN** an `apply_status` effect has no `status` key
- **THEN** loading raises a card data error containing `missing 'status'`

### Requirement: Effect targets default by kind
An effect with no `target` SHALL affect the opponent, except `shield` and `draw`, which affect the performing unit. A `draw` effect SHALL NOT set `target`. A `target` value other than `self` or `opponent` SHALL be rejected.

#### Scenario: Damage defaults to the opponent
- **WHEN** a `damage` effect with amount `6` and no target is resolved by the player
- **THEN** the enemy loses 6 HP

#### Scenario: Shield defaults to the performer
- **WHEN** `Guard` is played by the player
- **THEN** the player gains a shield of 5 stacks

#### Scenario: Draw with a target is rejected
- **WHEN** a `draw` effect sets `target` to `opponent`
- **THEN** construction raises a value error stating that a draw effect must not set `target`

### Requirement: Card data change requires no engine change
Adding, removing, or editing a card in the card data file SHALL NOT require any change to engine source code, and the engine SHALL use only the effect kinds and status kinds defined in code.

#### Scenario: New card is usable from data alone
- **WHEN** a new card with a `damage` effect of amount `9` is added to a card data file and loaded
- **THEN** playing that card in a battle deals 9 damage to the enemy

### Requirement: Keywords are fixed by the engine
The engine SHALL support exactly two keywords, `exhaust` and `retain`. A card's `keywords` value SHALL be a list of these strings with no repeats. An unknown keyword or a repeated keyword SHALL be rejected at load time.

#### Scenario: Card with exhaust keyword loads
- **WHEN** a card with `"keywords": ["exhaust"]` is loaded
- **THEN** the card's keywords are exactly `exhaust`

#### Scenario: Card without keywords has none
- **WHEN** a card with no `keywords` key is loaded
- **THEN** the card's keywords are empty

#### Scenario: Unknown keyword is rejected
- **WHEN** a card has `"keywords": ["ethereal"]`
- **THEN** loading raises a card data error containing `unknown keyword 'ethereal'`

#### Scenario: Repeated keyword is rejected
- **WHEN** a card has `"keywords": ["retain", "retain"]`
- **THEN** loading raises a card data error containing `duplicate keyword 'retain'`

### Requirement: Bash applies vulnerable to the opponent
The bundled card data SHALL include `Bash` with cost 1, a `damage` effect of 4, and an `apply_status` effect with status `vulnerable`, stacks 1, and duration 2. The `apply_status` effect targets the opponent by default.

#### Scenario: Bash deals damage and applies vulnerable
- **WHEN** the default card data file is loaded
- **THEN** `Bash` has cost 1, its first effect is `damage` with amount 4, and its second effect is `apply_status` with status `vulnerable`, stacks 1, and duration 2

#### Scenario: Bash vulnerable lands on the enemy
- **WHEN** the player plays `Bash` against an enemy with no statuses
- **THEN** the enemy loses 4 HP and has vulnerable with 1 stack and duration 2
