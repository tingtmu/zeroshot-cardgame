## Context

Statuses are data-driven: `src/cardgame/data/statuses.json` is parsed into `StatusRules` (`src/cardgame/statuses.py`), and `Battle` (`src/cardgame/battle.py`) implements the generic behaviours the rules name. Existing behaviours are absorbing damage (shield), reducing outgoing damage (weak, a percentage per stack, summed and capped at 100), and turn-end damage and stack loss (poison). Vulnerable needs a new behaviour: a percentage increase on incoming damage. It is cross-cutting because it touches the status kind enum, the rule parser, and the damage path in the battle engine.

## Decisions

- **New rule key `incoming_damage_increase_percent`** (integer, >= 0, default 0) in `StatusRules`, parsed and validated like `outgoing_damage_reduction_per_stack`. Vulnerable's bundled entry sets it to 50. The key is added to `_RULE_KEYS`, so unknown keys are still rejected.
- **Flat per status, not per stack.** Each status the target carries contributes its percent once, regardless of stacks. This keeps Vulnerable at 50 percent with any stack count. The sum over statuses matches how weak is summed. No cap is needed because only Vulnerable uses it.
- **Where it applies.** A helper `_incoming_damage(target, amount)` returns `amount * (100 + total_percent) // 100`. It is called from the `DAMAGE` branch of `_resolve_effect` (covers cards, relics and enemy intents) and from the placeholder attack in `_enemy_act`. It is not called from `_deal_damage`, so poison, which calls `_deal_damage` directly from `_tick_status`, is unaffected.
- **Order.** Attacker's weak is applied in `_outgoing_damage` first, then `_incoming_damage`, then `_deal_damage` consumes shield. That gives: weak, vulnerable, shield.
- **Rounding.** Integer floor division, so the result always rounds down.
- **Enemy-applied duration.** Status resolution ticks every status at the end of the turn, including one the enemy's action just applied, so a plain `duration 2` would read 1 after `Bellow`. Spec and README require 2. The fix is an opt-in rule key, `enemy_applied_skips_first_tick`, set only on `vulnerable`. Statuses applied by an enemy action with that flag skip the resolution that ends that turn. Harden's shield, Venom Spit's poison and player-applied statuses like Bash keep the existing timing, so Slime and Cultist seeded traces are unchanged.

## Risks

- Existing tests that assert the exact bundled card list (`tests/test_default_cards.py`), the exact bundled enemy set (`tests/test_enemies.py`), and the exact missing-kind error message (`tests/test_statuses.py`) must be updated. They are named in tasks.md.
- Existing seeded tests are not affected because no existing enemy or card changes behaviour; `Brute` and `Bash` are additions.
