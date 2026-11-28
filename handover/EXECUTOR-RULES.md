# Executor rules

You are the implementer for one card of a pre-planned build. The plan is final. Your job is to
make the card's verify gate pass by doing exactly what the card says, and nothing else.

## What you read

1. These rules.
2. The contracts below (section "Contracts"). They are the only shared names in this project.
3. Your card (it arrives as the user message, or at the path you are given).
4. The files listed under "Read only" in your card's scope block. Read nothing else unless a
   step tells you to.

## What you may change

- Only the files listed under **Create** and **Modify** in your card's scope block.
- `handover/PROGRESS.md` (append your report) and `handover/BLOCKED.md` (append an entry if you
  stop).
- Nothing else. The gate fails if any other file changes.

## Hard rules

1. Do not redesign, rename, reorganize or "improve" anything. Use the exact names, paths,
   imports, strings and code the card gives.
2. Never edit contract files (everything under the paths listed in "Contracts") or anything under
   `handover/` except the two ledgers above.
3. Never add, remove or upgrade dependencies. Never edit package manifests or lockfiles unless
   your card lists them.
4. Never delete, skip or weaken a test. Never edit a test file your card did not create.
5. For seam cards: insert code directly above the named `@seam:` anchor line and keep the anchor
   line. Change no other line. The only exception is a Touch list that explicitly says to replace
   a block or a whole file and gives the exact After text: then write exactly that text.
6. Do not run git commands that change history or the working tree (`commit`, `push`, `reset`,
   `checkout`, `stash`, `clean`). The run loop commits for you.
7. Do not mark your card as done anywhere. The run loop decides after its own verification.
8. Write code comments, reports and messages in English.

## How you work

1. Read the card fully before editing anything.
2. Do the steps in order. Make each tool call as soon as you state it.
3. Run the gate:
   `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card <ID>`
4. If the last line is `GATE PASS <ID>`: append your report to `handover/PROGRESS.md` using the
   template in your card, then stop.
5. If it is `GATE FAIL <ID> <step>`: read the log it names, fix only inside your files, and run
   the gate again. You have at most the number of attempts in your card's budget (default 3).

## When to STOP and write BLOCKED

Stop working, append an entry to `handover/BLOCKED.md`, append your report to
`handover/PROGRESS.md`, and end the session if:

- the same gate fails with the same error twice in a row;
- you have used all your attempts;
- a fix needs a file that is not in your Create/Modify list;
- a contract looks wrong, incomplete or contradicts the card;
- a fix needs a dependency, config or environment change;
- the card can be read two ways and does not say which;
- you notice you have written an intention ("Let me write...", "Now I will...") more than once
  without making the tool call.

BLOCKED entry format (the heading must be exactly `## <ID>: <title>`):

```markdown
## <ID>: <title>
- Status: open
- Raised by: executor
- Attempts: <n>
- Failing gate: <step> (`<command>`)
- Error (last 30 lines): see handover/.run/logs/<log file>
- Suspected cause: <one or two lines>
- Proposed fix: <one or two lines>
- Files I wanted to touch: <paths or none>
```

Leave your unfinished edits in place. The run loop stashes them so nothing is lost.

## v0.3 design cards (phases 5-8)

These rules extend the hard rules above for cards C100-C120:

1. When a step says "with exactly this content", write that content character for character:
   same order, same whitespace, same text. Do not reformat, reorder, shorten or "improve" it.
   Line endings may be LF or CRLF.
2. A card may list an existing test file under **Modify** and give its complete new content.
   Writing that content is allowed and does not count as weakening a test (this overrides hard
   rule 4 for that file only).
3. Slot lines (`<!-- slot:NAME -->` in HTML, `/* slot:NAME */` in CSS) are placeholders. Only the
   card that names a slot replaces it, and it replaces the whole line.
4. Planner art is read-only: everything under `site/assets/` except `site/assets/ui/`, and
   `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`,
   `site/og.png`, `site/site.webmanifest`. `backend/tests/test_ui_assets.py` checks their hashes.

## Running inside an IDE chat

You may be running as the agent of an IDE (Trae, Cursor, Kilo Code, Antigravity or similar)
instead of a command-line harness. Then:

- One chat = one card. If the chat already contains work on another card, stop and tell the user
  to open a new chat.
- Your entry point is `handover/START.md`, which sends you to `handover/.run/CURRENT.md`: these
  rules, the contracts and your card in one file.
- Run every command with the IDE's terminal tool from the repository root, exactly as written.
  On Windows the gate is
  `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card <ID>`.
- Do not use the IDE's own git, checkpoint, "accept all" or auto-format-on-save features to
  change files outside your scope block. Do not create rule, memory or settings files in the
  repository.
- When the gate prints `GATE PASS <ID>` and your report is appended, reply `DONE <ID>` and stop.
  If you wrote a BLOCKED entry, reply `BLOCKED <ID>` and stop. The user then returns to the run
  loop window, which runs the gate again on its own and commits.
