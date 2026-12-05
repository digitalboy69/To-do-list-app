# AI Brain Kit - give any codebase a memory

One small kit that makes every project fast for an AI (or a new teammate) to understand, and keeps that understanding true as the code changes. Built from the system that ran the Vedic Astro Suite (60 tools, ~580 files) and made generic.

## What you get
| Piece | What it is |
|---|---|
| `brain/brain.py` | The tool (pure Python 3 standard library, no network, 0.2 s on a 580-file repo). Commands: `init` `index` `find` `structure` `inventory` `start` `check` `hooks`. |
| `brain/templates/` | `AI_GUIDE.md` (rules, working method, router, changelog), `CLAUDE.md` (pointer), `PLAN_TEMPLATE.md`, `AI_START_HERE.md`. |
| `skill/codebase-brain/` | A Claude skill: tells Claude how to orient, work, finish and set the brain up in any repo. |
| `install.py` / `install.sh` | Copies everything into a project and runs `init`. |

The brain inside a project is four files: **AI_GUIDE.md** (how to work + where things are), **STRUCTURE.md** (every file, one line each), **symbols.idx** (symbol -> file:line, auto), **brain/brain.py** (keeps them true). A git hook rebuilds the index on every commit and blocks a commit when STRUCTURE.md is out of date.

## Install in 3 commands
```bash
unzip ai-brain-kit.zip
python3 ai-brain-kit/install.py /path/to/your/project      # add --no-hooks / --no-skill if you do not want them
cd /path/to/your/project && python3 brain/brain.py check    # must print ALL GOOD
```
Then do the only two things a tool cannot do, ideally by telling an AI: "Use the codebase-brain skill. Fill AI_GUIDE.md (Project in 10 lines, Architecture, Router, Gotchas) and every 'describe me' line in STRUCTURE.md from the real code. Do not change source code."

## The Claude skill
- **Per project (automatic):** the installer copies it to `<project>/.claude/skills/codebase-brain/` - Claude Code picks it up in that repo.
- **For all your projects / claude.ai:** zip the folder `skill/codebase-brain` (the zip must contain that folder with `SKILL.md` inside; `ai-brain-skill.zip` is already prepared) and upload it in Settings -> Capabilities -> Skills. Claude Code personal skills: copy the folder to `~/.claude/skills/`.

## Everyday use
| Moment | Command |
|---|---|
| Start of every session | `python3 brain/brain.py start` (branch, behind the base?, next plan item) |
| Find code | `python3 brain/brain.py find NAME` -> `file:line`, then read only that range |
| After adding/moving/deleting files | `python3 brain/brain.py structure --draft`, then fix the "describe me" lines |
| Before you finish | `python3 brain/brain.py check` (index + structure + your build/syntax/tests) |
| "What is in this project?" | `python3 brain/brain.py inventory` -> `docs/ALL_FEATURES.md` |

## Configure (`brain/brain.json`)
`commands.build / syntax / tests[]` (run by `check`; `init` auto-detects npm, Python, Go, Cargo, make), `ignore_dirs`, `ignore_globs`, `structure_ignore`, `index_ignore_globs`, `plans_glob` (where plans live), `main_branch`.

## Languages indexed
Python, JS/TS/JSX/TSX/Vue/Svelte, Go, Rust, Java/Kotlin/C#/Scala, Ruby, PHP, C/C++, Swift, Dart, shell, SQL, HTML ids, CSS classes. Line-pattern based: fast and forgiving, may miss exotic syntax; it never runs your code. Add a language by adding a regex list in `LANG` and an extension in `EXT` in `brain.py`.

## The method it teaches (summary of `AI_GUIDE.md` section 0a)
Plan in a file -> rebase on the latest base -> research with 2+ sources -> done means test + build + screenshot you looked at + STRUCTURE.md + changelog -> wire the feature everywhere it must appear -> push after each finished step -> UI: show first, push after approval -> park owner decisions -> short replies.

## Good to know
- Re-running `install.py` is safe: your AI_GUIDE.md, STRUCTURE.md, CLAUDE.md and brain.json are never overwritten; `brain.py` and templates are updated.
- No secrets, tokens or personal data belong in any brain file.
- Tested on a tiny mixed project (TS + Python + Go + HTML) and on a real 588-file project.
