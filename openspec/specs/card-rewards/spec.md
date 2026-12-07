# card-rewards Specification

## Purpose

Defines the post-battle card reward: after a player win, three seeded cards are offered from a pool and the player picks one to add to their deck. The reward is reproducible from its seed and leaves the battle's own random state untouched.

## Requirements

### Requirement: Reward offers three seeded cards from a pool
After a battle the player has won, `offer_card_reward(battle, pool, seed=None)` SHALL return a `CardReward` whose `choices` are exactly 3 distinct cards drawn from `pool` by a fresh `random.Random(seed)`, in draw order. When `seed` is omitted, the battle's seed SHALL be used. The same pool in the same order with the same seed SHALL give the same choices. A pool with fewer than 3 cards, or with two cards sharing a name, SHALL raise a `ValueError`.

#### Scenario: Seed 42 offers a fixed three cards
- **WHEN** the player has won a battle and the pool is `Strike`, `Guard`, `Venom Dart`, `Burn Out`, `Heavy Blow` (in that order) and the offer is made with seed `42`
- **THEN** `choices` names exactly `Strike`, `Heavy Blow`, `Venom Dart`, in that order

#### Scenario: Seed 7 offers a different fixed three cards
- **WHEN** the same won battle and the same pool are offered with seed `7`
- **THEN** `choices` names exactly `Venom Dart`, `Guard`, `Burn Out`, in that order

#### Scenario: Omitted seed uses the battle seed
- **WHEN** a battle created with seed `42` is won and the offer is made with no `seed` argument, using the pool from the seed-42 scenario
- **THEN** `choices` names exactly `Strike`, `Heavy Blow`, `Venom Dart`

#### Scenario: Pool with two cards is rejected
- **WHEN** the offer is made with a pool of 2 cards named `Strike` and `Guard`
- **THEN** a `ValueError` is raised with a message containing `at least 3 distinct cards`

#### Scenario: Duplicate name in pool is rejected
- **WHEN** the offer is made with a pool of `Strike`, `Strike`, `Guard`, `Venom Dart`
- **THEN** a `ValueError` is raised with a message containing `duplicate card name 'Strike'`

### Requirement: Reward is offered only after a player win
`offer_card_reward` SHALL raise a `BattleError` when the battle is still in progress, and SHALL raise a `BattleError` when the enemy is the winner. A reward SHALL NOT be offered for an enemy win.

#### Scenario: Battle still in progress
- **WHEN** the offer is made for a battle where the player has 40 HP and the enemy has 30 HP
- **THEN** a `BattleError` is raised with the message `the battle is not over`

#### Scenario: Player defeated
- **WHEN** the offer is made for a battle where the player has 0 HP and the enemy has 12 HP
- **THEN** a `BattleError` is raised with the message `the player did not win this battle`

#### Scenario: Player wins
- **WHEN** the offer is made for a battle where the enemy has 0 HP and the player has 25 HP
- **THEN** the offer is returned with 3 choices

### Requirement: Picking a card adds it to the player's deck
`CardReward.pick(index)` SHALL add the card at `index` (0, 1, or 2) to the winning player's `deck` and return that card. The deck SHALL grow by exactly one card. A reward SHALL accept one pick; a second call to `pick` SHALL raise a `BattleError`. An index outside 0 to 2 SHALL raise a `BattleError`.

#### Scenario: Picking the second choice
- **WHEN** the player's deck holds 10 `Strike` cards, the offer's choices are `Strike`, `Heavy Blow`, `Venom Dart`, and `pick(1)` is called
- **THEN** `pick` returns `Heavy Blow`, the player's deck holds 11 cards, and the last card in the deck is `Heavy Blow`

#### Scenario: Index out of range
- **WHEN** `pick(3)` is called on a reward
- **THEN** a `BattleError` is raised with the message `no offered card at index 3`

#### Scenario: Second pick is rejected
- **WHEN** `pick(0)` is called and then `pick(1)` is called on the same reward
- **THEN** the second call raises a `BattleError` with the message `reward already claimed`, and the player's deck holds exactly one card more than before the first pick

### Requirement: Offering a reward leaves the battle unchanged
Making an offer SHALL NOT draw from or advance the battle's generator, and SHALL NOT change the battle's draw pile, hand, discard pile, or exhaust pile.

#### Scenario: Battle RNG state is unchanged by an offer
- **WHEN** a battle with seed `42` is won and `battle.rng.getstate()` is recorded before and after `offer_card_reward` is called with the seed-42 pool
- **THEN** the two recorded states are equal, and `battle.draw_pile`, `battle.hand`, and `battle.discard_pile` are unchanged
