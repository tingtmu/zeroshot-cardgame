## Why

Every bundled enemy repeats one fixed pattern for the whole battle, so the player never faces a fight that changes shape. A boss whose behaviour changes once it is badly hurt gives the player a turning point and a reason to press on, and it does so through enemy data alone.

## What Changes

- An enemy may define an optional `second_phase` in `src/cardgame/data/enemies.json`: an integer `hp_percent` from 1 to 99 and a `pattern` in the same format as the enemy's normal `pattern`.
- While the enemy's HP is above `hp_percent` percent of its max HP, it uses its normal `pattern`. Once its HP is at or below that threshold, every later intent is chosen from `second_phase.pattern`, starting at that pattern's first intent.
- The phase is decided each time an intent is chosen (at battle start and after each enemy action). An intent already shown to the player still resolves as shown; a change in HP during the player's turn takes effect from the next intent.
- Add a bundled boss enemy `Overlord` (max HP 50, gold drop 20). Its normal pattern is a cycle of `Slam` (damage 6) and `Fortify` (self shield 5 for 2 turns). Its second phase, at 50% HP or below, is a cycle of `Rampage` (damage 9) and `Crush` (damage 6, then 1 stack of vulnerable for 2 turns on the opponent).
- Enemies without `second_phase` behave exactly as before, and their seeded sequences do not change.
- Update the README to document `second_phase` and the `Overlord` boss.

## Capabilities

### Modified Capabilities

- `enemy-ai`: enemies may define a second intent pattern that takes over at an HP threshold; a new bundled boss `Overlord` uses it.

## Impact

- `src/cardgame/enemies.py`: parse and validate `second_phase`; `EnemyDefinition.second_phase`; `EnemyAI` accepts the second phase and chooses using the enemy unit's HP.
- `src/cardgame/battle.py`: pass the enemy unit to `EnemyAI.choose` at both call sites (battle start and after each enemy action).
- `src/cardgame/data/enemies.json`: the `Overlord` entry.
- Existing tests that assert the exact bundled enemy set are updated to include `Overlord`.
- `README.md`.

## Out of scope

- No healing effect exists, so no rule about a boss climbing back above the threshold is needed; the phase is simply re-evaluated on each choice.
- No change to the intent that is already visible: the boss does not swap a shown intent mid-turn when its HP crosses the threshold.
- No third phase, no multiple thresholds, and no HP-based behaviour for enemies other than through `second_phase`.
- No new effect types, statuses, or cards.
- No UI or intent-change notification beyond what `enemy_intent` already exposes.

## Assumptions

- The goal did not name the boss, its HP, its gold drop, or its intents. `Overlord`, max HP 50, gold drop 20, and the intent numbers above are chosen by this proposal.
- "Half HP or below" is implemented as `hp * 100 <= max_hp * hp_percent`, so for max HP 50 and `hp_percent` 50 the switch happens at 25 HP and not at 26.
- The second phase starts at its first intent when the switch happens, so `Rampage` is the first intent of phase two.
- The threshold is checked against the enemy's current HP at each intent choice. Because the engine has no healing effect, a boss that is at or below the threshold stays there.
- `hp_percent` is limited to 1 through 99. A threshold of 100 would make the second phase apply from the start, and 0 would make it never apply; both are rejected as likely mistakes.
- The boss's phase-two `Crush` uses the existing `vulnerable` status, which is already bundled, so no status data changes.
