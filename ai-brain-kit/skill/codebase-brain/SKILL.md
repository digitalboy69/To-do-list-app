---
name: codebase-brain
description: Use when starting, continuing or finishing work in ANY codebase - orient fast with AI_GUIDE.md/STRUCTURE.md/symbols.idx, follow the plan-rebase-test-push method, keep the map current, and set the brain up in a new repo (python3 brain/brain.py init). Also use when asked to "map", "document" or "onboard" a codebase.
---

# Codebase Brain

A project "brain" is four things that live in the repo: `AI_GUIDE.md` (rules, router, changelog), `STRUCTURE.md` (every file and what it does), `symbols.idx` (symbol -> file:line) and `brain/brain.py` (the tool that keeps them true). With them, any session can orient in seconds and read only the code it needs.

## 1. First, detect
- Repo has `AI_GUIDE.md` and `brain/brain.py` -> **use mode** (section 2).
- Repo has neither -> **set-up mode** (section 3). Do not start feature work before the brain exists unless the user says so.

## 2. Use mode (every task)
1. `python3 brain/brain.py start` -> branch, whether you are behind the base, next unchecked plan item. If behind: `git fetch origin && git rebase origin/<main>` before anything else.
2. Read `AI_GUIDE.md` once (rules + router), `STRUCTURE.md` once. Do not read generated output (bundles, `dist/`, lockfiles) or `symbols.idx` whole.
3. Locate code with `python3 brain/brain.py find NAME` -> read 40-120 lines around `file:line`. Grep inside ONE folder, never open many files "to look around".
4. Big work: copy `docs/PLAN_TEMPLATE.md` to `docs/<NAME>_PLAN.md` first. Work the first unchecked step; tick it + Notes + log when done.
5. Research facts in 2+ sources; never invent tables, formulas or API behaviour from memory. Record links in the plan.
6. Small exact edits in the feature's own file. A test per feature. UI work: screenshot at phone width and LOOK at it.
7. Finish: update `STRUCTURE.md` (every added/moved/removed file), one changelog line in `AI_GUIDE.md` section 7, then `python3 brain/brain.py check`.
8. Commit with attribution, rebase on the base again, push, verify the remote. Visible UI change: commit locally and wait for approval before pushing. Never force-push shared branches.
9. Reply short: what changed, what could not be verified, what the owner must decide. Park owner decisions in the plan instead of guessing.

More detail and the reasoning: `references/working-method.md`. Prompts to paste: `references/prompts.md`.

## 3. Set-up mode (new repo, ~5 minutes)
1. Copy the kit's `brain/` folder into the repo root (the `install.sh`/`install.py` in the kit does this).
2. `python3 brain/brain.py init` -> writes `brain/brain.json`, `AI_GUIDE.md`, `CLAUDE.md`, `docs/PLAN_TEMPLATE.md`, `docs/AI_START_HERE.md`, drafts `STRUCTURE.md` for every file, builds `symbols.idx`, installs the pre-commit hook.
3. Fill the two parts only a human or a careful read can write, from the real code:
   - `AI_GUIDE.md` -> "Project in 10 lines", "Architecture", the **Router** (one row per feature: request -> files -> symbols), Commands, Gotchas.
   - `STRUCTURE.md` -> replace every "(describe me)" with a real one-line purpose.
4. Put the real build / syntax / test commands in `brain/brain.json` ("commands") so `python3 brain/brain.py check` runs them.
5. `python3 brain/brain.py check` must say ALL GOOD. Commit `brain/`, `AI_GUIDE.md`, `STRUCTURE.md`, `CLAUDE.md`, `symbols.idx`, `docs/`.

## 4. Commands (all stdlib Python, no network)
`init` · `index` · `find NAME` · `structure [--draft]` · `inventory` (writes docs/ALL_FEATURES.md) · `start` · `check` · `hooks`

## 5. Quality bar for the files you write
- Router rows name the user's words ("login fails", "PDF export") not internal jargon; each row gives files and 2-4 symbols.
- Every STRUCTURE line says what the file DOES, in one line, not its name again.
- Gotchas are things that cost time once; one line each, with the fix.
- Never put secrets, tokens or personal data in any brain file.
