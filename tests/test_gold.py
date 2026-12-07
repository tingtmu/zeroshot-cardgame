"""Gold drops: enemies pay their fixed gold_drop once, when defeated.

Spec: openspec/changes/i15-enemies-drop-gold-when-they/specs/gold-drops/spec.md
"""

import pytest

from cardgame.battle import Battle, BattleError
from cardgame.enemies import load_default_enemies
from cardgame.loader import load_default_cards
from cardgame.models import StatusKind, Unit


def _strike_hero(deck_size: int = 5, gold: int = 0, hp: int = 20) -> Unit:
    strike = load_default_cards()["Strike"]
    return Unit(
        name="Hero",
        max_hp=hp,
        max_energy=3,
        deck=[strike] * deck_size,
        gold=gold,
    )


def _enemy(name: str, hp: int, gold_drop: int) -> Unit:
    """A unit with the given HP and drop; the drop is set explicitly for the test."""
    return Unit(name=name, max_hp=max(hp, 1), max_energy=0, hp=hp, gold_drop=gold_drop)


def test_bundled_slime_carries_its_drop():
    # Spec scenario: Bundled Slime carries its drop.
    unit = load_default_enemies()["Slime"].create_unit()
    assert unit.gold_drop == 10
    assert unit.gold == 0


def test_bundled_cultist_carries_its_drop():
    # Spec scenario: Bundled Cultist carries its drop.
    unit = load_default_enemies()["Cultist"].create_unit()
    assert unit.gold_drop == 15


def test_card_damage_defeat_credits_drop():
    # Spec scenario: Card damage defeats the enemy.
    hero = _strike_hero(gold=0)
    slime = _enemy("Slime", hp=6, gold_drop=10)
    battle = Battle(hero, slime, seed=1)
    battle.start_turn()
    battle.play_card(0)  # Strike, damage 6

    assert slime.hp == 0
    assert hero.gold == 10
    assert battle.gold_dropped == 10
    assert battle.is_over
    assert battle.winner is hero


def test_gold_is_credited_only_once():
    # Spec scenario: Gold is credited only once.
    hero = _strike_hero(gold=0)
    slime = _enemy("Slime", hp=6, gold_drop=10)
    battle = Battle(hero, slime, seed=1)
    battle.start_turn()
    battle.play_card(0)
    with pytest.raises(BattleError, match="the battle is over"):
        battle.play_card(0)
    assert hero.gold == 10
    assert battle.gold_dropped == 10


def test_enemy_without_drop_credits_nothing():
    # Spec scenario: Enemy with no gold drop credits nothing.
    hero = _strike_hero(gold=0)
    dummy = Unit(name="Dummy", max_hp=6, max_energy=0)
    battle = Battle(hero, dummy, seed=1)
    battle.start_turn()
    battle.play_card(0)  # Strike, damage 6

    assert dummy.hp == 0
    assert hero.gold == 0
    assert battle.gold_dropped == 0


def test_poison_defeat_credits_drop_at_status_resolution():
    # Spec scenario: Poison defeats the enemy at status resolution.
    # No enemy AI, so the enemy's placeholder attack (4) lands on the hero first
    # (20 -> 16); then the enemy's poison (2 stacks) takes it from 2 HP to 0.
    hero = _strike_hero(deck_size=0, gold=0, hp=20)
    cultist = _enemy("Cultist", hp=2, gold_drop=15)
    cultist.apply_status(StatusKind.POISON, stacks=2, duration=2)
    battle = Battle(hero, cultist, seed=1)
    battle.start_turn()
    battle.end_turn()

    assert cultist.hp == 0
    assert hero.gold == 15
    assert battle.gold_dropped == 15
    assert battle.is_over
    assert battle.winner is hero


def test_lost_battle_drops_no_gold():
    # Spec scenario: Player defeated by enemy attack.
    # The placeholder attack (4) defeats the hero (4 HP); the Slime's drop is not paid out.
    hero = _strike_hero(deck_size=0, gold=0, hp=4)
    slime = _enemy("Slime", hp=30, gold_drop=10)
    battle = Battle(hero, slime, seed=1)
    battle.start_turn()
    battle.end_turn()

    assert hero.hp == 0
    assert battle.winner is slime
    assert hero.gold == 0
    assert battle.gold_dropped == 0
