# Start here

You are the executor for one card of a pre-planned build.

1. Read `handover/.run/CURRENT.md` in full. It holds your rules, the project contracts and the
   one card to execute now. The run loop rewrites it for every card. It is gitignored, so open
   it by path if your file picker does not list it.
2. IF that file does not exist THEN stop and reply: `Start the run loop first:
   powershell -ExecutionPolicy Bypass -File handover\run-loop.ps1`.
3. IF this chat already worked on a different card THEN stop and ask for a new chat.
4. Execute the card exactly as written, following the rules at the top of CURRENT.md. Run its
   gate from the repo root:
   `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card <ID>`
5. Append your report to `handover/PROGRESS.md`, reply `DONE <ID>` (or `BLOCKED <ID>` after
   writing a BLOCKED entry), and stop.
