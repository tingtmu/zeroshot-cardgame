# Proposal

## Why

The engine's behavior exists only in code, tests, and docstrings. Zeroshot's milestone runs used a one-sentence
input, so nothing states what the engine must do in a form a later change can be checked against. Two claims from
`docs/agent-factory-notes.md` are still unverified: that battles are reproducible from a seed, and that new cards
need only a data edit. This change writes the current behavior down as the baseline, so later changes are written
as deltas against it, and it turns those two claims into testable scenarios.

## What Changes

- Add four capability specs describing the existing engine, written from the current code:
  `cards`, `turn-flow`, `statuses`, and `enemy-ai`.
- Scenarios cover the current behavior, including seed reproducibility and data-only card and enemy definitions.
- Where a scenario has no unit test yet, the apply step adds one. No engine behavior changes.
- No **BREAKING** changes.

## Capabilities

### New Capabilities
- `cards`: card and effect definitions loaded from `src/cardgame/data/cards.json`; the effect kinds
  (`damage`, `shield`, `draw`, `apply_status`); default targets per effect kind; JSON validation rules.
- `turn-flow`: the battle turn order (draw, play cards, discard, enemy acts, status resolution); energy refill;
  the seeded shuffle and draw-pile reshuffle; battle end; seed reproducibility.
- `statuses`: the status kinds (`poison`, `weak`, `shield`) and their data-driven rules in
  `src/cardgame/data/statuses.json`; stacking and duration; damage absorption; end-of-turn resolution.
- `enemy-ai`: enemy definitions in `src/cardgame/data/enemies.json`; `cycle` and `weighted` intent patterns;
  the visible next intent; intent validation rules, including no `draw` for enemies.

### Modified Capabilities
- None. `openspec/specs/` is empty, so every capability above is new.

## Impact

- Affected code: none in `src/`. Tests are added only for scenarios that lack one.
- Affected files: `openspec/specs/<capability>/spec.md` (written only by `openspec archive`, not by hand).
- No dependency, API, or runtime changes.
- Verification: `openspec validate --all --strict` and `uv run --frozen pytest -q` must pass after archive.
