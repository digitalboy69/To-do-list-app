# PLAN: UI polish, bug fixes, faster Brain dump and Routines

**Goal (one sentence):** Make the app smoother and more polished, fix real bugs, and make the Brain dump and Routines faster and clearer.
**Owner:** digitalboy69 **Started:** 2026-12-05 **Status:** code on branch ui-polish-brain-routines, waiting for the owner

## Rules for this plan
- Work the first unchecked step. Rebase first. Tick it when the step's "done" list is true. Add a Notes line + a log line.
- Visible UI: show screenshots and wait for approval before merging to main.

## Checklist
- [x] 1. Rebased on origin/main, read the code that matters (Effects, BrainDump, NoteStore, RoutineRunner, RoutinesScreen, RoutineEditor, TaskApp) - done when: every edit matched the real file text exactly once
- [x] 2. Smooth lists: rows animate in once and are never blank while scrolling; re-sorting glides - done when: popIn / animateItem edits are applied
- [x] 3. Brain dump: typing stops re-filtering every note per key, search can always be cleared, long notes say "Show more", autofocus cannot crash - done when: edits are applied
- [x] 4. Routines: the runner can step back from the finish screen, "To tasks" cannot add twice - done when: edits are applied
- [ ] 5. Gradle build passes - done when: a pull request from this branch shows a green "Build APK" run (the workflow runs on pull requests)
- [ ] 6. Screenshots at phone width looked at and approved (home, brain dump with 10+ notes, routines, runner finish screen) - done when: the owner says ok
- [ ] 7. Merge to main

## Step details
### 2-4. What changed and why
- ui/Effects.kt: popIn keeps a "played" flag across scrolling and rotation. Before, every row replayed its entrance each time it scrolled back into view, and rows past the 8th waited 400 ms invisible.
- ui/TaskApp.kt: task cards had their own entrance with a 480 ms delay for every row past the 8th, so fast scrolling showed blank gaps. They now use popIn and animateItem.
- ui/BrainDump.kt: the panel recomposes on every key typed; it re-filtered and re-grouped all notes each time. Now cached on notes, filter, search and day. Also the search box vanished when notes dropped below 4 while a search was active, requestFocus is guarded, and long notes get Show more / Show less.
- ui/RoutineRunner.kt: Back on the finish screen.
- ui/RoutinesScreen.kt: To tasks is guarded against double taps; cards glide.
- Risks: Modifier.animateItem needs Compose foundation 1.7+ (the project uses BOM 2024.10.01, which has it).

## Owner decisions pending (work around them, never guess)
- [ ] Look and feel beyond these fixes (colours, typography, a light theme) - options: keep the current dark gradient look / try a new palette - my recommendation: keep it, review screenshots first
- [ ] Install the brain kit into this repo (brain/brain.py, AI_GUIDE.md, STRUCTURE.md, hook)? Only the ai-brain-kit folder is here today, so STRUCTURE.md and the changelog step were skipped

## Notes (sources, numbers, findings)
- Not verified here: no Gradle build and no emulator were available while editing; the Kotlin was parse-checked only. CI on a pull request is the real check.
- RoutineEditor and the overlay service were read; no change needed (overlay owner already restores saved state, so rememberSaveable is safe in the popup).

## Log (newest last)
- 2026-12-05 created, edits committed to ui-polish-brain-routines
