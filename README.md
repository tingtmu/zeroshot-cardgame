# cardgame

Pure-logic skill engine for a turn-based card roguelike. No UI.

Milestone 1 provides the data structures (`Card`, `Effect`, `Status`, `Unit`)
and a JSON loader for cards. Milestone 2 adds the turn flow in
`cardgame.battle.Battle`: draw, play cards, discard the hand, enemy acts,
status resolution, next turn. Milestone 3 adds status effects (poison, weak,
shield). Milestone 4 adds data-driven enemy AI: enemies pick intents from
JSON patterns, and their next intent is visible during the player's turn.
Without an enemy AI, the enemy performs a fixed placeholder attack.

```python
from cardgame import Battle, Unit, load_default_cards

cards = load_default_cards()
hero = Unit(name="Hero", max_hp=40, max_energy=3, deck=list(cards.values()) * 2)
slime = Unit(name="Slime", max_hp=30, max_energy=0)

battle = Battle(hero, slime, seed=42)   # same seed + same actions = same battle
battle.start_turn()
battle.play_card(0)                     # index into battle.hand
battle.end_turn()
```

## Development

```sh
uv sync          # install dependencies (pytest is a dev dependency)
uv run pytest    # run the test suite
```

## Adding cards

Cards are data, not code. Add an entry to `src/cardgame/data/cards.json`:

```json
{"name": "Strike", "cost": 1, "effects": [{"type": "damage", "amount": 6}]}
```

Supported effect types: `damage`, `shield`, `draw` (use `amount`), and
`apply_status` (use `status` = `poison` | `weak` | `shield` | `vulnerable`, plus `stacks`
and `duration`, both >= 1). Damage, shield and status effects also accept an
optional `"target"`: `"self"` or `"opponent"`. By default `shield` targets the
performing unit and everything else targets the opponent.

Bundled cards are `Strike` (6 damage), `Guard` (5 shield), `Venom Dart` (3 damage,
then 2 stacks of poison for 3 turns) and `Bash` (cost 1, 4 damage, then 1 stack of
vulnerable for 2 turns on the opponent).

## Status effects

Statuses are defined in `src/cardgame/data/statuses.json`, one entry per status
kind, and loaded into `StatusRules`. Each rule is a generic behaviour the engine
already knows how to run:

| Field | Meaning |
| --- | --- |
| `absorbs_damage` | Stacks are HP-equivalent shield, consumed before HP. |
| `turn_end_damage_per_stack` | Unit takes damage equal to its stacks at status resolution. |
| `stacks_lost_per_turn` | Stacks removed at status resolution; removed at 0 stacks. |
| `outgoing_damage_reduction_per_stack` | Percent less damage dealt per stack (capped at 100, rounded down). |
| `incoming_damage_increase_percent` | Percent more attack damage taken while the status is present, counted once regardless of stacks (rounded down). Does not apply to poison or other status damage. |
| `enemy_applied_skips_first_tick` | When an enemy's action applies the status, the status resolution that ends that enemy turn does not tick it (no damage, stack or duration loss). Statuses without this flag tick as usual. |

Current definitions:

- `poison`: at status resolution deals damage equal to its stacks, then loses 1 stack.
- `weak`: each stack reduces damage the holder deals by 25%.
- `shield`: stacks are absorbed damage. A `shield` effect grants a shield that
  lasts one turn; an `apply_status` shield lasts its `duration`.
- `vulnerable`: attack damage the holder takes is increased by 50%, rounded down
  (a 6 Strike deals 9, a 5 attack deals 7, a 3 attack deals 4). The increase does
  not grow with stacks and does not change poison damage. Applied by an enemy's
  action (such as `Brute`'s `Bellow`), it reads duration 2 once that enemy turn
  ends; applied by the player (such as `Bash`), it ticks down at the end of the
  player's turn as usual.

Damage from an attack is modified in this order: the attacker's `weak` reduces
it, then the target's `vulnerable` increases it, then the target's `shield`
absorbs it.

Every status's duration ticks down by one at status resolution and the status
is removed at 0. Status resolution runs after the enemy acts, for the player
first and then the enemy. A status applied by an enemy action is exempt from
that same resolution only when its rule sets `enemy_applied_skips_first_tick`
(bundled: `vulnerable`). Battles can be given custom rules via
`Battle(..., status_rules=...)`.

## Enemies

Enemies are defined in `src/cardgame/data/enemies.json`. Each has a name, `max_hp`,
optional `max_energy` (default 0), optional `gold_drop` (default 0, must be >= 0;
the gold the player receives when this enemy is defeated, see
[Gold and card removal](#gold-and-card-removal)), and a `pattern`:

- `"mode": "cycle"`: intents are used in order, wrapping around.
- `"mode": "weighted"`: each intent has a `weight` (default 1), chosen with the
  battle's seeded RNG.

Each intent has a `name` (shown to the player) and `effects` that use the same
effect format as cards. Enemy intents may not use `draw`, since enemies have no hand.

```json
{
  "name": "Slime",
  "max_hp": 30,
  "pattern": {
    "mode": "cycle",
    "intents": [
      {"name": "Tackle", "effects": [{"type": "damage", "amount": 4}]},
      {"name": "Harden", "effects": [
        {"type": "apply_status", "status": "shield", "stacks": 5, "duration": 2, "target": "self"}
      ]}
    ]
  }
}
```

Bundled examples are `Slime` (a cycle of attack then shield, `gold_drop` 10),
`Cultist` (a weighted mix of attack, poison and shield, `gold_drop` 15) and
`Brute` (max HP 30, `gold_drop` 12, a cycle of `Slam` for 5 damage then `Bellow`,
which gives the player 1 stack of vulnerable for 2 turns). To use one:

```python
from cardgame import Battle, Unit, load_default_cards, load_default_enemies

enemy = load_default_enemies()["Slime"]
battle = Battle(hero, enemy.create_unit(), seed=42, enemy_ai=enemy.create_ai())
battle.enemy_intent  # the Intent the enemy will perform at end_turn()
```

Enemy intents are chosen when the battle starts and again after each enemy action.

## Gold and card removal

Defeating an enemy pays its `gold_drop` to the player's `gold` once, whether the
damage came from a card, a relic or poison. A battle the player loses pays nothing.
Gold is a fixed amount per enemy, so a seeded battle always pays the same gold.

After a won battle, the player can spend 25 gold (`REMOVAL_COST`) to delete one
card from their deck. One removal is offered per battle:

```python
from cardgame import Battle, Unit, load_default_cards, load_default_enemies
from cardgame import offer_card_removal

cards = load_default_cards()
hero = Unit(name="Hero", max_hp=20, max_energy=3, deck=[cards["Strike"]] * 40, gold=15)
slime = load_default_enemies()["Slime"]
battle = Battle(hero, slime.create_unit(), seed=42, enemy_ai=slime.create_ai())

# ... play the battle with start_turn(), play_card(i) and end_turn() until it is over ...

# Once the player has won, the Slime's drop of 10 brings gold to 25.
removal = offer_card_removal(battle)   # BattleError if the battle is not over or was lost
removed = removal.remove(0)            # spends 25 gold, deletes deck[0], returns the card
```

`remove(index)` raises `BattleError` and changes nothing if the player has less
than 25 gold, the index is not an int or is outside the deck, or the removal was
already used. The limit is per battle: calling `offer_card_removal(battle)` again
after a removal raises `BattleError` too, so the player cannot pay twice.

