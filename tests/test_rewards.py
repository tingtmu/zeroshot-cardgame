import pytest

import cardgame
import cardgame.rewards as rewards_module
from cardgame.battle import Battle, BattleError
from cardgame.loader import load_default_cards
from cardgame.models import Card, Effect, EffectKind, Unit
from cardgame.rewards import CardReward, offer_card_reward


def _card(name: str) -> Card:
    return Card(name=name, cost=1, effects=(Effect(kind=EffectKind.DAMAGE, amount=3),))


# The spec's pool. Only Strike, Guard and Venom Dart exist in data; the other
# two are built here so the seeded results match the spec exactly.
def _pool() -> list[Card]:
    return [
        _card("Strike"),
        _card("Guard"),
        _card("Venom Dart"),
        _card("Burn Out"),
        _card("Heavy Blow"),
    ]


def _won_battle(seed: int = 42, player_hp: int = 25, enemy_hp: int = 0) -> Battle:
    deck = [_card("Strike")] * 10
    player = Unit(name="Hero", max_hp=40, max_energy=3, deck=list(deck), hp=player_hp)
    enemy = Unit(name="Slime", max_hp=30, max_energy=0, hp=enemy_hp)
    return Battle(player, enemy, seed=seed)


def _names(reward: CardReward) -> list[str]:
    return [card.name for card in reward.choices]


# ------------------------------------------------------------------ offer


def test_seed_42_offers_a_fixed_three_cards():
    reward = offer_card_reward(_won_battle(), _pool(), seed=42)
    assert _names(reward) == ["Strike", "Heavy Blow", "Venom Dart"]
    assert reward.claimed is False


def test_seed_7_offers_a_different_fixed_three_cards():
    reward = offer_card_reward(_won_battle(), _pool(), seed=7)
    assert _names(reward) == ["Venom Dart", "Guard", "Burn Out"]


def test_omitted_seed_uses_the_battle_seed():
    # Battle seed is 42, so the omitted-seed offer must equal the seed-42 offer.
    reward = offer_card_reward(_won_battle(seed=42), _pool())
    assert _names(reward) == ["Strike", "Heavy Blow", "Venom Dart"]


def test_pool_with_two_cards_is_rejected():
    pool = [_card("Strike"), _card("Guard")]
    with pytest.raises(ValueError, match="at least 3 distinct cards"):
        offer_card_reward(_won_battle(), pool, seed=42)


def test_duplicate_name_in_pool_is_rejected():
    pool = [_card("Strike"), _card("Strike"), _card("Guard"), _card("Venom Dart")]
    with pytest.raises(ValueError, match="duplicate card name 'Strike'"):
        offer_card_reward(_won_battle(), pool, seed=42)


def test_offer_uses_real_card_data_pool():
    data = load_default_cards()
    pool = [data["Strike"], data["Guard"], data["Venom Dart"]]
    reward = offer_card_reward(_won_battle(), pool, seed=1)
    assert sorted(_names(reward)) == ["Guard", "Strike", "Venom Dart"]


# ------------------------------------------------------- win requirement


def test_battle_still_in_progress():
    battle = _won_battle(player_hp=40, enemy_hp=30)
    with pytest.raises(BattleError, match="the battle is not over"):
        offer_card_reward(battle, _pool(), seed=42)


def test_player_defeated():
    battle = _won_battle(player_hp=0, enemy_hp=12)
    with pytest.raises(BattleError, match="the player did not win this battle"):
        offer_card_reward(battle, _pool(), seed=42)


def test_player_wins():
    battle = _won_battle(player_hp=25, enemy_hp=0)
    reward = offer_card_reward(battle, _pool(), seed=42)
    assert len(reward.choices) == 3


# ------------------------------------------------------------------ pick


def test_picking_the_second_choice():
    battle = _won_battle()
    reward = offer_card_reward(battle, _pool(), seed=42)
    deck_before = len(battle.player.deck)
    assert _names(reward) == ["Strike", "Heavy Blow", "Venom Dart"]

    picked = reward.pick(1)

    assert picked.name == "Heavy Blow"
    assert len(battle.player.deck) == deck_before + 1
    assert battle.player.deck[-1].name == "Heavy Blow"
    assert reward.claimed is True


def test_index_out_of_range():
    reward = offer_card_reward(_won_battle(), _pool(), seed=42)
    with pytest.raises(BattleError, match="no offered card at index 3"):
        reward.pick(3)


def test_second_pick_is_rejected():
    battle = _won_battle()
    reward = offer_card_reward(battle, _pool(), seed=42)
    reward.pick(0)
    deck_after_first = len(battle.player.deck)

    with pytest.raises(BattleError, match="reward already claimed"):
        reward.pick(1)

    assert len(battle.player.deck) == deck_after_first


# ------------------------------------------------------------- isolation


def test_battle_rng_state_is_unchanged_by_an_offer():
    battle = _won_battle(seed=42)
    rng_state = battle.rng.getstate()
    draw_pile = list(battle.draw_pile)
    hand = list(battle.hand)
    discard_pile = list(battle.discard_pile)

    offer_card_reward(battle, _pool(), seed=42)

    assert battle.rng.getstate() == rng_state
    assert battle.draw_pile == draw_pile
    assert battle.hand == hand
    assert battle.discard_pile == discard_pile


# ---------------------------------------------------------------- exports


def test_cardgame_exports_resolve():
    assert cardgame.CardReward is rewards_module.CardReward
    assert cardgame.offer_card_reward is rewards_module.offer_card_reward
    assert "CardReward" in cardgame.__all__
    assert "offer_card_reward" in cardgame.__all__
