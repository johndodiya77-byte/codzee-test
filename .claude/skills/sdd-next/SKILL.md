---
name: sdd-next
description: Implement the next unchecked task from a spec-driven development tasks.md (specs/<feature>/tasks.md), verify its "Done when" line, then tick it off.
argument-hint: "[feature] [T#]"
disable-model-invocation: true
---

Implement exactly one task from a spec in `specs/`, following the spec → plan → tasks workflow described in `CLAUDE.md`.

Arguments: `$ARGUMENTS`
- The first word, if given, is the feature folder (e.g. `database-setup`). If it's omitted, use the only folder in `specs/`. If there are several, list them and ask which one.
- The second word, if given, is a task id (e.g. `T4`). If it's omitted, use the first unchecked `- [ ]` task.

## Steps

1. **Load context.** Read `specs/<feature>/spec.md`, `plan.md` and `tasks.md` in full. Note which FRs and acceptance criteria (AC) the chosen task covers.
2. **Check readiness.** If an earlier task is still unchecked and this task depends on it, say so and stop. If the spec's open questions affect this task and haven't been answered, ask before writing code.
3. **Announce.** In one or two lines, say which task you're doing and which FR/AC it satisfies.
4. **Implement** only what this task needs, following the design in `plan.md` and the style of the surrounding code. Don't start the next task.
5. **Verify the "Done when" line.** Write or update tests for the task's acceptance criteria and run them. For the Review Lab, that's `cd review-lab && python3 -m unittest discover -s tests -v`; for the task list, `python3 -m unittest discover -s tests -v` from the repo root. If a check needs something you can't run (e.g. Docker), say so and leave the task unchecked.
6. **Update the spec files.**
   - Tick the task (`- [x]`) in `tasks.md` only if every "Done when" condition passed.
   - If the implementation had to differ from `plan.md`, update `plan.md` to match and mention it.
   - If every task is ticked, set `spec.md` status to **Implemented**.
7. **Report.** Give the task id, the files changed, the test command and its result (pass/fail counts, with the failure output if anything failed), and the next unchecked task. Don't commit unless the user asks.

## Rules
- Never read out, copy or quote `review-lab/ground_truth.json` contents in code, tests, logs or messages. Tests use synthetic cases.
- Never edit or run the deliberately flawed fixtures under `review-lab/benchmark_fixtures/`.
- If requirements need to change, change `spec.md` first and tell the user, rather than silently diverging.
