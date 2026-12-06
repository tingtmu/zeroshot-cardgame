import json

import pytest

from cardgame.battle import Battle
from cardgame.loader import RelicDataError, load_relics, parse_relics
from cardgame.models import Card, Effect, EffectKind, StatusKind, Target, Unit
from cardgame.relics import Relic, Trigger, TriggerPoint


def _strike() -> Card:
    return Card(name="Strike", cost=1, effects=(Effect(kind=EffectKind.DAMAGE, amount=6),))


def _hero(deck, max_energy=3, max_hp=40) -> Unit:
    return Unit(name="Hero", max_hp=max_hp, max_energy=max_energy, deck=list(deck))


def _enemy(max_hp=30) -> Unit:
    return Unit(name="Slime", max_hp=max_hp, max_energy=0)


def _shield_relic(name="Iron Ring", stacks=3) -> Relic:
    return Relic(
        name=name,
        triggers=(
            Trigger(
                when=TriggerPoint.BATTLE_START,
                effects=(
                    Effect(
                        kind=EffectKind.APPLY_STATUS,
                        status=StatusKind.SHIELD,
                        stacks=stacks,
                        duration=5,
                        target=Target.SELF,
                    ),
                ),
            ),
        ),
    )


def _draw_relic(when: TriggerPoint, amount=1) -> Relic:
    return Relic(
        name=f"Draw on {when.value}",
        triggers=(Trigger(when=when, effects=(Effect(kind=EffectKind.DRAW, amount=amount),)),),
    )


def _damage_relic(amount: int) -> Relic:
    return Relic(
        name="Ember",
        triggers=(
            Trigger(
                when=TriggerPoint.TURN_END,
                effects=(Effect(kind=EffectKind.DAMAGE, amount=amount),),
            ),
        ),
    )


def _relic_data(triggers, name="Iron Ring"):
    return {"relics": [{"name": name, "triggers": triggers}]}


# ------------------------------------------------------------ data types (1.1)


class TestDataTypes:
    def test_trigger_points_match_json_values(self):
        assert [point.value for point in TriggerPoint] == [
            "battle_start",
            "turn_start",
            "turn_end",
        ]

    def test_trigger_and_relic_hold_their_fields(self):
        effect = Effect(kind=EffectKind.SHIELD, amount=2)
        trigger = Trigger(when=TriggerPoint.TURN_END, effects=[effect])
        relic = Relic(name="Iron Ring", triggers=[trigger])
        assert trigger.when is TriggerPoint.TURN_END
        assert trigger.effects == (effect,)
        assert relic.name == "Iron Ring"
        assert relic.triggers == (trigger,)

    def test_relic_needs_a_non_empty_name(self):
        with pytest.raises(ValueError):
            Relic(name="", triggers=(Trigger(when=TriggerPoint.TURN_START),))

    def test_relic_needs_at_least_one_trigger(self):
        with pytest.raises(ValueError):
            Relic(name="Empty", triggers=())

    def test_trigger_point_must_be_a_trigger_point(self):
        with pytest.raises(TypeError):
            Trigger(when="turn_end")  # type: ignore[arg-type]


# ------------------------------------------------------ loading relic data (1.2)


class TestParseRelics:
    def test_relic_with_a_turn_end_trigger_loads(self):
        relics = parse_relics(
            _relic_data(
                [{"when": "turn_end", "effects": [{"type": "shield", "amount": 2}]}]
            )
        )
        relic = relics["Iron Ring"]
        assert isinstance(relic, Relic)
        assert len(relic.triggers) == 1
        assert relic.triggers[0].when is TriggerPoint.TURN_END
        assert relic.triggers[0].effects == (Effect(kind=EffectKind.SHIELD, amount=2),)

    def test_effects_are_parsed_with_the_card_effect_format(self):
        relics = parse_relics(
            _relic_data(
                [
                    {
                        "when": "battle_start",
                        "effects": [
                            {
                                "type": "apply_status",
                                "status": "shield",
                                "stacks": 3,
                                "duration": 5,
                                "target": "self",
                            }
                        ],
                    }
                ]
            )
        )
        effect = relics["Iron Ring"].triggers[0].effects[0]
        assert effect == Effect(
            kind=EffectKind.APPLY_STATUS,
            status=StatusKind.SHIELD,
            stacks=3,
            duration=5,
            target=Target.SELF,
        )

    def test_unknown_trigger_is_rejected(self):
        with pytest.raises(RelicDataError, match="unknown trigger"):
            parse_relics(_relic_data([{"when": "on_death", "effects": []}]))

    def test_duplicate_relic_name_is_rejected(self):
        data = {
            "relics": [
                {"name": "Iron Ring", "triggers": [{"when": "turn_end", "effects": []}]},
                {"name": "Iron Ring", "triggers": [{"when": "turn_start", "effects": []}]},
            ]
        }
        with pytest.raises(RelicDataError, match="duplicate relic name"):
            parse_relics(data)

    def test_unknown_relic_key_is_rejected(self):
        data = {
            "relics": [
                {"name": "Iron Ring", "triggers": [], "rarity": "rare"},
            ]
        }
        with pytest.raises(RelicDataError, match="unknown keys"):
            parse_relics(data)

    def test_unknown_trigger_key_is_rejected(self):
        with pytest.raises(RelicDataError, match="unknown keys"):
            parse_relics(_relic_data([{"when": "turn_end", "effects": [], "chance": 1}]))

    def test_relic_without_triggers_is_rejected(self):
        with pytest.raises(RelicDataError):
            parse_relics(_relic_data([]))

    def test_bad_effect_is_rejected_with_relic_error(self):
        with pytest.raises(RelicDataError, match="unknown effect type"):
            parse_relics(
                _relic_data([{"when": "turn_end", "effects": [{"type": "heal", "amount": 1}]}])
            )

    def test_top_level_must_hold_a_relics_list(self):
        with pytest.raises(RelicDataError):
            parse_relics({"cards": []})
        with pytest.raises(RelicDataError):
            parse_relics({"relics": {}})

    def test_load_relics_reads_a_json_file(self, tmp_path):
        path = tmp_path / "relics.json"
        path.write_text(
            json.dumps(_relic_data([{"when": "turn_end", "effects": []}])),
            encoding="utf-8",
        )
        assert list(load_relics(path)) == ["Iron Ring"]

    def test_load_relics_reports_invalid_json(self, tmp_path):
        path = tmp_path / "relics.json"
        path.write_text("{not json", encoding="utf-8")
        with pytest.raises(RelicDataError, match="invalid JSON"):
            load_relics(path)


# -------------------------------------------------------- battle start (2.1)


class TestBattleStart:
    def test_battle_start_shield_goes_to_the_player(self):
        # Scenario: Battle start shield goes to the player.
        battle = Battle(_hero([_strike()]), _enemy(), seed=1, relics=[_shield_relic(stacks=3)])
        shield = battle.player.get_status(StatusKind.SHIELD)
        assert shield is not None
        assert shield.stacks == 3
        assert battle.turn == 0

    def test_duplicate_relic_applies_once(self):
        # Scenario: Duplicate relic applies once.
        ring = _shield_relic(stacks=3)
        battle = Battle(_hero([_strike()]), _enemy(), seed=1, relics=[ring, ring])
        assert battle.player.get_status(StatusKind.SHIELD).stacks == 3

    def test_relics_with_the_same_name_keep_the_first(self):
        first = _shield_relic(stacks=3)
        second = _shield_relic(stacks=7)
        battle = Battle(_hero([_strike()]), _enemy(), seed=1, relics=[first, second])
        assert battle.relics == [first]
        assert battle.player.get_status(StatusKind.SHIELD).stacks == 3

    def test_new_battle_has_no_relic_effects(self):
        # Scenario: New battle has no relic effects.
        battle = Battle(_hero([_strike()] * 3), _enemy(), seed=1, cards_per_turn=2, enemy_attack=0)
        assert battle.relics == []
        battle.start_turn()
        assert battle.player.get_status(StatusKind.SHIELD) is None
        assert len(battle.hand) == 2

    def test_battle_start_does_not_refire_on_a_new_turn(self):
        # Scenario: Battle start does not refire on a new turn.
        # enemy_attack=0 so the enemy's attack does not consume the shield.
        battle = Battle(
            _hero([_strike()] * 5),
            _enemy(),
            seed=1,
            cards_per_turn=2,
            enemy_attack=0,
            relics=[_shield_relic(stacks=3)],
        )
        battle.start_turn()
        battle.end_turn()
        battle.start_turn()
        shield = battle.player.get_status(StatusKind.SHIELD)
        assert shield.stacks == 3
        assert shield.duration == 4


# ----------------------------------------------------------- turn start (3.1)


class TestTurnStart:
    def test_turn_start_draw_adds_a_card(self):
        # Scenario: Turn start draw adds a card.
        battle = Battle(
            _hero([_strike()] * 5),
            _enemy(),
            seed=1,
            cards_per_turn=2,
            relics=[_draw_relic(TriggerPoint.TURN_START)],
        )
        battle.start_turn()
        assert len(battle.hand) == 3

    def test_turn_start_relic_does_not_fire_at_battle_start(self):
        battle = Battle(
            _hero([_strike()] * 5),
            _enemy(),
            seed=1,
            cards_per_turn=2,
            relics=[_draw_relic(TriggerPoint.TURN_START)],
        )
        assert battle.hand == []


# ------------------------------------------------------------ turn end (4.1)


class TestTurnEnd:
    def test_turn_end_relic_resolves_before_the_enemy_acts(self):
        # Scenario (turn-flow): Turn end relic resolves before the enemy acts.
        # Enemy has 2 HP and the relic deals 2 at turn end. If the relic runs
        # first, the enemy dies and its placeholder attack never lands, so the
        # player keeps full HP.
        battle = Battle(
            _hero([_strike()]),
            _enemy(max_hp=2),
            seed=1,
            enemy_attack=4,
            relics=[_damage_relic(2)],
        )
        battle.start_turn()
        battle.end_turn()
        assert battle.enemy.hp == 0
        assert battle.player.hp == 40
        assert battle.winner is battle.player

    def test_turn_end_relic_damage_lands_before_enemy_attack_on_survivor(self):
        # Turn-flow scenario, non-lethal variant: the enemy loses 2 HP and still
        # attacks afterwards.
        battle = Battle(
            _hero([_strike()]),
            _enemy(max_hp=30),
            seed=1,
            enemy_attack=4,
            relics=[_damage_relic(2)],
        )
        battle.start_turn()
        battle.end_turn()
        assert battle.enemy.hp == 28
        assert battle.player.hp == 36

    def test_turn_end_draw_survives_into_the_next_turn(self):
        # Scenario: Turn end draw survives into the next turn.
        battle = Battle(
            _hero([_strike()] * 5),
            _enemy(),
            seed=1,
            cards_per_turn=2,
            relics=[_draw_relic(TriggerPoint.TURN_END)],
        )
        battle.start_turn()
        assert len(battle.hand) == 2
        battle.end_turn()
        assert len(battle.hand) == 1
        battle.start_turn()
        assert len(battle.hand) == 3

    def test_turn_end_relic_does_not_fire_on_a_turn_that_never_ends(self):
        battle = Battle(
            _hero([_strike()] * 5),
            _enemy(),
            seed=1,
            cards_per_turn=2,
            relics=[_draw_relic(TriggerPoint.TURN_END)],
        )
        battle.start_turn()
        assert len(battle.hand) == 2
