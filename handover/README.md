# Handover

This folder is a complete, pre-planned build for an executor model (DeepSeek V4.1 Flash by
default). It was written by a planner (Claude with the `deepseek-handover` skill).

| File | Owner | Purpose |
|---|---|---|
| `00-OVERVIEW.md` | planner | Requirements, stack, module map, seam matrix, phases |
| `01-CONTRACTS.md` | generated | Every contract file, verbatim (part of every executor prompt) |
| `TASK-GRAPH.json` | planner | Cards, dependencies, file scopes, verify commands |
| `cards/` | planner | One instruction file per card |
| `EXECUTOR-RULES.md` | planner | Rules every executor session follows |
| `PROGRESS.md` | executor + loop | Append-only reports and run log |
| `BLOCKED.md` | executor + loop | Cards that could not pass, for the planner to repair |
| `STATE.json` | loop | Card status (todo / passed / blocked) |
| `loop.config.json` | you | Which harness runs the executor, timeouts |
| `*.ps1` | planner | Run loop, gate, init, next-task |
| `.run/` | loop (gitignored) | Rendered prompts, logs, temp files |

## Run it (IDE executor, no API key)

The default harness is `ide`: the run loop drives the plan and checks every card itself, and
the DeepSeek model built into your IDE does the editing, one fresh chat per card.

```powershell
# 1. Once: the loop needs a clean working tree and a commit that contains the handover
git add -A
git commit -m "handover: Sightry v0.2 plan"

# 2. See which card runs first and what the prompt looks like
powershell -NoProfile -ExecutionPolicy Bypass -File handover\run-loop.ps1 -DryRun

# 3. Run. For every card the loop rewrites handover/.run/CURRENT.md (rules + contracts + card)
#    and prints one line (also copied to the clipboard):
#      Read handover/START.md and follow it. (Card T003)
#    Open a NEW chat in your IDE with this repo as the workspace, attach or paste
#    handover/START.md (always the same file), approve the
#    terminal commands it runs, wait for "DONE T003" (or "BLOCKED T003"), then press Enter in
#    the loop window. The loop runs the gate itself, then commits (pass) or stashes (fail).
powershell -NoProfile -ExecutionPolicy Bypass -File handover\run-loop.ps1

# Useful variants
powershell -NoProfile -ExecutionPolicy Bypass -File handover\run-loop.ps1 -MaxCards 3
powershell -NoProfile -ExecutionPolicy Bypass -File handover\run-loop.ps1 -Card T004
powershell -NoProfile -ExecutionPolicy Bypass -File handover\next-task.ps1 -List
powershell -NoProfile -ExecutionPolicy Bypass -File handover\verify.ps1 -Card T004
```

Tips for the IDE side:

- Always start a new chat per card; long chats are where executor models drift.
- Cards marked effort `max` (T010, T012): switch the model to its thinking / reasoning mode.
- Keep the IDE's auto-format-on-save off for this repo, or the scope check may see extra edits.
- IDE folders (`.vscode/`, `.cursor/`, `.trae/`, `.kilocode/`, `.antigravity/`, `.idea/`) are
  gitignored so they never fail the scope check.
- Type `q` at the loop prompt to stop; the executor's edits stay in the working tree.

The `claude-code` and `codex` presets are still in `loop.config.json` for a headless run with an
API key: `run-loop.ps1 -Harness claude-code` after setting `$env:DEEPSEEK_API_KEY`.

The repo must be a git repository with a clean working tree. Each passed card becomes one
commit. Failed attempts are stashed (`git stash list`), never discarded.

## When it stops

If cards are blocked, give `handover/BLOCKED.md` back to the planner ("repair the handover").
The planner edits or splits cards, then resets them; you rerun the loop.
