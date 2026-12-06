# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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
