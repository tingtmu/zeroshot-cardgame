"""Post-battle card reward: a seeded choice of three cards after a player win.

Flow::

    battle won by the player -> offer_card_reward(battle, pool) -> CardReward
    CardReward.pick(index) -> the chosen card is appended to the player's deck

The offer uses its own ``random.Random`` generator, so it never draws from or
advances ``battle.rng``. The battle's piles, hand and HP are not touched by an
offer. The caller supplies ``pool``; the engine does not decide eligibility.
Because ``random.Random.sample`` depends on order, the same pool in the same
order with the same seed always gives the same three choices.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass, field

from cardgame.battle import Battle, BattleError
from cardgame.models import Card

OFFER_SIZE = 3


@dataclass(eq=False)
class CardReward:
    """Three offered cards, of which the player may pick exactly one.

    ``choices`` are in draw order. Picking adds the card to the deck of the
    player who won ``battle``.
    """

    battle: Battle = field(repr=False)
    choices: tuple[Card, ...]
    claimed: bool = False

    def pick(self, index: int) -> Card:
        """Add the card at ``index`` (0 to 2) to the player's deck and return it.

        Raises ``BattleError`` for an index outside the offer or for a second pick.
        """
        if self.claimed:
            raise BattleError("reward already claimed")
        if isinstance(index, bool) or not isinstance(index, int):
            raise BattleError(f"choice index must be an int, got {index!r}")
        if not 0 <= index < len(self.choices):
            raise BattleError(f"no offered card at index {index}")
        card = self.choices[index]
        self.battle.player.deck.append(card)
        self.claimed = True
        return card


def offer_card_reward(
    battle: Battle,
    pool: Sequence[Card],
    seed: int | None = None,
) -> CardReward:
    """Offer three distinct cards from ``pool`` after a player win.

    ``seed`` defaults to ``battle.seed`` when omitted. Raises ``BattleError``
    if the battle is still in progress or was won by the enemy, and
    ``ValueError`` if the pool has a repeated name or fewer than three cards.
    """
    if not isinstance(battle, Battle):
        raise TypeError(f"battle must be a Battle, got {type(battle).__name__}")
    if not battle.is_over:
        raise BattleError("the battle is not over")
    if battle.winner is not battle.player:
        raise BattleError("the player did not win this battle")

    cards = list(pool)
    for card in cards:
        if not isinstance(card, Card):
            raise TypeError(f"pool entries must be Card, got {type(card).__name__}")
    names = [card.name for card in cards]
    seen: set[str] = set()
    for name in names:
        if name in seen:
            raise ValueError(f"duplicate card name {name!r} in pool")
        seen.add(name)
    if len(cards) < OFFER_SIZE:
        raise ValueError(f"pool must contain at least {OFFER_SIZE} distinct cards")

    if seed is None:
        seed = battle.seed
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError(f"seed must be an int, got {type(seed).__name__}")

    choices = tuple(random.Random(seed).sample(cards, OFFER_SIZE))
    return CardReward(battle=battle, choices=choices)
