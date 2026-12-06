"""Relics: passive items that resolve effects at fixed points in a battle.

A relic is data (loaded by ``loader.py``); the trigger points are code. Each
``TriggerPoint`` names a moment the battle engine fires triggers at:

- ``battle_start``: once, when the ``Battle`` is created;
- ``turn_start``: at the start of each turn, after the draw;
- ``turn_end``: at the end of each turn, after the hand is discarded and
  before the enemy acts.

A trigger's effects use the same ``Effect`` objects as cards and resolve
through the same battle code path, with the player as the acting unit.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from cardgame.models import Effect


class TriggerPoint(str, Enum):
    """When a relic trigger fires. Values match the JSON ``when`` field."""

    BATTLE_START = "battle_start"
    TURN_START = "turn_start"
    TURN_END = "turn_end"


@dataclass(frozen=True)
class Trigger:
    """A list of effects that resolve at one trigger point."""

    when: TriggerPoint
    effects: tuple[Effect, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.when, TriggerPoint):
            raise TypeError(f"when must be a TriggerPoint, got {self.when!r}")
        object.__setattr__(self, "effects", tuple(self.effects))
        for effect in self.effects:
            if not isinstance(effect, Effect):
                raise TypeError(f"trigger effects must be Effect, got {effect!r}")


@dataclass(frozen=True)
class Relic:
    """A named relic with one or more triggers."""

    name: str
    triggers: tuple[Trigger, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name:
            raise ValueError("relic name must be a non-empty string")
        object.__setattr__(self, "triggers", tuple(self.triggers))
        if not self.triggers:
            raise ValueError("relic must have at least one trigger")
        for trigger in self.triggers:
            if not isinstance(trigger, Trigger):
                raise TypeError(f"relic triggers must be Trigger, got {trigger!r}")
