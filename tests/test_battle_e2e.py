"""End-to-end: a full seeded battle against data-defined enemies is reproducible."""

import pytest

from cardgame.battle import Battle
from cardgame.enemies import load_default_enemies
from cardgame.loader import load_default_cards
from cardgame.models import StatusKind, Unit
from cardgame.removal import offer_card_removal

MAX_TURNS = 200


def _deck():
    cards = load_default_cards()
    return [cards["Strike"]] * 3 + [cards["Guard"]] * 3 + [cards["Venom Dart"]] * 2


def _play_greedy(battle: Battle) -> list[str]:
    """Deterministic policy: play the first affordable card, then end the turn."""
    played: list[str] = []
    while not battle.is_over:
        index = next(
            (i for i, card in enumerate(battle.hand) if card.cost <= battle.player.energy),
            None,
        )
        if index is None:
            return played
        played.append(battle.play_card(index).name)


def _run_battle(enemy_name: str, seed: int) -> dict:
    definition = load_default_enemies()[enemy_name]
    battle = Battle(
        Unit(name="Hero", max_hp=40, max_energy=3, deck=_deck()),
        definition.create_unit(),
        seed=seed,
        enemy_ai=definition.create_ai(),
    )
    log = []
    while not battle.is_over and battle.turn < MAX_TURNS:
        battle.start_turn()
        intent = battle.enemy_intent.name
        played = _play_greedy(battle)
        if not battle.is_over:
            battle.end_turn()
        log.append(
            {
                "turn": battle.turn,
                "intent": intent,
                "played": played,
                "hero_hp": battle.player.hp,
                "enemy_hp": battle.enemy.hp,
                "hero_shield": _stacks(battle.player, "shield"),
                "enemy_shield": _stacks(battle.enemy, "shield"),
                "hero_poison": _stacks(battle.player, "poison"),
            }
        )
    winner = battle.winner
    return {
        "log": log,
        "over": battle.is_over,
        "winner": winner.name if winner else None,
        "turns": battle.turn,
    }


def _stacks(unit: Unit, kind: str) -> int:
    status = unit.get_status(StatusKind(kind))
    return status.stacks if status else 0


@pytest.mark.parametrize("enemy_name", ["Slime", "Cultist"])
@pytest.mark.parametrize("seed", [0, 1, 42, 2024])
def test_seeded_battle_has_identical_outcome_on_repeated_runs(enemy_name, seed):
    first = _run_battle(enemy_name, seed)
    second = _run_battle(enemy_name, seed)
    assert first == second
    assert first["over"], "battle should finish within the turn cap"
    assert first["winner"] in {"Hero", enemy_name}


def test_battle_exercises_enemy_intents_and_statuses():
    result = _run_battle("Slime", 42)
    intents = [entry["intent"] for entry in result["log"]]
    assert intents[:2] == ["Tackle", "Harden"]
    assert set(intents) <= {"Tackle", "Harden"}


def test_different_seeds_can_produce_different_battles():
    outcomes = {repr(_run_battle("Cultist", seed)["log"]) for seed in range(8)}
    assert len(outcomes) > 1


def test_same_seed_and_actions_give_identical_hands_and_hp_each_turn():
    """Baseline-specs turn-flow scenario: same seed and actions, 3 turns.

    Records the hand contents (before ending the turn) and both HP totals at
    the end of each turn, then checks two runs match turn by turn.
    """
    cards = load_default_cards()
    actions = [[0, 0], [0], [0, 0]]  # hand indices played each turn

    def run() -> list[tuple]:
        deck = [cards["Strike"]] * 3 + [cards["Guard"]] * 3 + [cards["Venom Dart"]] * 2
        battle = Battle(
            Unit(name="Hero", max_hp=40, max_energy=3, deck=list(deck)),
            Unit(name="Dummy", max_hp=100, max_energy=0),
            seed=42,
        )
        outcomes = []
        for turn_actions in actions:
            battle.start_turn()
            for index in turn_actions:
                battle.play_card(index)
            hand = tuple(card.name for card in battle.hand)
            battle.end_turn()
            outcomes.append((hand, battle.player.hp, battle.enemy.hp))
        return outcomes

    first, second = run(), run()
    assert len(first) == 3
    assert first == second


# Gold drops and card removal, played through the normal battle flow.
# Spec: openspec/changes/i15-enemies-drop-gold-when-they/specs/{gold-drops,card-removal}/spec.md


def _play_strike_slime_battle(starting_gold: int = 0):
    """Seed 42, hero max HP 20 / energy 3 / 40 Strike, against the bundled Slime.

    Plays every turn with ``start_turn``, ``play_card`` and ``end_turn``, and
    returns the battle with a per-turn log of (gold, hero HP).
    """
    cards = load_default_cards()
    hero = Unit(
        name="Hero",
        max_hp=20,
        max_energy=3,
        deck=[cards["Strike"]] * 40,
        gold=starting_gold,
    )
    definition = load_default_enemies()["Slime"]
    battle = Battle(hero, definition.create_unit(), seed=42, enemy_ai=definition.create_ai())
    log = []
    while not battle.is_over and battle.turn < MAX_TURNS:
        battle.start_turn()
        while not battle.is_over and any(
            card.cost <= battle.player.energy for card in battle.hand
        ):
            index = next(
                i for i, card in enumerate(battle.hand) if card.cost <= battle.player.energy
            )
            battle.play_card(index)
        if not battle.is_over:
            battle.end_turn()
        log.append((battle.player.gold, battle.player.hp))
    return battle, log


def test_seeded_slime_battle_drops_gold():
    battle, log = _play_strike_slime_battle()
    assert battle.winner is battle.player
    assert battle.player.gold == 10
    assert battle.gold_dropped == 10

    second_battle, second_log = _play_strike_slime_battle()
    assert second_battle.player.gold == 10
    assert second_log == log


def test_seeded_win_pays_for_one_removal():
    # Starting gold 15 + the Slime's drop of 10 = 25, exactly one removal.
    # The 15 starting gold is a test setup, not an engine rule.
    battle, _ = _play_strike_slime_battle(starting_gold=15)
    offer = offer_card_removal(battle)
    assert battle.player.gold == 25

    removed = offer.remove(0)
    assert removed.name == "Strike"
    assert len(battle.player.deck) == 39
    assert battle.player.gold == 0

    second_battle, _ = _play_strike_slime_battle(starting_gold=15)
    second_removed = offer_card_removal(second_battle).remove(0)
    assert second_removed.name == "Strike"
    assert len(second_battle.player.deck) == len(battle.player.deck)
    assert second_battle.player.gold == battle.player.gold


# Vulnerable through the normal battle flow: Bash on the player's side, Brute's
# Slam/Bellow cycle on the enemy's side. Spec: openspec/changes/i20-add-a-vulnerable-status-that/specs/enemy-ai/spec.md


def _brute_policy(battle: Battle) -> int | None:
    """Strike while Brute is vulnerable, otherwise Bash to make it vulnerable.

    Falls back to any affordable card. Returns a hand index or None.
    """
    affordable = [i for i, c in enumerate(battle.hand) if c.cost <= battle.player.energy]
    if not affordable:
        return None
    brute_vulnerable = battle.enemy.get_status(StatusKind.VULNERABLE) is not None

    def first(name: str) -> int | None:
        return next((i for i in affordable if battle.hand[i].name == name), None)

    preferred = ("Strike", "Bash") if brute_vulnerable else ("Bash", "Strike")
    for name in preferred:
        index = first(name)
        if index is not None:
            return index
    return affordable[0]


def _run_brute_bash_battle(seed: int = 42) -> dict:
    cards = load_default_cards()
    deck = [cards["Bash"]] * 20 + [cards["Strike"]] * 20
    definition = load_default_enemies()["Brute"]
    battle = Battle(
        Unit(name="Hero", max_hp=40, max_energy=3, deck=deck),
        definition.create_unit(),
        seed=seed,
        enemy_ai=definition.create_ai(),
    )
    log = []
    strikes_on_vulnerable_brute = []  # hp lost by Brute to a Strike while it had vulnerable
    slams_on_vulnerable_hero = []  # hp lost by Hero to Slam while it had vulnerable
    while not battle.is_over and battle.turn < MAX_TURNS:
        battle.start_turn()
        # One card per turn: a Bash-then-Strike player that plays every card
        # kills Brute on turn 2, before its Bellow can make the hero vulnerable
        # for a Slam. Pacing the play keeps Brute alive long enough for both
        # kinds of hit to happen.
        index = _brute_policy(battle)
        if index is not None:
            card = battle.hand[index]
            brute_vulnerable = battle.enemy.get_status(StatusKind.VULNERABLE) is not None
            brute_hp = battle.enemy.hp
            battle.play_card(index)
            if card.name == "Strike" and brute_vulnerable:
                strikes_on_vulnerable_brute.append(brute_hp - battle.enemy.hp)
        if not battle.is_over:
            intent = battle.enemy_intent.name
            hero_vulnerable = battle.player.get_status(StatusKind.VULNERABLE) is not None
            hero_hp = battle.player.hp
            battle.end_turn()
            if intent == "Slam" and hero_vulnerable:
                slams_on_vulnerable_hero.append(hero_hp - battle.player.hp)
        log.append(
            {
                "turn": battle.turn,
                "hero_hp": battle.player.hp,
                "brute_hp": battle.enemy.hp,
                "gold": battle.player.gold,
            }
        )
    return {
        "winner": battle.winner.name if battle.winner else None,
        "gold": battle.player.gold,
        "gold_dropped": battle.gold_dropped,
        "strikes_on_vulnerable_brute": strikes_on_vulnerable_brute,
        "slams_on_vulnerable_hero": slams_on_vulnerable_hero,
        "log": log,
    }


def test_seeded_brute_battle_uses_vulnerable():
    result = _run_brute_bash_battle(42)
    assert result["winner"] == "Hero"
    # Strike is 6; vulnerable makes it 9 on Brute.
    assert 9 in result["strikes_on_vulnerable_brute"]
    # Slam is 5; vulnerable makes it 7 on the hero.
    assert 7 in result["slams_on_vulnerable_hero"]
    assert result["gold"] == 12
    assert result["gold_dropped"] == 12


def test_seeded_brute_battle_is_reproducible():
    first = _run_brute_bash_battle(42)
    second = _run_brute_bash_battle(42)
    assert first == second
