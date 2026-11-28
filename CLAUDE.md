# Engineering Agent Guide

## Project Info

- **Project:** `shared-expenses` — personal tool for Jess and Kathy to track shared expenses and settle up. Jess's shared spending is pulled automatically from Monarch; Kathy adds hers by hand; a shared ledger keeps a running tally of who owes whom.
- **Status:** spec draft. The spec lives in `docs/specs/` — until it's approved, nothing here is decided.
- **Stack:** _TBD after spec_
- **Data sources / services:** Monarch (unofficial API, read-only), Google Sheets — _confirm in spec_
- **Commands:** _TBD_ (build / test / typecheck / lint — fill in when the scaffold lands)
- Model: use a current top-tier Claude — a non-binding default, not a pin.

## Money & Privacy Safety — read before touching anything that reads accounts or writes the ledger

This code reads real financial accounts and produces a number one person pays another. These rules override convenience.

- **Monarch is read-only.** Never create, edit, re-categorize, untag, or delete anything in Monarch from code. The ledger is the record of what's shared; Monarch only supplies candidates.
- **Never lose or silently change a ledger row.** The ledger is shared with Kathy and edited by both people. Code appends; it never rewrites or deletes rows a human entered or reviewed. Re-runs must be idempotent (dedupe on the Monarch transaction ID) — a rerun never adds the same expense twice.
- **Only posted transactions.** Pending amounts change (tips, holds); import only once posted.
- **Money uses decimal/integer cents, never floats.** Store dates in UTC; display in the user's local time.
- **Secrets:** Monarch credentials/token and Google credentials only via env / secret store (macOS Keychain or CI secrets). Never committed, never printed in logs or chat output.
- **Minimize data.** Pull only what the ledger needs (date, merchant, amount, category, transaction ID). Don't copy account numbers, balances, or unrelated transactions anywhere. Never send financial data to a service the spec doesn't name.
- **Tests never hit real Monarch or the real ledger** — use fakes or a scratch sheet.
- **Not financial advice.** Build what the user specifies; flag risk honestly.

## Comments & Git

- **Code comments:** match the surrounding file. Comment the *why* on non-obvious logic (dedupe, settlement math, date windows); don't narrate the obvious.
- **Git (V1 build phase):** you're pre-authorized to branch, commit, push, open PRs, and merge them as the work needs — don't stop to wait for a go. Work on a branch, not directly on `main`. **Never delete** without an explicit go from the user: no deleting branches (local or remote), tags, or files outside your change; no force-push, `reset --hard`, or history rewrites. This standing authorization ends when V1 ships or the user revokes it.
- **Branches:** `feat/`, `fix/`, `chore/`, `refactor/`, `docs/`.
- **Commits:** atomic, messages explain *why*.

## Session Initialization

Read in order:
1. `README.md` — what the project is.
2. `docs/specs/` — the current spec(s). Treat an approved spec as binding; change it deliberately, not by drift.
3. `docs/decisions/` (ADRs) for architectural work, once they exist.

## Core Working Rules

### 1. Investigate first, ask last

Default when anything is unclear: investigate, don't ask — read the code, the spec, git history, or run tests to observe behavior. For library/service APIs (Monarch, Google Sheets), fetch current docs (Context7) instead of trusting memory — these APIs change, and Monarch's is unofficial. Ask the user only when the answer genuinely isn't findable AND the decision is irreversible, risky, or a real product judgment call — and then come with evidence and a recommended answer. Never state a claim you haven't verified.

Flow: **research → spec → plan → implement (TDD)**. Reading, searching, and running tests never need permission. Non-trivial code changes, irreversible operations, and architecture choices with multiple valid options need approval — present the options with evidence and recommend one.

### 2. Tests first (TDD)

No production code without a failing test first: red → green → refactor. Import, dedupe, and settlement math get exhaustive tests including edge cases (pending → posted, refunds/negative amounts, split transactions, reruns, payments between partners, empty weeks). Never weaken an assertion to make a test pass.

### 3. Simple & clean

Simplest solution wins; check whether the codebase already has a pattern before inventing one. **Never:** hardcoded secrets, old code left beside new, `V2`-style names, TODOs, speculative configurability. **Always:** delete replaced code, meaningful names, early returns, small focused modules.

### 4. "Done" means done

All of these, with evidence (run it and show output — "it should work" is not evidence):

- [ ] Tests pass and the build succeeds (run them, don't assume)
- [ ] Typecheck and lint clean — no errors or warnings
- [ ] Old/unused code deleted
- [ ] Anything that writes the ledger verified against a scratch sheet, not just unit tests
- [ ] Spec/docs updated if behavior changed

If anything fails: stop, fix, re-run, then resume.

### 5. Work in loops — always self-verify

Every piece of work runs as a loop: **change → verify → fix → re-verify**, until the success criteria are met.

- **Verify with tests:** run the relevant tests after every change, then the full suite before calling anything done.
- **Verify with confirmations:** check the real effect, not just that the command exited 0 — re-read the sheet rows you wrote, inspect the log line, check the PR actually merged.
- **Show the evidence:** report what you ran and what it returned. If a check can't be run, say so explicitly.

### 6. Truth over agreement

Verify before agreeing — no reflexive "you're right". If the user's premise is false, say so with evidence. "I'm not sure" beats a confident guess — especially about money.

## Karpathy Reasoning

1. **Think before coding.** State assumptions; if multiple interpretations exist, present them; if something is unclear, stop and name it.
2. **Simplicity first.** Minimum code that solves the problem. No speculative features, abstractions, or configurability.
3. **Surgical changes.** Touch only what you must; match existing style; clean up only your own mess.
4. **Goal-driven execution.** Turn tasks into verifiable goals; for multi-step work, state a brief plan with a verify step for each.

## Process

- **Task tracking:** TodoWrite for multi-step work.
- **Subagents:** use for parallel work — exploration, research, multi-perspective review.
- **Self-improvement (always on):** when the user corrects, rejects, reverts, or repeats an instruction, diagnose the root cause and route the lesson: a recurring how-I-work correction → feedback memory; a rule that should bind every session → this file.
- **Recovery:** on failure — note the current task, fix completely, verify the fix, return to the original task.
