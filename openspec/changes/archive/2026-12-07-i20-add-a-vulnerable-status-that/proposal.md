## Why

The engine has statuses that help the holder (shield, weak) or hurt it over time (poison), but nothing that makes a unit take more damage from attacks. A Vulnerable status gives players and enemies a way to set up bigger hits, and gives the enemy side a way to punish the player.

## What Changes

- Add a `vulnerable` status kind. While a unit has Vulnerable, damage from attacks to that unit is increased by 50 percent, rounded down. Its rule is data: `incoming_damage_increase_percent` in `src/cardgame/data/statuses.json`.
- Vulnerable does not change poison or other status damage.
- Add a bundled card `Bash` (cost 1, deals 4 damage and applies 1 stack of Vulnerable for 2 turns to the opponent).
- Add a bundled enemy `Brute` (max HP 30, gold drop 12) with a cycle of `Slam` (damage 5) and `Bellow` (applies 1 stack of Vulnerable for 2 turns to the player).
- Update the README to document the new status, card and enemy.

## Capabilities

### Modified Capabilities

- `statuses`: the engine knows four status kinds instead of three, and gains the Vulnerable damage rule.
- `cards`: a new bundled card `Bash` applies Vulnerable.
- `enemy-ai`: a new bundled enemy `Brute` applies Vulnerable to the player through its intent.

## Impact

- `src/cardgame/models.py`: `StatusKind.VULNERABLE`.
- `src/cardgame/statuses.py`: `incoming_damage_increase_percent` rule field and validation.
- `src/cardgame/battle.py`: the incoming-damage modifier for damage effects and the placeholder enemy attack.
- `src/cardgame/data/statuses.json`, `cards.json`, `enemies.json`: data entries.
- Tests that assert the exact bundled card list, the bundled enemy set, and the missing-kind error message are updated.
- `README.md`.

## Out of scope

- Stacks do not scale the 50 percent. A unit either has Vulnerable or does not.
- Vulnerable does not change poison, and it does not change healing or gold.
- Existing enemies (`Slime`, `Cultist`) and their intents are not changed, so their seeded sequences stay the same.
- No card or relic that removes or extends Vulnerable.

## Assumptions

- The 50 percent applies to every `damage` effect: card damage, relic damage, enemy intent damage and the placeholder enemy attack. Poison is not an attack.
- Order of modifiers: the attacker's Weak reduces the damage first, then Vulnerable on the target increases it, then the target's Shield absorbs it.
- The result is `amount * (100 + percent) // 100` (for 50 percent: `amount * 3 // 2`), so 6 becomes 9, 3 becomes 4, and 5 becomes 7.
- `Brute` is a new enemy rather than an added intent on `Slime` or `Cultist`, to keep existing seeded behaviour unchanged.
- `Bash`'s numbers (cost 1, 4 damage, 1 stack, duration 2) and `Brute`'s numbers (30 HP, 12 gold, `Slam` 5) are chosen by this proposal; the goal did not specify them.
