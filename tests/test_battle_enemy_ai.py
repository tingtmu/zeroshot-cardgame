import pytest

from cardgame.battle import Battle
from cardgame.enemies import load_default_enemies, parse_enemies
from cardgame.loader import load_default_cards
from cardgame.models import Card, Effect, EffectKind, StatusKind, Unit


def _strike() -> Card:
    return load_default_cards()["Strike"]


def _hero(deck, max_energy=3, max_hp=40) -> Unit:
    return Unit(name="Hero", max_hp=max_hp, max_energy=max_energy, deck=list(deck))


def _enemy_from(name: str, data: dict | None = None):
    """Build an enemy Unit and its AI from bundled data or inline JSON."""
    definitions = parse_enemies(data) if data is not None else load_default_enemies()
    definition = definitions[name]
    return definition.create_unit(), definition.create_ai()


def _battle(deck, enemy_name="Slime", seed=1, data=None, **kwargs) -> Battle:
    enemy, ai = _enemy_from(enemy_name, data)
    return Battle(_hero(deck), enemy, seed=seed, enemy_ai=ai, **kwargs)


def _custom(intents, mode="cycle", max_hp=50):
    return {
        "enemies": [
            {
                "name": "Custom",
                "max_hp": max_hp,
                "pattern": {"mode": mode, "intents": intents},
            }
        ]
    }


def _card(name, cost=0, *effects) -> Card:
    return Card(name=name, cost=cost, effects=tuple(effects))


class TestEnemyIntentVisibility:
    def test_no_ai_means_no_intent_and_placeholder_attack(self):
        battle = Battle(_hero([_strike()]), Unit("Slime", 30, 0), seed=1, enemy_attack=7)
        assert battle.enemy_intent is None
        battle.start_turn()
        battle.end_turn()
        assert battle.player.hp == 33

    def test_first_intent_is_visible_before_any_turn(self):
        battle = _battle([_strike()], "Slime")
        assert battle.enemy_intent is not None
        assert battle.enemy_intent.name == "Tackle"

    def test_cycle_intent_advances_after_each_enemy_action(self):
        battle = _battle([_strike()], "Slime")
        names = []
        for _ in range(3):
            battle.start_turn()
            names.append(battle.enemy_intent.name)
            battle.end_turn()
        assert names == ["Tackle", "Harden", "Tackle"]
        assert battle.enemy_intent.name == "Harden"

    def test_weighted_intent_is_chosen_from_the_pattern(self):
        battle = _battle([_strike()], "Cultist", seed=3)
        assert battle.enemy_intent.name in {"Dark Strike", "Venom Spit", "Ward"}

    def test_enemy_ai_must_be_an_enemy_ai(self):
        with pytest.raises(TypeError):
            Battle(_hero([_strike()]), Unit("Slime", 30, 0), seed=1, enemy_ai="cycle")  # type: ignore[arg-type]


class TestEnemyIntentEffects:
    def test_attack_intent_damages_player(self):
        battle = _battle([_strike()], "Slime")  # first intent: Tackle, 4 damage
        battle.start_turn()
        battle.end_turn()
        assert battle.player.hp == 36

    def test_shield_intent_gives_enemy_a_shield_that_lasts_into_next_player_turn(self):
        battle = _battle([_strike()], "Slime")
        battle.start_turn()
        battle.end_turn()  # Tackle; intent becomes Harden
        battle.start_turn()
        battle.end_turn()  # Harden resolves at enemy act, lasts through player phase
        shield = battle.enemy.get_status(StatusKind.SHIELD)
        assert shield is not None and shield.stacks == 5 and shield.duration == 1

    def test_enemy_shield_absorbs_players_attack_in_following_turn(self):
        battle = _battle([_strike(), _strike(), _strike()], "Slime", seed=2)
        battle.start_turn()
        battle.end_turn()  # Tackle
        battle.start_turn()
        battle.end_turn()  # Harden: enemy gains 5 shield
        battle.start_turn()
        hand_size_before = len(battle.hand)
        assert hand_size_before >= 1
        battle.play_card(0)  # Strike deals 6; shield absorbs 5, 1 gets through
        assert battle.enemy.hp == 29
        assert battle.enemy.get_status(StatusKind.SHIELD) is None

    def test_enemy_shield_expires_after_its_duration(self):
        battle = _battle([_strike()], "Slime")
        battle.start_turn()
        battle.end_turn()
        battle.start_turn()
        battle.end_turn()  # Harden: shield duration 2
        battle.start_turn()
        battle.end_turn()  # Tackle again; shield ticks to duration 0 and is removed
        assert battle.enemy.get_status(StatusKind.SHIELD) is None

    def test_apply_status_intent_poisons_player_and_poison_ticks(self):
        data = _custom(
            [
                {
                    "name": "Spit",
                    "effects": [
                        {"type": "apply_status", "status": "poison", "stacks": 2, "duration": 3}
                    ],
                }
            ]
        )
        battle = _battle([_strike()], "Custom", data=data)
        battle.start_turn()
        battle.end_turn()
        # Enemy applied poison (2 stacks). Status resolution: player takes 2, stacks go to 1.
        assert battle.player.hp == 38
        poison = battle.player.get_status(StatusKind.POISON)
        assert poison is not None and poison.stacks == 1

    def test_intent_damage_is_reduced_by_enemy_weak(self):
        data = _custom([{"name": "Hit", "effects": [{"type": "damage", "amount": 8}]}])
        weak_card = _card(
            "Hex",
            0,
            Effect(kind=EffectKind.APPLY_STATUS, status=StatusKind.WEAK, stacks=1, duration=2),
        )
        battle = _battle([weak_card], "Custom", data=data)
        battle.start_turn()
        battle.play_card(0)  # weak on enemy: 25% less damage
        battle.end_turn()
        assert battle.player.hp == 40 - 6

    def test_intent_damage_is_absorbed_by_player_shield_first(self):
        data = _custom([{"name": "Hit", "effects": [{"type": "damage", "amount": 8}]}])
        guard = _card("Guard", 0, Effect(kind=EffectKind.SHIELD, amount=5))
        battle = _battle([guard], "Custom", data=data)
        battle.start_turn()
        battle.play_card(0)
        battle.end_turn()
        assert battle.player.hp == 40 - 3

    def test_enemy_self_shield_stacks_with_existing_shield(self):
        data = _custom(
            [
                {
                    "name": "Ward",
                    "effects": [
                        {"type": "apply_status", "status": "shield", "stacks": 3,
                         "duration": 2, "target": "self"}
                    ],
                }
            ]
        )
        battle = _battle([_strike()], "Custom", data=data)
        battle.start_turn()
        battle.end_turn()
        battle.start_turn()
        battle.end_turn()
        shield = battle.enemy.get_status(StatusKind.SHIELD)
        # First Ward gives 3 stacks (duration 2, ticks to 1 at resolution);
        # the second merges in: 3 + 3 stacks.
        assert shield is not None and shield.stacks == 6

    def test_damage_intent_does_not_touch_enemy_hp(self):
        data = _custom([{"name": "Hit", "effects": [{"type": "damage", "amount": 5}]}])
        battle = _battle([_strike()], "Custom", data=data)
        battle.start_turn()
        battle.end_turn()
        assert battle.enemy.hp == 50
        assert battle.player.hp == 35


class TestEnemyBehaviourFromData:
    def test_new_enemy_defined_only_in_data_plays_in_battle(self):
        data = _custom(
            [
                {"name": "Bite", "effects": [{"type": "damage", "amount": 9}]},
            ],
            max_hp=12,
        )
        battle = _battle([_strike()], "Custom", data=data)
        battle.start_turn()
        battle.end_turn()
        assert battle.player.hp == 31

    def test_weighted_enemy_sequence_is_reproducible_for_a_seed(self):
        def run(seed):
            battle = _battle([_strike()], "Cultist", seed=seed)
            names = [battle.enemy_intent.name]
            for _ in range(6):
                if battle.is_over:
                    break
                battle.start_turn()
                battle.end_turn()
                if not battle.is_over:
                    names.append(battle.enemy_intent.name)
            return names

        assert run(7) == run(7)

    def test_ai_progress_is_per_battle_not_shared_through_definition(self):
        definition = load_default_enemies()["Slime"]
        first = Battle(_hero([_strike()]), definition.create_unit(), seed=1,
                       enemy_ai=definition.create_ai())
        first.start_turn()
        first.end_turn()
        assert first.enemy_intent.name == "Harden"
        second = Battle(_hero([_strike()]), definition.create_unit(), seed=1,
                        enemy_ai=definition.create_ai())
        assert second.enemy_intent.name == "Tackle"


# Baseline-specs scenarios (openspec/changes/baseline-specs/specs/enemy-ai/spec.md)
class TestBaselineEnemyAIScenarios:
    def test_slime_intent_is_tackle_at_turn_start_before_player_acts(self):
        battle = _battle([_strike()], "Slime")
        battle.start_turn()
        assert battle.enemy_intent.name == "Tackle"
        assert battle.in_player_phase
        assert battle.player.energy == battle.player.max_energy
        assert battle.enemy.hp == 30

    def test_harden_gives_enemy_five_shield_with_duration_two_before_resolution(self):
        seen: list[tuple[int, int] | None] = []

        class Recording(Battle):
            def _resolve_end_of_turn_statuses(self):
                shield = self.enemy.get_status(StatusKind.SHIELD)
                seen.append(None if shield is None else (shield.stacks, shield.duration))
                super()._resolve_end_of_turn_statuses()

        definition = load_default_enemies()["Slime"]
        battle = Recording(
            _hero([_strike()]), definition.create_unit(), seed=1, enemy_ai=definition.create_ai()
        )
        battle.start_turn()
        battle.end_turn()  # Tackle
        battle.start_turn()
        battle.end_turn()  # Harden
        assert seen[-1] == (5, 2)
        shield = battle.enemy.get_status(StatusKind.SHIELD)
        assert (shield.stacks, shield.duration) == (5, 1)

    def test_enemy_with_two_weak_stacks_deals_tackle_of_four_as_two(self):
        battle = _battle([_strike()], "Slime")
        battle.enemy.apply_status(StatusKind.WEAK, stacks=2, duration=2)
        battle.start_turn()
        battle.end_turn()  # Tackle, damage 4 halved
        assert battle.player.hp == 38

    def test_rat_defined_only_in_data_bites_for_three(self):
        data = {
            "enemies": [
                {
                    "name": "Rat",
                    "max_hp": 12,
                    "pattern": {
                        "mode": "cycle",
                        "intents": [{"name": "Bite", "effects": [{"type": "damage", "amount": 3}]}],
                    },
                }
            ]
        }
        battle = _battle([_strike()], "Rat", data=data)
        assert battle.enemy.name == "Rat"
        assert battle.enemy.max_hp == 12
        battle.start_turn()
        battle.end_turn()
        assert battle.player.hp == 37

    def test_cultist_seed_seven_gives_same_ten_intents_twice(self):
        definition = load_default_enemies()["Cultist"]

        def run() -> list[str]:
            hero = Unit(name="Hero", max_hp=10_000, max_energy=3, deck=[_strike()])
            battle = Battle(hero, definition.create_unit(), seed=7, enemy_ai=definition.create_ai())
            names = []
            for _ in range(10):
                names.append(battle.enemy_intent.name)  # intent performed this enemy action
                battle.start_turn()
                battle.end_turn()
            return names

        first = run()
        assert len(first) == 10
        assert first == run()


class TestVulnerableThroughEnemyIntents:
    def test_vulnerable_increases_slam_on_player(self):
        data = _custom([{"name": "Slam", "effects": [{"type": "damage", "amount": 5}]}])
        battle = _battle([_strike()], "Custom", data=data)
        battle.player.apply_status(StatusKind.VULNERABLE, stacks=1, duration=2)
        battle.start_turn()
        battle.end_turn()  # Slam 5 -> 7
        assert battle.player.hp == 40 - 7

    def test_bellow_gives_player_vulnerable(self):
        # Brute's cycle is Slam then Bellow. Each end_turn performs one enemy
        # action and then status resolution. A status applied by Bellow is
        # skipped by the resolution that ends that same enemy turn (the status
        # rule enemy_applied_skips_first_tick), so it reads duration 2 once
        # end_turn returns.
        definition = load_default_enemies()["Brute"]
        battle = Battle(
            _hero([_strike()]), definition.create_unit(), seed=1, enemy_ai=definition.create_ai()
        )
        battle.start_turn()
        battle.end_turn()  # Slam
        assert battle.player.get_status(StatusKind.VULNERABLE) is None
        battle.start_turn()
        battle.end_turn()  # Bellow
        vulnerable = battle.player.get_status(StatusKind.VULNERABLE)
        assert (vulnerable.stacks, vulnerable.duration) == (1, 2)

    def test_bellow_vulnerable_increases_next_slam_then_ticks_down(self):
        # Seeded flow through the public API only: Slam (5), Bellow, then Slam
        # against the vulnerable player (5 -> 7). Player HP: 40 -> 35 -> 35 -> 28.
        definition = load_default_enemies()["Brute"]
        battle = Battle(
            _hero([_strike()]), definition.create_unit(), seed=1, enemy_ai=definition.create_ai()
        )
        for _ in range(2):  # Slam, Bellow
            battle.start_turn()
            battle.end_turn()
        assert battle.player.hp == 35
        battle.start_turn()
        battle.end_turn()  # Slam while vulnerable
        assert battle.player.hp == 35 - 7
        vulnerable = battle.player.get_status(StatusKind.VULNERABLE)
        assert (vulnerable.stacks, vulnerable.duration) == (1, 1)
