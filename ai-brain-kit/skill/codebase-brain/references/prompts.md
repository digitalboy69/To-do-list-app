# Prompts to paste

**New chat on a repo that has the brain**
> Read docs/AI_START_HERE.md and AI_GUIDE.md, run `python3 brain/brain.py start`, then continue the next unchecked step of the plan. Keep replies short.

**Set the brain up in a repo that has none**
> Use the codebase-brain skill. Set up the brain here: run init, then read the code and fill the AI_GUIDE sections (Project in 10 lines, Architecture, Router, Gotchas) and every "describe me" line in STRUCTURE.md. Do not change source code.

**Map an unfamiliar codebase**
> Use the codebase-brain skill. Run `python3 brain/brain.py inventory` and write me a one-page explanation of what this project is, its main parts and where to start reading.

**Finish a task**
> Update STRUCTURE.md, add the changelog line, run `python3 brain/brain.py check`, commit with attribution, rebase on the base branch, push and verify the remote.

**Review what a session changed**
> Compare git diff against STRUCTURE.md and the plan: list files not described, steps ticked without a test, and anything pushed that needed approval.
