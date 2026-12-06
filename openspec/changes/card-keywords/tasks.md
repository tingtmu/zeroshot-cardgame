# Tasks

## 1. Card keywords

- [ ] 1.1 Add a `Keyword` enum (`exhaust`, `retain`) and a `keywords` field on `Card` that defaults to an empty frozenset; verify `uv run pytest -q tests/test_models.py` passes after adding a test that a card with no keywords has an empty set
- [ ] 1.2 Parse an optional `keywords` list in the loader and reject unknown and repeated keywords with the messages in the spec; add tests for "Card with exhaust keyword loads", "Card without keywords has none", "Unknown keyword is rejected", and "Repeated keyword is rejected"; verify `uv run pytest -q tests/test_loader.py` passes
- [ ] 1.3 Add a test that an unknown card key is still rejected and that `keywords` is accepted as a key; verify `uv run pytest -q tests/test_loader.py` passes

## 2. Exhaust

- [ ] 2.1 Add an `exhaust_pile` list on `Battle` and move a played card with `exhaust` there instead of the discard pile; add tests for "Exhausted card goes to the exhaust pile" and "Exhausted card never returns"; verify `uv run pytest -q tests/test_battle.py` passes

## 3. Retain

- [ ] 3.1 In `end_turn`, keep cards with `retain` in hand and discard the rest; add tests for "Retained card stays in hand at end of turn", "Next turn draws on top of the retained card", and the "Hand is discarded at end of turn" scenario with no retain card; verify `uv run pytest -q tests/test_battle.py` passes

## 4. Integration

- [ ] 4.1 Run `openspec validate card-keywords --strict`; verify it reports no errors
- [ ] 4.2 Run the full suite; verify `uv run pytest` passes
