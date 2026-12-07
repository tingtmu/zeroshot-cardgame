"""Post-battle card removal: spend gold to delete one card from the deck.

Flow::

    battle won by the player -> offer_card_removal(battle) -> CardRemoval
    CardRemoval.remove(index) -> REMOVAL_COST gold is spent and the card at
                                 player.deck[index] is deleted and returned

The offer follows the same win gate as ``offer_card_reward``. Gold is never
drawn from ``battle.rng``, so removal does not change the battle's future
shuffles or intents. One removal is allowed per battle: the claim is recorded
on the ``Battle`` (``battle.removal_claimed``), so offering again after a
removal is refused too. Every check runs before any change, so a rejected call
leaves the gold and the deck untouched.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from cardgame.battle import Battle, BattleError
from cardgame.models import Card

REMOVAL_COST = 25


@dataclass(eq=False)
class CardRemoval:
    """A single card removal the player may buy after winning ``battle``.

    ``remove(index)`` takes ``REMOVAL_COST`` gold from the player and deletes
    the card at ``index`` in ``player.deck``.
    """

    battle: Battle = field(repr=False)

    @property
    def claimed(self) -> bool:
        """True once a removal has been paid for on this battle."""
        return self.battle.removal_claimed

    def remove(self, index: int) -> Card:
        """Delete the card at deck position ``index`` and return it.

        Raises ``BattleError`` (and changes nothing) for a second removal on the
        same battle, a non-int or bool index, an index outside the deck, or too
        little gold.
        """
        if self.battle.removal_claimed:
            raise BattleError("removal already claimed")
        if isinstance(index, bool) or not isinstance(index, int):
            raise BattleError("deck index must be an int")
        player = self.battle.player
        if not 0 <= index < len(player.deck):
            raise BattleError(f"no card at deck index {index}")
        if player.gold < REMOVAL_COST:
            raise BattleError(
                f"not enough gold: need {REMOVAL_COST}, have {player.gold}"
            )

        player.gold -= REMOVAL_COST
        card = player.deck[index]
        del player.deck[index]
        self.battle.removal_claimed = True
        return card


def offer_card_removal(battle: Battle) -> CardRemoval:
    """Offer one card removal after a player win.

    Raises ``BattleError`` if the battle is still in progress or was won by
    the enemy, the same rules as ``offer_card_reward``, or if a removal has
    already been claimed on this battle.
    """
    if not isinstance(battle, Battle):
        raise TypeError(f"battle must be a Battle, got {type(battle).__name__}")
    if not battle.is_over:
        raise BattleError("the battle is not over")
    if battle.winner is not battle.player:
        raise BattleError("the player did not win this battle")
    if battle.removal_claimed:
        raise BattleError("removal already claimed")
    return CardRemoval(battle=battle)
