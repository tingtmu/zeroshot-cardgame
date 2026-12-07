"""Post-battle card removal: spend REMOVAL_COST gold to delete one deck card.

Spec: openspec/changes/i15-enemies-drop-gold-when-they/specs/card-removal/spec.md
"""

import pytest

import cardgame
import cardgame.removal as removal_module
from cardgame.battle import Battle, BattleError
from cardgame.loader import load_default_cards
from cardgame.models import Card, Unit
from cardgame.removal import REMOVAL_COST, CardRemoval, offer_card_removal


def _cards():
    return load_default_cards()


def _won_battle(deck: list[Card], gold: int = 0) -> Battle:
    """A battle the player has won: the enemy is at 0 HP."""
    player = Unit(name="Hero", max_hp=25, max_energy=3, deck=list(deck), gold=gold)
    enemy = Unit(name="Slime", max_hp=30, max_energy=0, hp=0)
    return Battle(player, enemy, seed=42)


def test_removal_cost_is_25():
    assert REMOVAL_COST == 25


def test_removal_offer_rejects_battle_in_progress():
    # Spec scenario: Battle still in progress.
    player = Unit(name="Hero", max_hp=40, max_energy=3, deck=[_cards()["Strike"]])
    enemy = Unit(name="Slime", max_hp=30, max_energy=0)
    battle = Battle(player, enemy, seed=42)
    with pytest.raises(BattleError, match="the battle is not over"):
        offer_card_removal(battle)


def test_removal_offer_rejects_enemy_win():
    # Spec scenario: Player defeated.
    player = Unit(name="Hero", max_hp=20, max_energy=3, deck=[_cards()["Strike"]], hp=0)
    enemy = Unit(name="Slime", max_hp=30, max_energy=0, hp=12)
    battle = Battle(player, enemy, seed=42)
    with pytest.raises(BattleError, match="the player did not win this battle"):
        offer_card_removal(battle)


def test_removal_offer_returned_after_player_win():
    # Spec scenario: Player wins.
    battle = _won_battle([_cards()["Strike"]])
    offer = offer_card_removal(battle)
    assert isinstance(offer, CardRemoval)
    assert offer.claimed is False


def test_removal_deletes_middle_card():
    # Spec scenario: Removing the middle card.
    cards = _cards()
    strike, guard = cards["Strike"], cards["Guard"]
    battle = _won_battle([strike, guard, strike], gold=25)
    removed = offer_card_removal(battle).remove(1)

    assert removed is guard
    assert battle.player.deck == [strike, strike]
    assert battle.player.gold == 0


def test_removal_costs_exactly_the_removal_cost():
    # Spec scenario: Removal costs exactly the removal cost.
    battle = _won_battle([_cards()["Strike"]], gold=40)
    offer_card_removal(battle).remove(0)
    assert battle.player.gold == 15


def test_removal_needs_enough_gold():
    # Spec scenario: Not enough gold.
    cards = _cards()
    deck = [cards["Strike"], cards["Guard"], cards["Strike"]]
    battle = _won_battle(deck, gold=24)
    offer = offer_card_removal(battle)
    with pytest.raises(BattleError, match=r"not enough gold: need 25, have 24"):
        offer.remove(0)
    assert battle.player.deck == deck
    assert battle.player.gold == 24
    assert offer.claimed is False


def test_removal_index_past_end_is_rejected():
    # Spec scenario: Index past the end of the deck.
    cards = _cards()
    deck = [cards["Strike"], cards["Guard"], cards["Strike"]]
    battle = _won_battle(deck, gold=25)
    offer = offer_card_removal(battle)
    with pytest.raises(BattleError, match="no card at deck index 3"):
        offer.remove(3)
    assert len(battle.player.deck) == 3
    assert battle.player.gold == 25
    assert offer.claimed is False


def test_removal_index_must_be_int():
    # Spec scenario: Non-int index (a bool is not an int here).
    cards = _cards()
    deck = [cards["Strike"], cards["Guard"], cards["Strike"]]
    battle = _won_battle(deck, gold=25)
    offer = offer_card_removal(battle)
    with pytest.raises(BattleError, match="deck index must be an int"):
        offer.remove(True)
    with pytest.raises(BattleError, match="deck index must be an int"):
        offer.remove("0")
    assert battle.player.deck == deck
    assert battle.player.gold == 25
    assert offer.claimed is False


def test_second_removal_is_rejected():
    # Spec scenario: Second removal is rejected.
    cards = _cards()
    battle = _won_battle([cards["Strike"]] * 3, gold=50)
    offer = offer_card_removal(battle)
    offer.remove(0)
    with pytest.raises(BattleError, match="removal already claimed"):
        offer.remove(0)
    assert len(battle.player.deck) == 2
    assert battle.player.gold == 25


def test_second_offer_on_same_battle_is_rejected():
    # QA regression: the claim is per battle, not per CardRemoval object, so a
    # fresh offer for the same battle must not allow a second 25-gold removal.
    cards = _cards()
    battle = _won_battle([cards["Strike"]] * 3, gold=50)
    offer_card_removal(battle).remove(0)
    with pytest.raises(BattleError, match="removal already claimed"):
        offer_card_removal(battle)
    with pytest.raises(BattleError, match="removal already claimed"):
        offer_card_removal(battle).remove(0)
    assert len(battle.player.deck) == 2
    assert battle.player.gold == 25


def test_cardgame_exports_resolve():
    # Re-exports from the package root are the same objects as in cardgame.removal.
    assert cardgame.REMOVAL_COST is removal_module.REMOVAL_COST
    assert cardgame.CardRemoval is removal_module.CardRemoval
    assert cardgame.offer_card_removal is removal_module.offer_card_removal
    for name in ("CardRemoval", "offer_card_removal", "REMOVAL_COST"):
        assert name in cardgame.__all__
