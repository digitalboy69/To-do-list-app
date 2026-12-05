# AI_GUIDE.md - read this FIRST (written for AI assistants and new people)

You are working on **{{PROJECT}}**. File types here: {{TOP_TYPES}}. This file tells you where things are and how work is done here, so you do not have to explore. **Every token and every minute counts.**

## Project in 10 lines  (FILL THIS IN - the single most valuable section)
- What it is, who uses it, who owns it:
- Main folders and what lives in each:
- How to run it / build it / test it (exact commands):
- How it is deployed (and what must never be pushed):
- The 3 things that surprise newcomers:

## 0a. WORKING METHOD - do exactly like this (the loop every AI and person follows)
1. **Plan first, in a file.** Big work gets a checklist plan in `docs/` (copy `docs/PLAN_TEMPLATE.md`). A new chat resumes from the plan: the first unchecked box is the next step. Tick it when done; add a Notes line and a log line.
2. **Be on the latest base:** `git fetch origin && git rebase origin/<main>` at the start of every task, before every commit and before every push. Never push from a stale base. Never force-push shared branches. If a push is rejected, stop and tell the owner.
3. **Research, then build.** Facts, formulas, tables, API behaviour: verify in at least two independent sources and record the links in the plan Notes. Do not invent data from memory.
4. **Definition of done for each step:** the code in its own file; a test that would fail if the feature broke; the build/syntax command passes; for UI, a screenshot at phone width that you actually LOOKED at; `STRUCTURE.md` updated; changelog line added; `python3 brain/brain.py check` passes.
5. **Wire every new feature in ALL the places it must appear** (menu/registry/router/docs/help text). List those places in section 4 so nobody forgets one.
6. **Push live after each finished backend step** (commit with attribution, rebase, push, verify with `git ls-remote`), then start the next step.
7. **Visible UI changes: show first, push after approval.** Build it, test it, send screenshots, commit locally, WAIT for the owner to say push.
8. **Decisions that belong to the owner** (tone, which events, which school/rule, pricing, wording) go in the plan under "Owner decisions pending". Do the work that does not depend on them, park the rest, say so plainly.
9. **Keep replies short:** what changed, what could not be verified, what the owner must decide. Say when you start and when a step is live.

## 0. Token-saver rules
1. Never read generated or built files (bundles, `dist/`, `build/`, minified, lockfiles). Never `cat` big files.
2. Locate with `python3 brain/brain.py find NAME` -> `file:line`, then read 40-120 lines around it. Never read `symbols.idx` whole.
3. Use grep inside ONE folder; do not open many files "to look around". The router (section 2) and STRUCTURE.md say where things are.
4. Edit with exact small replacements. Do not rewrite whole files or re-paste big blocks.
5. Run only the tests that cover what you changed, plus the smoke test. One build at the end, not after every edit.
6. Do not spawn sub-agents or search the web for things this file already answers.
7. If a request is ambiguous and cheap to redo: choose the most reasonable reading and say which. Ask only for expensive or irreversible choices.
8. Whenever you add/rename/move/delete a file or add a feature, update `STRUCTURE.md` in the same change (the pre-commit hook enforces it).
9. Before finishing: add one line to section 7 and run `python3 brain/brain.py check`.

## 1. Architecture in 10 lines  (FILL IN)
-

## 2. Router - "if the request is about X, go to Y"  (FILL IN, one row per feature/area)
| The request is about | Start in (files) | Symbols to search |
|---|---|---|
| example: login / sessions | `src/auth/session.ts` | `createSession`, `refreshToken` |

## 3. Commands
| What | Command |
|---|---|
| Orient (branch, behind?, next plan item) | `python3 brain/brain.py start` |
| Find a symbol | `python3 brain/brain.py find NAME` |
| Rebuild the index + file map | `python3 brain/brain.py index` |
| Check STRUCTURE.md vs files | `python3 brain/brain.py structure` (`--draft` adds missing files) |
| Everything (index, structure, build, syntax, tests from `brain/brain.json`) | `python3 brain/brain.py check` |
| One-file inventory of the whole project | `python3 brain/brain.py inventory` -> `docs/ALL_FEATURES.md` |
| Build / test the project | (fill in; also put them in `brain/brain.json` "commands") |

## 4. Rules and gotchas (learned the hard way - add one line each time something cost you time)
- Generated files (never hand-edit): 
- Places a new feature must be registered:
- Naming / numbering / ordering conventions:
- Things that look wrong but are intentional:

## 5. Deliver
- How a change reaches users (branch, CI, deploy), what to verify after it is live, who approves what.

## 6. Keeping this file alive
- `python3 brain/brain.py index` rewrites the AUTO block below and `symbols.idx`. The git pre-commit hook (`python3 brain/brain.py hooks`, once per clone) does it on every commit and blocks a commit when STRUCTURE.md is stale.
- The hand-written parts change only when behaviour or workflow changes. After every task add one changelog line.

## 7. State and changelog (newest last; keep it to ~25 lines, merge old ones)
- {{PROJECT}} brain installed.

## 8. Auto-generated map (do not edit)
<!-- AUTO:START -->
<!-- AUTO:END -->
