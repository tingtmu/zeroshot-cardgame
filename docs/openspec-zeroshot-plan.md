# Plan: OpenSpec × Zeroshot factory experiment on zeroshot-cardgame

## Context
You use OpenSpec (explore → propose → apply → archive) with a human in the loop. Zeroshot ran
milestones 1-4 of `spec.md` without supervision, but each run's input was a single sentence
(`runs/m4-input.json`). `docs/agent-factory-notes.md` lists these points as **unverified**:
"seed reproducibility" and "add cards only by editing data" were claimed only by the reviewer.
Goal: find out whether OpenSpec can be the *spec layer* and Zeroshot the *execution and verification layer*, in two phases:
1. **Lights-on**: you do explore and propose. Zeroshot does apply → review/verify → archive → push → CI → merge.
2. **Lights-off**: you give only a goal. Agents write the OpenSpec proposal and you approve it. Then the rest runs on its own.

## Feasibility (checked in local zeroshot docs `repo/docs/`)
- Custom graphs are first-class (`--graph FILE`). Node kinds: `seq`, `par`, `choice`, `loop`, `map`,
  `step`/`agent`, `verifier`, **`script` (a deterministic program you own; local only)**, `git_delivery`,
  `succeed`/`fail` (`concepts/execution.md`). So "apply → verify → archive → verify → deliver" fits in
  **one graph**. Design it with the `zeroshot-graph-design` skill and save it as a profile.
- There is **no documented human-approval node inside a graph**. Do the approval in phase 2 with a PR gate
  (see below), not inside the graph.
- `zeroshot run` now has `--worktree` (the notes said it didn't), so we can drop the manual `msN` branch step.
- OpenSpec 2.3.0 CLI: `openspec validate --strict`, `openspec archive -y --json`, `openspec instructions apply --change X --json`.
  The CLI's deterministic spec merge is "maintenance mode" but still supported. That is acceptable for a script node.

## Recommended change to your pipeline
You proposed: apply → review → push → CI → **archive → light review → push → CI** (2 PRs per change).
**Recommend 1 PR instead:** apply → reviewers → archive (script) → light archive verifier → deliver.
Why: with two PRs, `main` sits between them holding code whose spec is not yet archived. CI also runs twice, and the
second PR is spec-only. Archiving before delivery is safe: if CI fails, the repair loop still owns the
whole change, and the PR diff shows the code and the spec merge side by side.

## Graph `openspec-apply` (profile `cardgame-openspec`)
Input: `{"task": "<generated from the change folder>"}`. The graph's `initialInput` declares only `task` (required) and `issueNumber` (optional). `change` is not a field; the change name is inside `task`. `openspec-run.sh` sends exactly this shape.
```
seq
├─ loop apply_loop (max 5)
│   ├─ agent  worker        – implement tasks.md of openspec/changes/<change>, tick checkboxes, add tests
│   ├─ par
│   │   ├─ verifier spec_acceptance – every `#### Scenario` in the change's delta specs has a test
│   │   │                              that asserts it, and the test passes; all tasks.md items checked
│   │   └─ verifier code_review     – engine stays data-driven, seeded RNG only, no cards in code
│   ├─ script  checks       – `uv run pytest -q` && `openspec validate <change> --strict`
│   └─ choice → repair (with feedback) | continue
├─ script  archive          – `openspec archive <change> -y --json`
├─ verifier archive_check   – light: openspec/specs/* now contain the scenarios, change moved to archive/,
│                              no code changed by archive; then `openspec validate --all --strict`
└─ git_delivery (--ship: PR → required CI `test` → merge)
```
Bridge script `runs/openspec-run.sh <change>` (outside the repo, next to `run-milestones.sh`): builds the input JSON
(change name + `openspec instructions apply --change X --json`), runs
`zeroshot run --profile cardgame-openspec --worktree --input ... --submission-key os-<change>-<n>`, then
polls `zeroshot status` (resume returns immediately, see notes §4.2).

## Changes to run (small, but each tests a different shape)
| # | Change | Phase | What it tests |
|---|---|---|---|
| 0 | `baseline-specs`: capability specs `cards`, `turn-flow`, `statuses`, `enemy-ai` written from current code; scenarios include seed reproducibility and data-only cards | lights-on | spec-only change; also independently verifies the unverified claims (tests added where missing) |
| 1 | `card-keywords`: `exhaust` and `retain` keywords plus discard→draw reshuffle | lights-on | narrow, MODIFIED and ADDED deltas against the baseline |
| 2 | `relics`: passive items in `relics.json` with triggers (`battle_start`, `turn_start`, `turn_end`) that reuse Effects | lights-on | cross-cutting design.md judgment; regression risk |
| 3 | goal only: "after winning a battle, let the player pick 1 of 3 cards (seeded)" | lights-off | the agent writes the proposal itself |

No map, run, or meta-progression. That would be over-engineering for this test.

## Phase 2: lights-off
Two graphs, with a PR as the human alignment gate:
1. Graph `openspec-propose`: input = goal text. Agent explores the repo and specs, writes
   `openspec/changes/<name>/{proposal,design,specs,tasks}`. Script: `openspec validate --strict`.
   Verifier: the proposal is scoped to the goal and its scenarios are testable. Delivery with `--pr` only (no merge).
2. **You** review the proposal PR and comment there (zeroshot delivery handles review conversations). Merging it = approval.
3. The bridge script, run on merge (manually at first, or later via `/schedule` or Platform issue triggers), starts
   `openspec-apply` for that change. From there the run is the same as phase 1.

## Status of step 1 (done by Opus, 2026-12-06), read this first
Built and validated. **Not yet saved as a profile, not yet run.** Files in `../runs/openspec/`:
| File | Role |
|---|---|
| `build-graph.py` | Regenerates `graph.json`/`runtime.json` from `cardgame-auto.base.json` (the saved cardgame-auto profile). Edit node instructions here, not in graph.json. |
| `graph.json`, `runtime.json` | The `cardgame-openspec` profile. `zeroshot run --validate-only` → `{"valid":true}`. |
| `openspec-archive.sh` | Script step `archive` (after both reviewers accept, before `deliver`). Archives every active change, then `openspec validate --all --strict`. Idempotent. |
| `delivery-check.sh` | `ZEROSHOT_DELIVERY_CHECK_COMMAND`: on publish/merge it requires no unarchived change, strict validate, and pytest passing; otherwise it sends the work back for repair. Replaces the planned `archive_check` agent (it gives the same answer every time and costs no tokens). |
| `openspec-run.sh <change> [attempt]` | Bridge. Run from `main` with the change committed and pushed. `VALIDATE_ONLY=1` for a dry run. |

What differs from the design sketch above: the reviewer nodes keep their old names `acceptance` (= spec_acceptance)
and `code`. There is no separate "checks" step, because both reviewers run pytest and the delivery check is the final gate.
Delivery is still inside the loop, so a CI failure goes back to the worker.

Tested on a scratch clone: the check rejects an unarchived change, archive merges the specs, and a rerun does nothing.
**Pitfall found:** a delta spec that creates a new capability without `## Purpose` archives with a placeholder Purpose,
and `--strict` then fails. That ends the run before delivery. A rule now in `openspec/config.yaml` covers it.

Remaining for step 1 (needs the user's OK):
```bash
install -m 700 ../runs/openspec/delivery-check.sh ~/.local/bin/zeroshot-delivery-check
zeroshot profile set cardgame-openspec --graph ../runs/openspec/graph.json --runtime-config ../runs/openspec/runtime.json
zeroshot profile show cardgame-openspec   # read back and compare the instructions
```
Optional: `export OPENSPEC_TELEMETRY=0`.

## Order of execution
1. Use `zeroshot-graph-design` to build and save the `cardgame-openspec` profile (Haiku, effort medium, as before);
   dry-run it with `--validate-only`.
2. Change 0: you run `/opsx:propose baseline-specs` (I can draft it). Then `openspec-run.sh baseline-specs`.
3. Changes 1 and 2: you explore and propose, then run the bridge script.
4. Phase 2 graph plus change 3.
5. Add a results section to `docs/agent-factory-notes.md`.

## Verification / what we measure for each change
- Run succeeded? Loop iterations, wall time, your hands-on minutes.
- `openspec list` shows the change archived. `openspec validate --all --strict` passes on `main`.
- Scenario ↔ test traceability: for each scenario, grep that a test exists. I spot-check by reading the tests.
- `uv run pytest` is green on main and the CI `test` check passed on the PR.
- I independently re-run a seeded battle twice and diff the outcomes (closes the open item in the notes).
- Phase 2: did the agent's proposal match your intent without rewrites? How many PR comment rounds?

## Instructions for the executor (e.g. a Haiku session)
- Work dir: `/home/ting/personal-proj-wsl/software-factories/zeroshot/zeroshot-cardgame`. Zeroshot CLI is in
  `../node_modules/.bin`. Past artifacts are in `../runs/` (graph.json, ship-graph.json, run-milestones.sh). Docs are in `../repo/docs/`.
- Do one numbered step of "Order of execution" at a time. **STOP and report to the user** after each step.
  Always stop before: saving a profile, the first `zeroshot run` without `--validate-only`, and any push or merge.
- Steps 2–3 propose/explore are the **user's** job (lights-on). Only draft a proposal when asked.
- Never edit `openspec/specs/` by hand. Only `openspec archive` writes there.
- If a zeroshot flag or node field is unclear, read `../repo/docs/reference/cluster/graph.md` and `zeroshot <cmd> --help`
  before guessing. Record every new pitfall in `docs/agent-factory-notes.md` §4.

## Risks
- Script steps are local only, so this design cannot move to Platform without changes.
- Haiku may write weak delta specs in phase 2. Fallback: use Sonnet only for the propose agent.
- If the archive merge fails on deltas, the graph fails before delivery and nothing reaches main.
