## ADDED Requirements

### Requirement: Enemies may define a second intent pattern at an HP threshold
An enemy MAY define an optional `second_phase` object with an integer `hp_percent` and a `pattern` in the same format as the enemy's `pattern`. `hp_percent` SHALL be an integer from 1 to 99 (booleans are not integers). An enemy without `second_phase` SHALL behave as before and ignore its HP when choosing intents. Unknown keys inside `second_phase` SHALL be rejected.

#### Scenario: Bundled Overlord loads with a second phase at 50 percent
- **WHEN** the default enemy data file is loaded
- **THEN** `Overlord` has max HP 50, gold drop 20, a cycle normal pattern of `Slam` (damage 6) then `Fortify` (apply shield, stacks 5, duration 2, target self), and a second phase with `hp_percent` 50 and a cycle pattern of `Rampage` (damage 9) then `Crush` (damage 6 and apply vulnerable, stacks 1, duration 2)

#### Scenario: Slime has no second phase
- **WHEN** the default enemy data file is loaded
- **THEN** `Slime` has no second phase, and its second phase value is None

#### Scenario: Threshold of zero is rejected
- **WHEN** an enemy file contains an enemy `Dummy` whose `second_phase` has `hp_percent` 0
- **THEN** loading raises an enemy data error containing `'hp_percent' must be an integer from 1 to 99`

#### Scenario: Threshold of 100 is rejected
- **WHEN** an enemy file contains an enemy `Dummy` whose `second_phase` has `hp_percent` 100
- **THEN** loading raises an enemy data error containing `'hp_percent' must be an integer from 1 to 99`

#### Scenario: Unknown key in second phase is rejected
- **WHEN** an enemy file contains an enemy `Dummy` whose `second_phase` has an extra key `enrage` set to true
- **THEN** loading raises an enemy data error containing `second_phase has unknown keys ['enrage']`

#### Scenario: Second phase pattern is validated like a normal pattern
- **WHEN** an enemy file contains an enemy `Dummy` whose `second_phase` has a `pattern` with `mode` set to `random`
- **THEN** loading raises an enemy data error containing `unknown pattern mode`

### Requirement: The second pattern is used once HP is at or below the threshold
When an enemy has a second phase, each intent SHALL be chosen from the second phase's pattern if the enemy's current HP is at or below `hp_percent` percent of its max HP, computed as `hp * 100 <= max_hp * hp_percent`, and from the normal pattern otherwise. When the pattern changes to the second phase, the cycle SHALL start at the second pattern's first intent.

#### Scenario: Overlord above the threshold uses its normal pattern
- **WHEN** `Overlord` with HP 26 out of max HP 50 chooses its next intent
- **THEN** the intent is `Slam`

#### Scenario: Overlord at exactly half HP uses the second pattern
- **WHEN** `Overlord` with HP 25 out of max HP 50 chooses its next intent
- **THEN** the intent is `Rampage`

#### Scenario: Second pattern starts at its first intent
- **WHEN** `Overlord`'s `EnemyAI` chooses three intents at HP 26 out of max HP 50 (giving `Slam`, `Fortify`, `Slam`), then chooses at HP 25 out of max HP 50
- **THEN** the fourth intent is `Rampage` (not `Crush`), and the next intent chosen at HP 25 is `Crush`

#### Scenario: Enemy without a second phase ignores HP
- **WHEN** `Slime` at HP 1 out of max HP 30 chooses its next intent after `Tackle`
- **THEN** the intent is `Harden`

#### Scenario: Choosing a second-phase intent without a unit is rejected
- **WHEN** `EnemyAI.choose` is called with only an RNG for an `EnemyAI` that has a second phase
- **THEN** it raises `TypeError`

### Requirement: The phase is decided when an intent is chosen
The battle SHALL choose the enemy's intent at start and after each enemy action using the enemy's HP at that moment. An intent already shown to the player SHALL resolve as shown, even if the enemy's HP changed during the player's turn, and the new phase SHALL apply from the next intent chosen.

#### Scenario: Boss crossing the threshold on the player's turn keeps the shown intent
- **WHEN** a battle with `Overlord` (HP 50, max HP 50) starts with the player at 40 HP, the enemy's HP is then set to 25, and the player calls `end_turn()`
- **THEN** the player loses 6 HP from `Slam`, and `enemy_intent` is `Rampage`

#### Scenario: Rampage deals nine damage on the following action
- **WHEN** the battle in the previous scenario continues with the player at 34 HP, the player has no shield, and the player calls `start_turn()` then `end_turn()`
- **THEN** the player loses 9 HP and is at 25 HP

### Requirement: Overlord's second phase is reachable in a seeded full battle
A seeded battle played through the normal flow (`start_turn`, `play_card`, `end_turn`, until the battle is over) against the bundled `Overlord` SHALL reach its second phase on every run with the same seed and the same actions, and the phase change SHALL be observable as a `Rampage` being performed.

#### Scenario: Full seeded battle switches to Rampage
- **WHEN** a battle is played with seed `42`: the player is a unit with max HP 60, max energy 3, 0 gold, and a deck of 40 copies of `Strike` (cost 1, damage 6); the enemy is `load_default_enemies()["Overlord"].create_unit()` with `create_ai()`; and each turn the player calls `start_turn()`, plays `Strike` while energy allows and the battle is not over, and calls `end_turn()` unless the battle is over, until the battle is over
- **THEN** the battle ends with the player as winner, `Rampage` is performed at least once, the player's gold is exactly 20, `gold_dropped` is 20, and a second run with seed `42` and the same actions ends with gold 20 and the same player HP after each turn
